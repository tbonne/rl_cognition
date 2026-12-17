# Decisions

Each entry has: date, decision, alternatives considered, reason, related milestone or block, and status. Entries are not edited after the fact. To change a decision, add a new entry that supersedes the old one, and mark the old one `superseded by D-xxx`.

Status values: `agreed` (settled with the lead) · `proposed` (suggested by Claude, awaiting the lead) · `superseded`

Entries D-001 to D-017 were first kept as a table in `docs/decisions.md` (D1–D17) and moved here on 2026-12-17 without changing their content. D-001 to D-015 come from work plan 1 (commit d96d271); D-016 and D-017 from block 000 (commit fd3c1f8).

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

### D-007: Write a small TD-MPC2 instead of forking the official code
- **Date:** 2026-12-17
- **Status:** agreed
- **Alternatives:** forking the official TD-MPC2 code.
- **Why:** the official code requires a GPU for training; a small version runs on the Mac and is easier to follow. Any code adapted from it keeps its MIT notice. We move to the GPU server when needed.
- **Block:** M2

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

### D-016: Device "auto" means CUDA, otherwise CPU; MPS only when asked for
- **Date:** 2026-12-17
- **Status:** agreed
- **Alternatives:** using MPS whenever torch reports it available.
- **Why:** torch 2.16 reports MPS as available on macOS 14.6, but its kernels fail on first use. Small networks gain little from MPS anyway.
- **Block:** 000

### D-017: One conda environment per project, with the package installed in editable mode
- **Date:** 2026-12-17
- **Status:** agreed
- **Decision:** Python 3.11, miniforge arm64.
- **Alternatives:** one shared environment for all projects.
- **Why:** keeps projects independent; the default `python3` here is an old x86 build.
- **Block:** 000
