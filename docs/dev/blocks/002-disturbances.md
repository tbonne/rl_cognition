# Block 002: Disturbances (pushes and barriers)

**Status:** accepted (2026-12-17; brief approved 2026-12-17)
**Files:** `attractor_options/src/attractor_options/envs/disturbances.py` (new), `attractor_options/src/attractor_options/envs/maze.py`, `attractor_options/src/attractor_options/envs/plot.py`, `attractor_options/src/attractor_options/envs/__init__.py`, `attractor_options/tests/test_disturbances.py` (new), `attractor_options/tests/test_maze.py` (observation shape only)
**Decisions:** D-012, D-021, D-022; new D-024, D-025, D-026, D-027 (proposed) · **Assumptions:** A-005; new A-010, A-011 (proposed)

---

## Brief

**Goal.** Add the two disturbances the probes need to the maze: **pushes** (a brief shove) and **barriers** (a wall that closes an arm, for good or for a few steps). They can be scheduled exactly, for the probes in block 003, or drawn at random in training episodes, so the agents have met them before the test (A-005). Block 003 then writes the probes themselves and their measures.

**Why.** The two main measures need these two disturbances: switches after a push (should the agent hold?) and steps to abandon a blocked goal (does it let go?). Two details from the workplan shape the design:
- **Timing set by us, not by the agent** (Ott et al. 2022, workplan section 6): if a block came when the agent did something, long times on a goal could be the trials it already valued most. So every onset time is drawn or fixed independently of the agent's behaviour.
- **Experienced in training, held out at test** (A-005, accepted): training episodes include both disturbances, but never at the onset times the probes use.

**Inputs → outputs.**
- In `disturbances.py`:
  - `Push(step: int, vector: tuple[float, float], duration: int = 2)`: from `step`, adds `vector / duration` to the agent's movement on each of `duration` steps. Walls and barriers stop it as they stop any move.
  - `Barrier(side: int, start: int, end: int | None = None)`: the arm on `side` (0 = left, 1 = right) is closed for steps `start` ≤ t < `end` (`None` = to the end of the episode).
  - `DisturbanceConfig` (frozen dataclass), the training distribution:
    - `p_barrier=0.25`: share of episodes with one barrier; its side is drawn at random.
    - `p_brief=0.5`: share of those barriers that lift again, after `brief_steps=(5, 15)` steps (uniform, inclusive).
    - `p_push=0.25`: share of episodes with one push, horizontal, left or right at random, of length `push_size=1.0` (one corridor width) over 2 steps.
    - `onset_steps=(10, 60)`: onsets are uniform in this range (inclusive), drawn independently for the barrier and the push.
    - `held_out_onsets=()`: onset steps never used in training. Block 003 fills these with the probe onsets.
  - `sample_events(rng: np.random.Generator, config: DisturbanceConfig) -> list[Push | Barrier]`: one episode's events. Only `rng` and `config` decide them, never the agent.
- In `maze.py`:
  - `MazeConfig` gains `barrier_x=3.0` (where a barrier stands across each arm, as a distance from the centre line; the goal circle starts at 3.5) and `disturbances: DisturbanceConfig | None = None` (None = no random disturbances, as in block 001).
  - `reset(seed, options)`: `options={"events": [...]}` schedules exactly those events and nothing random (probes). Otherwise, if `config.disturbances` is set, events are drawn with `sample_events(self.np_random, ...)` (training).
  - `schedule(event)`: adds an event during an episode, for probes that pick the barrier's side when it appears (block 003: "the chosen arm"). Its timing must still come from the probe schedule, not from the agent.
  - Observation becomes shape **(4,)**: the scaled position, then one flag per arm, 1.0 if that arm is closed now, else 0.0 (D-025).
  - `info` gains `barriers` (the two flags as booleans) and `pushed` (whether a push acted on this step).
- In `plot.py`: `plot_maze(config, ax=None, barriers=(False, False))` draws closed arms' barriers as thick red lines; `plot_trajectories` passes `barriers` through.

**Design choices.**
- **The barrier stands just in front of the goal** (D-024, proposed), across the arm at |x| = 3.0. Wherever the agent is in the arm, the goal is then cut off. Rejected: a barrier at the arm's entrance, which would leave an agent already in the arm shut in with its goal, or a barrier halfway, which would let an agent past the half-way point reach the goal anyway. The one case left over: an agent in the half-unit strip between the barrier and the goal when it appears can still reach the goal. Probe timings in block 003 avoid that, and the training schedule doesn't need to.
- **Barriers are seen from anywhere, as two flags** (D-025, proposed), following the workplan's main version and the allocentric observation (A-009). Rejected for now: seeing a barrier only from nearby, which is the workplan's secondary version (roadmap, Later). Pushes aren't observed directly: the agent sees its position change.
- **A barrier blocks any move that would cross its line**, not just moves that end inside it. Movement checks only where a step ends, so a thin wall could otherwise be jumped by a large enough step. Rejected: a thick barrier, which still fails for a big enough push or noise draw. The same per-axis rule as walls applies, so the agent slides along a barrier as along a wall.
- **Events are scheduled at reset, from `rng` and the config only** (D-026, proposed). This makes the Ott et al. requirement checkable: the same seed gives the same events whatever the agent does (tested). Rejected: triggering disturbances by the agent's position or choice, which is exactly the confound.
- **A push is extra movement over 2 steps, not a jump** (D-027, proposed). It goes through the same wall and barrier checks as the agent's own moves, so it can't put the agent outside the maze. Rejected: moving the agent instantly by the push vector, which would need its own collision handling.
- **One barrier and one push at most per training episode**, with independent onsets. Enough for the agents to meet each kind often; more would make episodes about disturbances rather than goals.

**Assumptions** (added to `ASSUMPTIONS.md` as `proposed`).
- **A-010: a one-width push is "small".** A push of 1.0 (four full steps) over 2 steps is large enough to move the agent noticeably toward the other arm, but leaves its goal clearly reachable. The probe needs exactly this: holding should be the right answer. *Check:* block 003 shows the scripted "always hold" agent still reaching its goal after the probe push, in about 4–6 extra steps.
- **A-011: the training rates give enough experience.** A barrier in 25% of training episodes (half of them brief) and a push in 25% are frequent enough that probe behaviour reflects learnt responses, not novelty (refines A-005), and rare enough that the agents still mainly learn to reach goals. *Check:* in M2, compare agent A's behaviour on training-style disturbances with the probes; adjust the rates if barriers are rarely met in a closed arm.

**Links to the manuscripts.** None new. Barriers link to the Shamash et al. obstacle work already in the workplan (section 6).

**Out of scope.**
- The probe tests and measures, and choosing the probe onsets and "the chosen arm" (block 003).
- Barriers seen only from nearby (roadmap, Later).
- Pushes in the stem's direction, or more than one barrier or push per episode.
- Changing the goals' values during an episode.

**Test plan** (`tests/test_disturbances.py`; all well under a second, on CPU):

| Test | Behaviour it shows |
|---|---|
| `test_no_disturbances_by_default` | With the default config, no events happen and the barrier flags stay 0: block 001's behaviour is unchanged |
| `test_barrier_blocks_the_goal` | With the left arm closed from step 0, the scripted "up, then left" agent never reaches goal 0 and never crosses x = −3.0 |
| `test_barrier_cannot_be_jumped` | With large noise (0.3) and pushes toward the barrier, 2,000 steps never cross a closed barrier's line |
| `test_brief_barrier_lifts` | With the left arm closed for steps 0–20, the scripted agent waits at the barrier, then reaches goal 0 after it lifts |
| `test_barrier_flags_are_observed` | The observation's last two entries match which arms are closed, at every step, including the step it closes and the step it lifts |
| `test_push_moves_the_agent` | With noise off, a push of (1, 0) at step 20 in the cross-bar moves the agent 0.5 on each of 2 steps, on top of its own move |
| `test_push_stops_at_walls` | A large push into a wall leaves the agent inside the maze |
| `test_schedule_adds_an_event_mid_episode` | A barrier added with `schedule` during an episode closes the arm from its `start` step |
| `test_events_do_not_depend_on_behaviour` | Same seed, two very different action sequences: identical events (Ott et al.) |
| `test_training_rates_and_onsets` | Over 2,000 sampled episodes: barrier and push shares near 25%, brief share near 50%, onsets within (10, 60), no onset in `held_out_onsets` |
| `test_plot_draws_barrier` | `plot_maze` with a closed arm adds the barrier line |

`test_maze.py::test_reset_gives_start_and_spaces` changes from shape (2,) to (4,); nothing else in block 001's tests changes.

**Figure for the review.** `attractor_options/results/block-002/disturbances.png`: three panels with the scripted "up, then left" agent: a push toward the right arm at the choice point; a permanent block of the left arm; a brief block of the left arm. The barriers are drawn on the maze.

**Compute.** NumPy only. CPU.

**Questions for the lead.**
1. **Barrier position (D-024).** Just in front of the goal (|x| = 3.0), so the goal is cut off wherever the agent is in the arm. Agree, or would you rather the barrier close the arm's entrance, as in a classic blocked-path maze?
2. **Training rates (A-011).** A barrier in 25% of episodes (half lifting after 5–15 steps) and a push in 25%, onsets in steps 10–60. Reasonable starting values?
3. **Push size (A-010).** One corridor width over 2 steps. Is that the right size for "a brief shove", or should it be bigger, so holding is a harder test?
4. **Pushes in training.** The workplan only says barriers appear in training, but A-005's reasoning applies to pushes too, so I've included them. Agree?
5. **Observing barriers (D-025).** Two flags the agent always sees, as in the workplan's main version. OK?

**Lead (2026-12-17):** 1. barrier in front of the goal, for now. 2. yes. 3. try one corridor width. 4. yes, pushes in training too. 5. barriers seen from anywhere for now (option B). A sight-limited version (seen within a distance, with a clear line of sight) becomes a later block. Reasons discussed: in a T-maze, line of sight is clear along the whole cross-bar, so only a short sight distance makes a difference. A short one makes the agent remember the barrier (memory confound, observation no longer complete, against D-003's basis), and makes the moment the agent learns of the block depend on where it is (the Ott et al. confound D-026 avoids).

---

## Walkthrough

**Reading order.**
1. **`envs/disturbances.py`, `Push` and `Barrier`.** Two small frozen dataclasses. `Push.displacement(t)` gives the extra movement for step t (or None); `Barrier.active(t)` says whether the arm is closed at step t. Steps count from 0: an event at step t acts during the t-th call to `step` after `reset`.
2. **`envs/disturbances.py`, `DisturbanceConfig` and `sample_events`.** The training distribution, and the function that draws one episode's events from a random generator. Note what it doesn't take: the environment, the agent or its position. That is the Ott et al. requirement (D-026) made structural.
3. **`envs/maze.py`, `reset`.** Three cases: a probe passes `options={"events": [...]}` and gets exactly those; otherwise training draws events from `self.np_random` if `config.disturbances` is set; otherwise none (as in block 001).
4. **`envs/maze.py`, `barriers`, `events` and `schedule`.** `barriers(t)` says which arms are closed at step t (default: the next step); `schedule(event)` adds an event mid-episode, for block 003's "close the chosen arm".
5. **`envs/maze.py`, `step` and `_move`.** Pushes are added to the step's movement, then the move goes through the same per-axis checks as before, now with `_crosses_barrier` for x moves.
6. **`envs/maze.py`, `_observe` and `_info`.** The two barrier flags join the observation; `info` gains `barriers` and `pushed`.
7. **`envs/plot.py`.** `barriers=(left, right)` draws closed arms' barriers in red.
8. **`tests/test_disturbances.py`.** The tests below. `scripted_left` is the "up, then left" agent.

**Key lines.**
- `(x_old - line) * (x_new - line) <= 0` in `_crosses_barrier`: true if the move would cross the barrier's line or land on it. Checking crossings, not end points, is what stops a large step (noise or a push) jumping a thin barrier.
- `if x_old == line: if abs(x_new) > abs(line): return True`: the review fix (below). An agent standing exactly on the line when the barrier closes may step back, but not on toward the goal.
- `self._events = sample_events(self.np_random, self.config.disturbances)` in `reset`: training events come from the environment's own generator, so they are reproducible from the seed and can't depend on what the agent does next.
- `left, right = self.barriers()` in `_observe`: the flags describe the **next** step, so the agent sees a barrier in the observation before it can first run into it.
- `delta = delta + push`: a push is just extra movement (D-027). If it would carry the agent through a wall, that axis's whole move (the agent's own included) is dropped, as for any move.

**See it run.**
```bash
cd attractor_options
conda run -n attractor-options python -c "
from attractor_options.envs import TMaze, Barrier
env = TMaze(); obs, info = env.reset(seed=0, options={'events': [Barrier(side=0, start=22, end=35)]})
for t in range(60):
    y = info['position'][1]
    obs, r, term, trunc, info = env.step((0, 1) if y < 4.3 else (-1, 0))
    if t in (20, 21, 33, 34): print(t, obs.round(2), info['barriers'])
    if info['goal'] is not None: break
print('goal', info['goal'], 'at step', info['t'])
"
```
The flags in the observation turn on for step 22 (in the observation after step 21) and off for step 35, and the agent reaches goal 0 at step 38 instead of about 31.

**Figure.** `/data/tyler/data/cog_RL/rl_cognition/attractor_options/results/block-002/disturbances.png`, with the scripted "up, then left" agent (it always holds), noise 0.05, seeds 0–4:
- *Left, push:* a push of 1.0 to the right at the choice point (step 18). Look for: a sideways jump of about one corridor width, then the paths return left; all 5 reach goal 0, in 34–37 steps rather than about 31. That is 3–6 extra steps, in line with A-010's check (about 4–6); block 003 makes the check formally.
- *Middle, permanent block:* the left arm is closed from step 22. Look for: the paths pile up against the red line and never reach the goal. A holding agent never lets go.
- *Right, brief block:* closed for steps 22–34. Look for: the same pile-up, then all 5 reach goal 0 at step 38.

**How the tests show it works.**

| Test | Behaviour checked |
|---|---|
| `test_no_disturbances_by_default` | Default config: no events, flags always 0, `pushed` always False; block 001's behaviour is unchanged |
| `test_barrier_blocks_the_goal` | Left arm closed from step 0: the scripted agent never reaches goal 0 or crosses x = −3.0 |
| `test_barrier_cannot_be_jumped` | Noise 0.3, both arms closed, repeated pushes of 3.0 toward the barriers: 2,000 steps, |x| always below 3.0 |
| `test_agent_on_the_line_cannot_pass` | Added in review: the agent standing exactly on x = −3.0 when the barrier closes doesn't reach the goal, and can step back |
| `test_brief_barrier_lifts` | Closed for steps 0–44: the agent waits at the barrier, then reaches goal 0 after it lifts |
| `test_barrier_flags_are_observed` | The flags match the barrier at every step, including the steps it closes and lifts |
| `test_push_moves_the_agent` | Noise off, no own movement: a push of (1, 0) at step 20 moves the agent 0.5 at steps 20 and 21, and `pushed` is True on exactly those steps |
| `test_push_stops_at_walls` | A push of 5.0 in the stem is dropped rather than carrying the agent out of the maze |
| `test_schedule_adds_an_event_mid_episode` | A barrier scheduled at step 3 for step 5 shows in the observation from step 5 |
| `test_events_do_not_depend_on_behaviour` | 50 seeds, two very different action sequences: identical events (Ott et al.) |
| `test_training_rates_and_onsets` | 2,000 episodes: barrier and push shares within 0.03 of 25%, brief share within 0.06 of 50%, brief lengths 5–15, onsets in 10–60 and never at the held-out steps, both sides and directions used |
| `test_plot_draws_barrier` | A closed arm adds one line to the plot |

All 27 tests pass (12 here, 15 from blocks 000 and 001), and lint is clean. M1's *Done when* still needs block 003.

**Fixes made during review.**
- **An agent exactly on a barrier's line could walk through to the goal.** The build let an agent on the line leave it in either direction, so it couldn't get stuck. Without noise, the scripted agent stands exactly on x = −3.0 at step 28 (its steps are 0.25 long), and a barrier closing then didn't stop it: it reached the goal. Now it may only step back toward the centre. `test_agent_on_the_line_cannot_pass` covers this case.

**Differences from the brief.**
- `test_brief_barrier_lifts` closes the barrier for steps 0–44, not 0–20, because the scripted agent first reaches the barrier around step 27.
- `TMaze` gains `barriers(t)` and an `events` property, beyond the brief's interface; block 003 can use both.
- The flags describe the next step (see Key lines). The brief didn't specify this.
- `test_agent_on_the_line_cannot_pass` is added (review fix).

**Open questions.**
1. **Most training disturbances come too late to matter (A-011).** In 2,000 training-style episodes with an agent that runs straight to a goal (it arrives at about step 31): of 482 pushes, 292 (61%) started after it had arrived, 48 (10%) in the stem, where a sideways push is mostly lost against the walls, and 142 (29%) in the cross-bar. Of 495 barriers, 287 (58%) started after arrival, and half of the rest closed the arm the agent wasn't using. So only about 5% of episodes put a barrier in front of the agent before it arrives, not 25%. Agents that are still learning are slower, so more of their disturbances land in time, but a trained agent will meet few. Options:
   - (a) Leave it, and judge it in M2, where A-011 is checked.
   - (b) Move the onset range earlier, e.g. steps 10–30, so most disturbances land while a competent agent is still travelling. Timing would still be set by us and independent of the agent (D-026).
   - (c) Raise the rates.

   Which do you prefer? I'd suggest (b), with the exact range set in block 003 once the probe onsets (held out) are chosen.

   **Lead (2026-12-17):** (b): move the onsets earlier; set the range in block 003. `DisturbanceConfig.onset_steps` keeps its default (10, 60) until then.
