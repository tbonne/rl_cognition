# Assumptions

Every assumption the experiment rests on is listed here: about the task, the agents, what the measures mean, the comparison with the mouse, and whether the work is feasible. Claude may **propose** entries. Only the project lead can mark one `approved` or `rejected`, and only by saying so explicitly.

Status values: `proposed` · `approved` · `rejected` · `superseded`

Entries A-001 to A-006 come from work plan 1 (commit d96d271). They were first kept as a table in `docs/decisions.md` (A1–A6) and moved here on 2026-12-17 without changing their content.

---

### A-001: Plain TD-MPC2 dithers near the choice point
- **Status:** proposed
- **Assumption:** plain TD-MPC2 dithers enough near the choice point to leave room for improvement.
- **How we check it:** the M2 gate.

### A-002: About 50 training runs are feasible
- **Status:** superseded by A-007 (lead, 2026-12-17: work has moved to the server)
- **Assumption:** about 50 training runs are feasible on an M1 Pro with 32 GB.
- **How we check it:** timed in M2; the GPU server is the fallback.

### A-003: The planner's choices will be influenced by `c`
- **Status:** proposed
- **How we check it:** the forced-option test in M5.

### A-004: An option's outcome is the agent's later position
- **Status:** proposed
- **Assumption:** an option's "outcome" can be measured as the agent's later position. This is simple to interpret, but it tells the agent that place matters.
- **How we check it:** try the latent state instead once the position version works.

### A-005: Barriers must be experienced in training
- **Status:** proposed
- **Assumption:** barriers must be experienced in training, or the probes only test reactions to novelty.
- **How we check it:** probe timings are held out from training.

### A-006: Each training seed is one individual
- **Status:** proposed
- **Assumption:** each training seed can be treated as one individual, as in an animal study.
- **How we check it:** fixed by the design; all statistics are computed across seeds.
- **In code:** `set_seed` in `attractor_options/src/attractor_options/utils.py`.

### A-007: About 50 training runs are feasible on the server
- **Status:** proposed
- **Assumption:** about 50 training runs (5 agents × 10 seeds) are feasible on the Linux server, on its RTX 4090 when free and on CPU otherwise.
- **How we check it:** timed in M2 (block 007), on CPU if the GPU is still in use.
- **Supersedes:** A-002.
