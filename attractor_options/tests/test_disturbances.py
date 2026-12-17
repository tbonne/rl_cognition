"""Block 002 checks: pushes and barriers, their timing, and how the agent observes barriers."""

import matplotlib
import numpy as np
import pytest

from attractor_options.envs import (
    Barrier,
    DisturbanceConfig,
    MazeConfig,
    Push,
    TMaze,
    sample_events,
)

matplotlib.use("Agg")

QUIET = MazeConfig(noise_std=0.0)


def scripted_left(env, steps):
    """Up the stem to the cross-bar's centre line, then left. Returns the infos."""
    infos = []
    goal_y = env.config.goals()[0, 1]
    for _ in range(steps):
        y = env.unwrapped._position[1]
        infos.append(env.step((0.0, 1.0) if y < goal_y else (-1.0, 0.0))[4])
    return infos


def test_no_disturbances_by_default():
    env = TMaze()
    obs, _ = env.reset(seed=0)
    assert env.events == ()
    for _ in range(100):
        obs, _, _, _, info = env.step(env.action_space.sample())
        assert obs[2] == obs[3] == 0.0
        assert info["barriers"] == (False, False) and not info["pushed"]


def test_barrier_blocks_the_goal():
    env = TMaze(QUIET)
    env.reset(seed=0, options={"events": [Barrier(side=0, start=0)]})
    infos = scripted_left(env, 100)
    assert all(i["goal"] is None for i in infos)
    assert min(i["position"][0] for i in infos) > -env.config.barrier_x


def test_barrier_cannot_be_jumped():
    env = TMaze(MazeConfig(noise_std=0.3))
    rng = np.random.default_rng(0)
    for episode in range(20):
        pushes = [Push(step=s, vector=(rng.choice([-3.0, 3.0]), 0.0)) for s in range(5, 100, 7)]
        env.reset(seed=episode, options={"events": [Barrier(0, 0), Barrier(1, 0), *pushes]})
        for _ in range(100):
            action = np.clip(rng.uniform(-1, 1, size=2) + [0.0, 0.6], -1, 1)
            x = env.step(action)[4]["position"][0]
            assert abs(x) < env.config.barrier_x


def test_agent_on_the_line_cannot_pass():
    # Found in review: without noise the scripted agent stands exactly on x = -3.0
    # at step 28. A barrier closing then must still stop it reaching the goal.
    env = TMaze(QUIET)
    env.reset(seed=0, options={"events": [Barrier(side=0, start=28)]})
    infos = scripted_left(env, 100)
    assert infos[27]["position"][0] == -env.config.barrier_x
    assert all(i["goal"] is None for i in infos)
    assert min(i["position"][0] for i in infos) == -env.config.barrier_x
    env.step((1.0, 0.0))
    assert env.unwrapped._position[0] > -env.config.barrier_x  # it can step back


def test_brief_barrier_lifts():
    env = TMaze(QUIET)
    env.reset(seed=0, options={"events": [Barrier(side=0, start=0, end=45)]})
    infos = scripted_left(env, 60)
    before, after = infos[:44], infos[44:]  # infos[k] is the state after step k
    assert all(i["goal"] is None for i in before)
    assert before[-1]["position"][0] > -env.config.barrier_x  # waiting at the barrier
    assert any(i["goal"] == 0 for i in after)


def test_barrier_flags_are_observed():
    env = TMaze()
    obs, info = env.reset(seed=0, options={"events": [Barrier(side=1, start=5, end=12)]})
    for _ in range(20):
        t = info["t"]  # the observation describes the barriers for the next step, t
        closed = 1.0 if 5 <= t < 12 else 0.0
        assert obs[2] == 0.0 and obs[3] == closed
        assert info["barriers"] == (False, bool(closed))
        obs, _, _, _, info = env.step(env.action_space.sample())


def test_push_moves_the_agent():
    env = TMaze(QUIET)
    env.reset(seed=0, options={"events": [Push(step=20, vector=(1.0, 0.0))]})
    for _ in range(16):  # up to the cross-bar's centre line, x = 0
        env.step((0.0, 1.0))
    xs, pushed = [], []
    for _ in range(16, 24):  # steps 16..23 with no movement of its own
        info = env.step((0.0, 0.0))[4]
        xs.append(info["position"][0])
        pushed.append(info["pushed"])
    assert xs == pytest.approx([0, 0, 0, 0, 0.5, 1.0, 1.0, 1.0])
    assert pushed == [False] * 4 + [True, True] + [False] * 2


def test_push_stops_at_walls():
    env = TMaze(QUIET)
    env.reset(seed=0, options={"events": [Push(step=0, vector=(5.0, 0.0), duration=1)]})
    info = env.step((0.0, 0.0))[4]
    assert env.is_free(info["position"])
    assert info["position"][0] == 0.0  # the whole push would leave the stem, so it is dropped


def test_schedule_adds_an_event_mid_episode():
    env = TMaze()
    env.reset(seed=0)
    for _ in range(3):
        env.step((0.0, 1.0))
    env.schedule(Barrier(side=0, start=5))
    flags = [env.step((0.0, 1.0))[0][2] for _ in range(4)]  # observations for steps 4..7
    assert flags == [0.0, 1.0, 1.0, 1.0]


def test_events_do_not_depend_on_behaviour():
    config = MazeConfig(disturbances=DisturbanceConfig(p_barrier=0.5, p_push=0.5))
    for seed in range(50):
        events = []
        for action in [(0.0, 1.0), (-1.0, -1.0)]:
            env = TMaze(config)
            env.reset(seed=seed)
            for _ in range(30):
                env.step(action)
            events.append(env.events)
        assert events[0] == events[1]


def test_training_rates_and_onsets():
    config = DisturbanceConfig(held_out_onsets=(20, 30, 40))
    rng = np.random.default_rng(0)
    episodes = [sample_events(rng, config) for _ in range(2000)]
    barriers = [e for events in episodes for e in events if isinstance(e, Barrier)]
    pushes = [e for events in episodes for e in events if isinstance(e, Push)]
    assert len(barriers) / 2000 == pytest.approx(0.25, abs=0.03)
    assert len(pushes) / 2000 == pytest.approx(0.25, abs=0.03)
    brief = [b for b in barriers if b.end is not None]
    assert len(brief) / len(barriers) == pytest.approx(0.5, abs=0.06)
    assert all(5 <= b.end - b.start <= 15 for b in brief)
    onsets = [b.start for b in barriers] + [p.step for p in pushes]
    assert all(10 <= s <= 60 and s not in (20, 30, 40) for s in onsets)
    assert {b.side for b in barriers} == {0, 1}
    assert {p.vector for p in pushes} == {(-1.0, 0.0), (1.0, 0.0)}


def test_plot_draws_barrier():
    from attractor_options.envs.plot import plot_maze

    assert len(plot_maze(MazeConfig()).lines) == 0
    assert len(plot_maze(MazeConfig(), barriers=(True, False)).lines) == 1
