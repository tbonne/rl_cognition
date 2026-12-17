"""Block 001 checks: the T-maze's geometry, movement, goals, episode length and plot."""

from dataclasses import replace

import matplotlib
import numpy as np
import pytest

from attractor_options.envs import MazeConfig, TMaze

matplotlib.use("Agg")

UP, LEFT, RIGHT = (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)


def run_to_goal(env, side):
    """Walk up the stem to the cross-bar's centre line, then along it. Returns steps, rewards."""
    rewards = []
    for _ in range(env.config.episode_steps):
        y = env.unwrapped._position[1]
        action = UP if y < env.config.goals()[0, 1] else side
        _, reward, _, truncated, info = env.step(action)
        rewards.append(reward)
        if info["goal"] is not None or truncated:
            return len(rewards), rewards, info
    return len(rewards), rewards, info


def test_reset_gives_start_and_spaces():
    env = TMaze()
    obs, info = env.reset(seed=0)
    assert obs.shape == (2,)
    assert env.observation_space.contains(obs)
    np.testing.assert_allclose(info["position"], env.config.start)
    assert info["goal"] is None and info["t"] == 0


def test_agent_stays_inside_maze():
    env = TMaze()
    rng = np.random.default_rng(1)
    env.reset(seed=1)
    for _ in range(2000):
        # Random directions with an upward drift, so the paths reach the cross-bar
        # and the corners of the choice point, not just the stem.
        action = np.clip(rng.uniform(-1, 1, size=2) + [0.0, 0.6], -1, 1)
        obs, _, _, truncated, info = env.step(action)
        assert env.is_free(info["position"])
        assert env.observation_space.contains(obs)
        if truncated:
            env.reset()


def test_agent_slides_along_walls():
    env = TMaze(MazeConfig(noise_std=0.0))
    env.reset(seed=0)
    for _ in range(10):
        _, _, _, _, info = env.step((1.0, 1.0))  # diagonally into the stem's right wall
    x, y = info["position"]
    assert x <= 0.5
    step = env.config.speed / np.sqrt(2)
    assert y == pytest.approx(env.config.start[1] + 10 * step)


def test_large_actions_are_capped():
    env = TMaze(MazeConfig(noise_std=0.0))
    start = np.array(env.config.start)
    env.reset(seed=0)
    diagonal = np.linalg.norm(env.step((1.0, 1.0))[4]["position"] - start)
    env.reset(seed=0)
    straight = np.linalg.norm(env.step((1.0, 0.0))[4]["position"] - start)
    assert diagonal == pytest.approx(straight) == pytest.approx(env.config.speed)


def test_scripted_path_reaches_left_goal():
    env = TMaze(MazeConfig(noise_std=0.0))
    env.reset(seed=0)
    steps, rewards, info = run_to_goal(env, LEFT)
    assert info["goal"] == 0
    assert steps <= 35
    assert rewards[-1] == 1.0 and sum(rewards) == 1.0


def test_goal_values_are_adjustable():
    env = TMaze(MazeConfig(noise_std=0.0, goal_values=(1.0, 0.5)))
    env.reset(seed=0)
    _, rewards, info = run_to_goal(env, RIGHT)
    assert info["goal"] == 1
    assert rewards[-1] == 0.5


def test_goal_is_absorbing_and_pays_once():
    env = TMaze(MazeConfig(noise_std=0.0))
    env.reset(seed=0)
    _, _, info = run_to_goal(env, LEFT)
    at_goal = info["position"]
    for action in [RIGHT, (0.0, -1.0), (1.0, 1.0)]:
        _, reward, _, _, info = env.step(action)
        assert reward == 0.0
        np.testing.assert_array_equal(info["position"], at_goal)
        assert info["goal"] == 0


def test_episode_has_fixed_length():
    env = TMaze()
    env.reset(seed=2)
    rng = np.random.default_rng(2)
    for t in range(1, env.config.episode_steps + 1):
        _, _, terminated, truncated, info = env.step(rng.uniform(-1, 1, size=2))
        assert not terminated
        assert truncated == (t == env.config.episode_steps)
        assert info["t"] == t


def test_same_seed_same_path():
    actions = np.random.default_rng(3).uniform(-1, 1, size=(50, 2)) + [0.0, 0.5]

    def path(seed):
        env = TMaze()
        env.reset(seed=seed)
        return np.array([env.step(a)[4]["position"] for a in actions])

    np.testing.assert_array_equal(path(3), path(3))
    assert not np.array_equal(path(3), path(4))


def test_plot_trajectories_draws():
    from attractor_options.envs.plot import plot_trajectories

    config = replace(MazeConfig(), goal_values=(1.0, 0.5))
    paths = [np.array([[0, 0.5], [0, 2], [-2, 4.5]]), np.array([[0, 0.5], [0.2, 3], [3, 4.4]])]
    ax = plot_trajectories(config, paths, labels=["left", "right"])
    assert len(ax.lines) == 6  # a path, a start and an end marker for each
