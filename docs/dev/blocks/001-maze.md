# Block 001: Maze environment

**Status:** accepted (2026-12-17; brief approved 2026-12-17)
**Files:** `attractor_options/src/attractor_options/envs/__init__.py` (new), `attractor_options/src/attractor_options/envs/maze.py` (new), `attractor_options/src/attractor_options/envs/plot.py` (new), `attractor_options/tests/test_maze.py` (new)
**Decisions:** D-005, D-012; new D-021, D-022, D-023 (proposed) · **Assumptions:** new A-008, A-009 (proposed)

---

## Brief

**Goal.** A T-shaped 2D maze with a start stem, a choice point and two arms ending in goals of equal value. The agent moves continuously, its movement is noisy, and episodes have a fixed length. A plotting function draws the maze and agent paths. Pushes and barriers come in block 002; scripted agents and the probe measures in 003. M1 as a whole is done when the probe measures rank the scripted agents correctly (workplan Block 1).

**Why.** Every later milestone trains and tests agents in this maze, so its geometry, movement and reward decide what "holding" and "letting go" can look like. The noise matters for the question itself: near the choice point it breaks the left–right symmetry, so it is what lets dithering appear (workplan risk 1). The movement model also bears on risk 1: anything that carries the agent forward by itself would look like commitment, so the movement must have none (D-022).

**Inputs → outputs.**
- `MazeConfig` (frozen dataclass), all lengths in corridor widths:
  - `stem_length=4.0`, `arm_length=4.0`, `width=1.0`. Free space is the union of two rectangles: the stem, x ∈ [−0.5, 0.5], y ∈ [0, 4], and the cross-bar, x ∈ [−4.5, 4.5], y ∈ [4, 5].
  - `goal_radius=0.5`; goals at the arm ends, (−4, 4.5) for goal 0 (left) and (4, 4.5) for goal 1 (right).
  - `goal_values=(1.0, 1.0)`: the reward each goal pays.
  - `speed=0.25`: the largest step per time step. Crossing the corridor takes 4 steps, and the shortest path to a goal (~8 units) about 32 steps.
  - `noise_std=0.05`: standard deviation of Gaussian noise added to each step, per axis.
  - `episode_steps=100`: fixed episode length, about three times the shortest path, which leaves room for dithering, detours and (in 002) blocks.
  - `start=(0.0, 0.5)`: the start point, at the bottom of the stem on its centre line.
- `TMaze(gymnasium.Env)`, built from a `MazeConfig`:
  - `observation_space`: `Box(-1, 1, shape=(2,), float32)`, the agent's position scaled so the maze spans [−1, 1] on each axis.
  - `action_space`: `Box(-1, 1, shape=(2,), float32)`, a desired step direction and size. Actions with a norm above 1 are scaled down to norm 1, so diagonal moves aren't faster.
  - `reset(seed=None, options=None) -> (obs, info)`: puts the agent at `start`. Uses gymnasium's `self.np_random`, seeded through `reset(seed=...)`; training code derives that seed from the individual's generator (`set_seed`), so each individual is reproducible (A-006).
  - `step(action) -> (obs, reward, terminated, truncated, info)`: step = `speed · action + noise`, then movement against the walls (see design choices). `terminated` is always False and `truncated` is True at step `episode_steps` (D-012).
  - `info`: `position` (unscaled, shape (2,)), `goal` (None, 0 or 1: the goal reached, if any), `t` (step count).
  - `is_free(position) -> bool`: whether a point is inside the maze. Block 002 adds barriers by making parts of the maze not free.
- `plot_maze(config, ax=None)` and `plot_trajectories(config, trajectories, ax=None, labels=None)` in `plot.py`: draw the walls, the goals (shaded by value) and one line per trajectory, with its start and end marked. `trajectories` is a list of arrays of shape (steps + 1, 2), in unscaled maze coordinates.

**Design choices.**
- **A T-maze** (D-021, proposed). Rejected: a Y-maze, where the arms split at an angle. The T-maze is the standard rodent apparatus for spatial choice and deliberation at the choice point (Redish 2016 in the workplan), and its walls are axis-aligned, which keeps movement and barriers simple. Rejected: an open arena with two goals, which has no clear choice point.
- **Movement without momentum** (D-022, proposed): each step moves the agent by its action plus noise, with no velocity carried over. Rejected: a point mass with momentum. Inertia keeps an agent going the way it was going, which is a form of commitment built into the body, and would confound the hold test.
- **A goal pays its value once, on arrival, and the agent then stays there** (D-023, proposed, building on D-012). Rejected: (a) paying the value on every step spent at the goal, which gives the same ranking of behaviour but makes returns depend on arrival time in a way that is harder to read across agents; (b) a cost per step. With (a) rejected, the only pressure to arrive quickly is the discount, which TD-MPC2 already uses. See question 1.
- **Sliding along walls.** The step is applied one axis at a time: the x move is kept if it ends in free space, then the y move likewise. With axis-aligned walls this lets the agent slide along a wall instead of sticking to it. Rejected: cancelling the whole step on contact, which makes the agent stick at corners, including the corner at the choice point.
- **Arrival is checked at the end point of each step only.** At 0.25 per step and a goal radius of 0.5, the agent can't jump over a goal.
- **NumPy, single environment, gymnasium API.** Rejected: a batched torch environment. TD-MPC2 trains on one environment at a time, and this one costs microseconds per step. If M6's 50 runs turn out to be limited by the environment, batching it is a later block.

**Assumptions** (added to `ASSUMPTIONS.md` as `proposed`).
- **A-008: Gaussian noise on each step stands in for motor variability.** Independent noise per step, the same in every direction, of a fixed size. A mouse's variability is neither independent from step to step nor the same in every direction. The noise size sets how strongly the symmetry is broken at the choice point, so A-001 (that plain TD-MPC2 dithers) depends on it. *Check:* block 003 shows paths at a few noise sizes; M2 measures dithering at the chosen size.
- **A-009: the agent senses its position in the maze directly.** Its observation is where it is in maze coordinates (allocentric), not what it would see from where it stands (egocentric). This makes the task easier than a mouse's, and it makes position a memory of earlier choices (workplan risk 1). *Check:* the push probe in 003 and M2 tests whether position alone produces holding; an egocentric version is on the roadmap under Later, if needed.

**Links to the manuscripts.** The T-maze ties the project to the rodent choice-point literature the workplan uses (section 6). No new manuscript connection in this block.

**Out of scope.**
- Pushes and barriers, and what the agent observes about barriers (block 002).
- Scripted agents, probe tests and measures (block 003).
- Time remaining or goal values in the observation (question 3).
- A random start position (the noise breaks the symmetry; question 4).
- Batched or GPU environments.

**Test plan** (`tests/test_maze.py`; all run in well under a second, on CPU):

| Test | Behaviour it shows |
|---|---|
| `test_reset_gives_start_and_spaces` | `reset` puts the agent at `start`, and the observation is in the observation space with shape (2,) |
| `test_agent_stays_inside_maze` | 2,000 steps of random actions never leave free space, including at the corners of the choice point |
| `test_agent_slides_along_walls` | Pushing diagonally into a wall still moves the agent along it |
| `test_large_actions_are_capped` | An action of (1, 1) moves no farther than (1, 0), with noise off |
| `test_scripted_path_reaches_left_goal` | With noise off, "up the stem, then left" reaches goal 0 in about 32 steps and is paid `goal_values[0]` |
| `test_goal_values_are_adjustable` | With `goal_values=(1.0, 0.5)`, the right goal pays 0.5 |
| `test_goal_is_absorbing_and_pays_once` | After arrival, the agent doesn't move whatever it does, and later rewards are 0 |
| `test_episode_has_fixed_length` | `terminated` is always False, and `truncated` becomes True at exactly `episode_steps` |
| `test_same_seed_same_path` | Two runs with the same seed and actions give identical paths; a different seed gives a different one |
| `test_plot_trajectories_draws` | The plotting function runs on a few paths without error and returns an axis |

**Figure for the review.** `attractor_options/results/block-001/maze.png`: the maze with the scripted left and right paths (noise on, several seeds) and a few random-action paths, to show the geometry, the size of the noise and the wall sliding.

**Compute.** NumPy only, microseconds per step. Everything runs on CPU; the GPU is not needed.

**Questions for the lead.**
1. **Reward at the goal (D-023).** Pay the goal's value once on arrival (proposed), or on every step spent at the goal?
2. **Geometry (D-021).** Is a T-maze right, and are the sizes reasonable (a stem of 4 corridor widths, arms of 4, about 32 steps to a goal, episodes of 100 steps)?
3. **Time in the observation.** With fixed-length episodes, an agent that can't see the time can't tell that the episode is about to end. I propose leaving it out: the goals are reachable with plenty of time to spare, so it should rarely matter. Agree?
4. **Start position.** A fixed start on the stem's centre line (proposed), or a small random offset? With a fixed start, the noise alone decides which way the agent first leans.
5. **Noise size (A-008).** 0.05 per step (a fifth of a full step) is a starting guess. Block 003 will show paths at a few sizes before we fix it. Is that a reasonable plan?

**Lead (2026-12-17):** brief approved; agrees with the proposals in questions 1–5: the goal value is paid once on arrival; a T-maze with these sizes; no time in the observation; a fixed start; noise 0.05 as a starting guess, revisited in block 003. Also reconfirmed allocentric observations (A-009) after discussing an egocentric alternative, and dynamics without `c` (D-003).

---

## Walkthrough

**Reading order.**
1. **`envs/maze.py`, `MazeConfig`.** All the numbers in one frozen dataclass, plus the geometry: `rectangles()` gives free space as two rectangles (stem, cross-bar), `goals()` the two goal centres, and `is_free()` whether a point is inside the maze. The geometry lives on the config, not the environment, so plotting and (in block 003) probe code can use it without making an environment.
2. **`envs/maze.py`, `TMaze.step`.** The whole model in about 15 lines: if the agent is already at a goal, nothing moves and nothing is paid. Otherwise the action is clipped, its length capped at 1, scaled by `speed`, noise is added, the move is applied (`_move`), and arrival is checked (`_check_arrival`). The step counter decides truncation; `terminated` is always False.
3. **`envs/maze.py`, `_move` and `_check_arrival`.** Movement one axis at a time, and arrival at a goal's circle.
4. **`envs/maze.py`, `_observe` and `_info`.** The observation is the position scaled to [−1, 1]; `info` gives the unscaled position, the goal reached (None, 0 = left, 1 = right) and the step count.
5. **`envs/plot.py`.** `plot_maze` draws free space in white on grey and the goals shaded by value; `plot_trajectories` adds one line per path, with `o` at the start and `x` at the end.
6. **`tests/test_maze.py`.** The ten tests below. `run_to_goal` is the scripted "up the stem, then left or right" agent used by several of them.

**Key lines.**
- `if self._goal is None:` in `step`: the absorbing goal (D-012). After arrival, actions are ignored, the position is frozen and rewards are 0, but the episode still runs to `episode_steps`.
- `if norm > 1.0: a = a / norm`: without this, the diagonal action (1, 1) would move √2 times faster than (1, 0).
- `delta = c.speed * a + c.noise_std * self.np_random.normal(size=2)`: the only randomness in the environment, drawn from gymnasium's generator, which `reset(seed=...)` seeds. Training code must pass a seed derived from the individual's `set_seed` generator: an unseeded `reset()` gives a different, unrepeatable run each time (gymnasium's default).
- `for axis in (0, 1): ... if self.is_free(candidate)`: a move that would leave the maze is dropped for that axis only. This is what lets the agent slide along a wall and round the corners of the choice point. A dropped move means the agent can stop short of a wall by up to one step; with 0.25-sized steps in the stem it reaches the wall exactly.
- `return float(self.config.goal_values[i])  # paid once (D-023)`: the reward is paid on the arrival step only, because the next step takes the `self._goal is None` branch.

**See it run.**
```bash
cd attractor_options
conda run -n attractor-options python -c "
from attractor_options.envs import TMaze
env = TMaze(); obs, info = env.reset(seed=0)
for t in range(40):
    y = info['position'][1]
    obs, r, term, trunc, info = env.step((0, 1) if y < 4.3 else (-1, 0))
    if info['goal'] is not None: break
print(info, 'reward', r)
"
# {'position': array([-3.946..., 4.847...]), 'goal': 0, 't': 31} reward 1.0
```
With noise on, the scripted agent reached its goal in all 40 runs (20 per side, seeds 0–19), in 27–34 steps (median 31), as planned (~32).

**Figure.** `/data/tyler/data/cog_RL/rl_cognition/attractor_options/results/block-001/maze.png`
- *Left:* the scripted agent going left and right, 5 seeds each, noise 0.05. Look for: the paths wobble about 0.1–0.3 across the corridor, which is the size of the noise; they round the corner of the choice point without sticking; every path ends inside a goal.
- *Right:* 5 episodes of random actions. Look for: they never leave the bottom half of the stem in 100 steps (see open question 1).

**How the tests show it works.**

| Test | Behaviour checked |
|---|---|
| `test_reset_gives_start_and_spaces` | The agent starts at `start`; the observation has shape (2,) and lies in the observation space |
| `test_agent_stays_inside_maze` | 2,000 steps of random actions with an upward drift (so the cross-bar and the corners are visited) never leave free space, and every observation stays in [−1, 1] |
| `test_agent_slides_along_walls` | Moving diagonally into the stem's wall still moves the agent up by the full vertical part of each step |
| `test_large_actions_are_capped` | (1, 1) moves exactly as far as (1, 0): one `speed` |
| `test_scripted_path_reaches_left_goal` | Without noise, "up, then left" reaches goal 0 within 35 steps, and the episode pays exactly 1.0 |
| `test_goal_values_are_adjustable` | With `goal_values=(1.0, 0.5)`, the right goal pays 0.5 |
| `test_goal_is_absorbing_and_pays_once` | After arrival, three different actions leave the position unchanged and pay 0 |
| `test_episode_has_fixed_length` | `terminated` is never True; `truncated` is True at step 100 and only there |
| `test_same_seed_same_path` | The same seed and actions give an identical path; a different seed gives a different one |
| `test_plot_trajectories_draws` | The plot runs, with a line, a start and an end marker per path |

Block 001's goal is met. M1's *Done when* (the probe measures rank the scripted agents correctly) needs blocks 002 and 003.

**Checks made during review** (no bugs found, so no fixes):
- The corners of the choice point: (0.5, 4.0) and (0.75, 4.0) are free, (0.75, 3.99) is not, so the agent can't cut the corner through the wall.
- The observation is exactly −1 or 1 at the maze's edges.
- A noise-free path can turn from the stem into an arm and reach the goal (34 steps with a diagonal turn).
- After truncation, further `step` calls keep returning `truncated=True` and keep moving the agent. Gymnasium leaves this undefined; callers reset after truncation, as the tests do.

**Differences from the brief.**
- `is_free` lives on `MazeConfig`, with `TMaze.is_free` calling it, so the geometry can be used without an environment. The brief's `TMaze.is_free` is still there.
- Blocked moves stop the agent short of a wall by up to one step, rather than exactly at it (see Key lines). The brief didn't specify this.
- `plot_maze` takes the config rather than an environment, as the brief's signature says, and also writes each goal's value on it.

**Open questions.**
1. **A random policy never reaches a goal.** In 200 episodes of uniformly random actions, none reached a goal: a goal is about 8 units away, and a random walk with 0.25-sized steps covers about 1.4 units in 100 steps. TD-MPC2 starts training with random actions, and its planner adds noise around its plans, so with a single reward on arrival it may never see a reward. This doesn't change block 001, but the M2 training blocks (006, 007) will need an answer. Possible answers: random start positions during training only, longer early episodes, or seeding the replay buffer with some scripted episodes. I've noted it on block 006 in the roadmap; it will be a question in that brief. Is that the right place to decide it?
   **Lead (2026-12-17):** yes, decide it in block 006.
