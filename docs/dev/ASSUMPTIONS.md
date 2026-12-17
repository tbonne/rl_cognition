# Assumptions

Every assumption the experiment rests on is listed here: about the task, the agents, what the measures mean, the comparison with the mouse, and whether the work is feasible. Claude may **propose** entries. Only the project lead can mark one `approved` or `rejected`, and only by saying so explicitly.

Status values: `proposed` · `approved` · `rejected` · `superseded`

Entries A-001 to A-006 come from work plan 1 (commit d96d271). They were first kept as a table in `docs/decisions.md` (A1–A6) and moved here on 2026-12-17 without changing their content.

---

### A-001: Plain TD-MPC2 dithers near the choice point
- **Status:** accepted
- **Assumption:** plain TD-MPC2 dithers enough near the choice point to leave room for improvement.
- **How we check it:** the M2 gate.

### A-003: The planner's choices will be influenced by `c`
- **Status:** accepted
- **How we check it:** the forced-option test in M5.

### A-004: An option's outcome is the agent's later position
- **Status:** accepted
- **Assumption:** an option's "outcome" can be measured as the agent's later position. This is simple to interpret, but it tells the agent that place matters.
- **How we check it:** try the latent state instead once the position version works.

### A-005: Barriers must be experienced in training
- **Status:** accepted
- **Assumption:** barriers must be experienced in training, or the probes only test reactions to novelty.
- **How we check it:** probe timings are held out from training.

### A-006: Each training seed is one individual
- **Status:** accepted
- **Assumption:** each training seed can be treated as one individual, as in an animal study.
- **How we check it:** fixed by the design; all statistics are computed across seeds.
- **In code:** `set_seed` in `attractor_options/src/attractor_options/utils.py`.

### A-007: About 50 training runs are feasible on the server
- **Status:** accepted
- **Assumption:** about 50 training runs (5 agents × 10 seeds) are feasible on the Linux server, on its RTX 4090 when free and on CPU otherwise.
- **How we check it:** timed in M2 (block 007), on CPU if the GPU is still in use.

### A-008: Gaussian noise on each step stands in for motor variability
- **Status:** accepted
- **Assumption:** independent Gaussian noise on each step, the same in every direction and of a fixed size (0.05 against a full step of 0.25), is an adequate stand-in for a mouse's motor variability. A real animal's variability is neither independent from step to step nor the same in every direction. The noise size sets how strongly the left–right symmetry is broken at the choice point, so A-001 depends on it.
- **How we check it:** block 003 shows paths at a few noise sizes; M2 measures dithering at the chosen size.
- **In code:** `MazeConfig.noise_std` (block 001).

### A-009: The agent senses its position in the maze directly
- **Status:** accepted
- **Assumption:** the observation is the agent's position in maze coordinates (allocentric), not what it would sense from where it stands (egocentric). This makes the task easier than a mouse's, and makes position a memory of earlier choices (workplan risk 1).
- **How we check it:** the push probe (block 003, M2) tests whether position alone produces holding. An egocentric version is listed under Later in the roadmap, if needed.
- **In code:** `TMaze` observation (block 001).

### A-010: A one-width push is a small disturbance
- **Status:** proposed
- **Assumption:** a push of 1.0 (one corridor width, four full steps) over 2 steps moves the agent noticeably toward the other arm but leaves its goal clearly reachable, so holding is the right response.
- **How we check it:** block 003 shows the scripted "always hold" agent still reaching its goal after the probe push, in about 4–6 extra steps.
- **In code:** `DisturbanceConfig.push_size` (block 002).

### A-011: The training disturbance rates give enough experience
- **Status:** proposed
- **Assumption:** a barrier in 25% of training episodes (half lifting after 5–15 steps) and a push in 25%, with onsets in steps 10–60, are frequent enough that probe behaviour reflects learnt responses rather than novelty (refines A-005), and rare enough that agents still mainly learn to reach goals.
- **How we check it:** in M2, compare agent A on training-style disturbances with the probes; adjust the rates if agents rarely meet a barrier in the arm they chose.
- **In code:** `DisturbanceConfig` (block 002).
