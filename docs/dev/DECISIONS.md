# Decisions

Each entry has: date, decision, alternatives considered, reason, related milestone or block, and status. Entries are not edited after the fact. To change a decision, add a new entry that supersedes the old one, and mark the old one `superseded by D-xxx`.

Status values: `agreed` (settled with the lead) · `proposed` (suggested by Claude, awaiting the lead) · `superseded`

Entries D-001 to D-015 were first kept as a table in `docs/decisions.md` (D1–D15) and moved here on 2026-12-17 without changing their content; they come from work plan 1 (commit d96d271). D-007, D-016 and D-017 described an earlier setup and were deleted at the lead's request (2026-12-17) when work moved to the Linux server; D-018 to D-020 replace them.

---

### D-001: The option state has its own memory
- **Date:** 2026-12-17
- **Status:** agreed
- **Decision:** `c[t+1] = f(c[t], z[t])`.
- **Alternatives:** `c` as a function of `z` alone.
- **Why:** if `c` depended only on `z` it would add no information and couldn't represent commitment.
- **Block:** M4

### D-002: Condition the policy and value on `c`, rather than adding `c` to `z`
- **Date:** 2026-12-17
- **Status:** agreed
- **Decision:** `π(a | z, c)` and `Q(z, a, c)`.
- **Alternatives:** adding `c` to the latent `z`.
- **Why:** adding could push the latent somewhere `Q` is unreliable, and breaks TD-MPC2's normalised latent.
- **Block:** M4

### D-003: The dynamics model doesn't see `c`
- **Date:** 2026-12-17
- **Status:** agreed
- **Decision:** the dynamics stay `d(z, a)`.
- **Why:** an intention shouldn't change the physics.
- **Block:** M4

### D-004: Options are rewarded for being predictable within and diverse between
- **Date:** 2026-12-17
- **Status:** agreed
- **Decision:** a DADS-style objective, not low entropy alone.
- **Alternatives:** rewarding low entropy only.
- **Why:** low entropy alone favours a single dull option.
- **Block:** M5

### D-005: The first test is a symmetric two-goal maze, with the chosen goal sometimes blocked
- **Date:** 2026-12-17
- **Status:** agreed
- **Why:** tests both holding and letting go.
- **Block:** M1

### D-006: Add a GRU agent (agent D)
- **Date:** 2026-12-17
- **Status:** proposed
- **Why:** separates attractor dynamics from memory in general. Without it, a win for the attractor could simply mean that any memory helps.
- **Block:** M4

### D-008: Start with a Hopfield-style attractor
- **Date:** 2026-12-17
- **Status:** proposed
- **Why:** differentiable, discrete at high β, and has known thresholds to test against.
- **Block:** M3

### D-009: The planner carries the current `c` forward
- **Date:** 2026-12-17
- **Status:** proposed
- **Decision:** the planner doesn't pick a new `c` at each step.
- **Alternatives:** choosing `c` afresh at every step.
- **Why:** choosing afresh at every step would bypass the persistence we want to test.
- **Block:** M4

### D-010: Train `f` through the policy objective over short unrolls, starting from the stored `c`
- **Date:** 2026-12-17
- **Status:** proposed
- **Alternatives:** long unrolls.
- **Why:** long unrolls give vanishing or exploding gradients near basin boundaries.
- **Block:** M4

### D-011: Use 4 options, with 2 and 8 as checks
- **Date:** 2026-12-17
- **Status:** proposed
- **Alternatives:** 2 options, one per goal.
- **Why:** using 2 would build the answer into the agent.
- **Block:** M4

### D-012: Episodes have a fixed length and the agent stays at the goal once it arrives
- **Date:** 2026-12-17
- **Status:** proposed
- **Alternatives:** episodes that end when a goal is reached.
- **Why:** avoids having to predict episode endings.
- **Block:** M1

### D-013: Each experiment gets its own top-level folder, starting with `attractor_options/`
- **Date:** 2026-12-17
- **Status:** proposed
- **Why:** follows `CLAUDE.md`; shared code is split out only when a second project needs it.
- **Block:** 000

### D-014: The mouse is the reference animal
- **Date:** 2026-12-17
- **Status:** agreed (likely; can be revisited)
- **Why:** Tyler's choice. Mouse studies exist on both commitment and routes around barriers.
- **Block:** M6, M7

### D-015: Manuscripts stay out of git
- **Date:** 2026-12-17
- **Status:** agreed
- **Why:** unpublished drafts; the folder is in `.gitignore`.
- **Block:** all

### D-018: Work on the Linux GPU server; device "auto" means CUDA, otherwise CPU
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17)
- **Decision:** all work happens on the Linux server (RTX 4090). `get_device` accepts "auto", "cpu" and "cuda". While the shared GPU is in use by others, runs go on CPU; we don't work around another user's GPU setup.
- **Alternatives:** also supporting Apple's MPS backend.
- **Why:** the lead now works only on the server, so MPS code would be untested dead code.
- **Block:** 000

### D-019: One conda environment per project, on /data
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17)
- **Decision:** Python 3.11 from miniforge (Linux x86_64) at `/data/tyler/miniforge3`, one environment per project, with the package installed in editable mode. pip's cache and temporary files also live on `/data` (set in `~/.bashrc`).
- **Alternatives:** one shared environment; installing under the home folder.
- **Why:** keeps projects independent. The root disk, which holds `/home`, is small and shared, and filled up when the environment was first installed there.
- **Block:** 000

### D-020: Write a small TD-MPC2 instead of forking the official code
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17)
- **Alternatives:** forking the official TD-MPC2 code.
- **Why:** a small version is easier to follow, and runs on CPU when the shared GPU is busy. Any code adapted from the official code keeps its MIT notice.
- **Block:** M2

### D-021: The maze is a T-maze
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17, with the block 001 brief)
- **Decision:** a start stem leading to a cross-bar, with a goal at each end of the cross-bar. Axis-aligned corridors one unit wide.
- **Alternatives:** a Y-maze, where the arms split at an angle; an open arena with two goals.
- **Why:** the T-maze is the standard rodent apparatus for spatial choice and deliberation at the choice point, and axis-aligned walls keep movement and barriers simple. An open arena has no clear choice point.
- **Block:** 001

### D-022: Movement has no momentum
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17, with the block 001 brief)
- **Decision:** each step moves the agent by its action (capped at norm 1, times the speed) plus noise. No velocity is carried from one step to the next.
- **Alternatives:** a point mass with momentum.
- **Why:** inertia keeps an agent going the way it was going, a kind of commitment built into the body, which would confound the hold test.
- **Block:** 001

### D-023: A goal pays its value once, on arrival
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17, with the block 001 brief)
- **Decision:** reaching a goal pays its value on that step; the agent then stays at the goal (D-012) and receives no further reward.
- **Alternatives:** paying the value on every step spent at the goal; adding a cost per step.
- **Why:** returns are easy to compare across agents (the value of the goal reached, discounted by arrival time), and the discount alone already rewards arriving sooner.
- **Block:** 001

### D-024: A barrier stands across the arm just in front of the goal
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17, with the block 002 brief)
- **Decision:** a closed arm has a wall across it at |x| = 3.0 (the goal circle starts at 3.5). Moves that would cross the line are blocked.
- **Alternatives:** a barrier at the arm's entrance; a barrier halfway along the arm.
- **Why:** cuts the goal off wherever the agent is in the arm. At the entrance it would shut an agent already in the arm in with its goal; halfway, an agent past the middle could still reach the goal.
- **Block:** 002

### D-025: Barriers are observed from anywhere, as one flag per arm
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17, with the block 002 brief)
- **Decision:** the observation is the scaled position plus two flags, 1.0 while that arm is closed. Pushes are not observed directly.
- **Alternatives:** seeing a barrier only from nearby (the workplan's secondary version, kept for later).
- **Why:** the workplan's main version; keeps the task Markov, consistent with A-009 and D-003.
- **Block:** 002

### D-026: Disturbance timing never depends on the agent
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17, with the block 002 brief)
- **Decision:** events are fixed by the probe schedule or drawn at reset from the environment's generator and a `DisturbanceConfig`. Training onsets skip the probes' onset steps.
- **Alternatives:** triggering disturbances by the agent's position or choice.
- **Why:** behaviour-dependent timing produces the sunk-cost-like confound described by Ott et al. 2022. Held-out onsets keep the probes from testing memorised timings (A-005).
- **Block:** 002

### D-027: A push is extra movement over a few steps
- **Date:** 2026-12-17
- **Status:** agreed (lead, 2026-12-17, with the block 002 brief)
- **Decision:** a push adds `vector / duration` to the agent's movement on each of `duration` steps (default 2), through the same wall and barrier checks.
- **Alternatives:** moving the agent instantly by the push vector.
- **Why:** reuses the collision rules, so a push can never put the agent outside the maze or through a barrier.
- **Block:** 002
