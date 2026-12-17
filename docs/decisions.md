# Decisions and assumptions

Add new entries at the bottom of each table. If one changes, mark it as replaced rather than deleting it.

Status: **agreed** = settled in discussion; **proposed** = suggested in work plan 1, awaiting review.

## Decisions

| # | Decision | Why | Status |
|---|---|---|---|
| D1 | The option state has its own memory, `c[t+1] = f(c[t], z[t])` | If `c` depended only on `z` it would add no information and couldn't represent commitment | agreed |
| D2 | Condition `π` and `Q` on `c` instead of adding `c` to `z` | Adding could push the latent somewhere `Q` is unreliable, and breaks TD-MPC2's normalised latent | agreed |
| D3 | The dynamics model doesn't see `c` | An intention shouldn't change the physics | agreed |
| D4 | Reward options for being predictable within and diverse between, not just low entropy | Low entropy alone favours a single dull option | agreed |
| D5 | First test is a symmetric two-goal maze, with the chosen goal sometimes blocked | Tests both holding and letting go | agreed |
| D6 | Add a GRU agent | Separates attractor dynamics from memory in general | proposed |
| D7 | Write a small TD-MPC2 instead of forking the official code | The official code requires a GPU for training; a small version runs on the Mac and is easier to follow. Any code adapted from it keeps its MIT notice. We move to the GPU server when needed | agreed |
| D8 | Start with a Hopfield-style attractor | Differentiable, discrete at high β, and has known thresholds to test against | proposed |
| D9 | The planner carries the current `c` forward and doesn't pick a new one each step | Choosing afresh at every step would bypass the persistence we want to test | proposed |
| D10 | Train `f` through the policy objective over short unrolls, starting from the stored `c` | Long unrolls give vanishing or exploding gradients near basin boundaries | proposed |
| D11 | Use 4 options, with 2 and 8 as checks | Using 2 would build the answer into the agent | proposed |
| D12 | Episodes have a fixed length and the agent stays at the goal once it arrives | Avoids having to predict episode endings | proposed |
| D13 | Each experiment gets its own top-level folder, starting with `attractor_options/` | Follows `CLAUDE.md`; shared code is split out only when a second project needs it | proposed |
| D14 | The mouse is the reference animal (likely; can be revisited) | Tyler's choice. Mouse studies exist on both commitment and routes around barriers | agreed |
| D15 | Manuscripts stay out of git | Unpublished drafts; the folder is in `.gitignore` | agreed |
| D16 | Device "auto" means CUDA, otherwise CPU; MPS only when asked for | torch 2.16 reports MPS as available on macOS 14.6, but its kernels fail on first use. Small networks gain little from MPS anyway | agreed |
| D17 | One conda environment per project (Python 3.11, miniforge arm64), with the package installed in editable mode | Keeps projects independent; the default `python3` here is an old x86 build | agreed |

## Assumptions

| # | Assumption | How we check it |
|---|---|---|
| A1 | Plain TD-MPC2 dithers enough near the choice point to leave room for improvement | Block 2 gate |
| A2 | About 50 training runs are feasible on an M1 Pro with 32 GB | Timed in Block 2; the GPU server is the fallback |
| A3 | The planner's choices will be influenced by `c` | Forced-option test in Block 5 |
| A4 | An option's "outcome" can be measured as the agent's later position. This is simple to interpret, but it tells the agent that place matters | Try the latent state instead once the position version works |
| A5 | Barriers must be experienced in training, or the probes only test reactions to novelty | Probe timings are held out from training |
| A6 | Each training seed can be treated as one individual | Fixed by the design; all statistics are computed across seeds |
