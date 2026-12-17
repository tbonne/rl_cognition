# Roadmap: attractor_options

Status values: `todo` → `planned` (brief approved) → `built` (code + walkthrough done) → `accepted` (reviewed and committed).

The milestones are the build blocks of [work plan 1](../workplan.md): M1 is workplan Block 1, and so on. The workplan says *what* each milestone must show and why; this file breaks milestones into small blocks and tracks their status. It is the single source of project status.

Blocks under a milestone are **drafts** until planned: reorder, split, merge or delete them freely. Block numbers are kept when a block moves, so references stay valid. A milestone marked **Gate** ends with a decision by the lead on whether to continue.

## M0: Project setup

| # | Block | Status | Notes |
|---|---|---|---|
| 000 | Package, conda environment, device choice and seeding, tests and lint | accepted (2026-12-17) | Commit fd3c1f8, before the block process. Walkthrough written after the fact: `blocks/000-project-setup.md`. Updated 2026-12-17 for the move to the Linux server: MPS removed (D-018, D-019) |

## M1: Maze

Goal: a 2D maze (start stem, choice point, two arms with goals of equal value) where the probe measures rank three scripted agents correctly, before any learning is involved.

| # | Block (draft) | Status | Notes |
|---|---|---|---|
| 001 | Maze environment: continuous movement with noise, adjustable goal values, fixed-length episodes (D-012), and a trajectory plot | accepted (2026-12-17) | gymnasium interface. Low-dimensional observations. Brief and walkthrough: `blocks/001-maze.md` |
| 002 | Disturbances: pushes and barriers, at random times in training and at set times in probes | accepted (2026-12-17) | Barriers seen from anywhere (D-025); sight-limited barriers are a later block. Training and probe timings kept apart (A-005). Brief: `blocks/002-disturbances.md` |
| 003 | Scripted agents (always hold, always switch, ideal) and the probe tests and measures | todo | Free choice, push, block, brief block. Measures: switches after a push, steps to abandon a blocked goal. Done when the measures rank the scripted agents correctly. Also set the training onset range earlier (lead, at the 002 review: about steps 10–30, so disturbances land while a competent agent is still travelling) and the held-out probe onsets (A-011) |

## M2: Plain TD-MPC2 (agent A) — Gate

Goal: a small PyTorch TD-MPC2 (D-020) that solves a standard control task and the maze across 3 seeds, with a timed training run.

| # | Block (draft) | Status | Notes |
|---|---|---|---|
| 004 | World model: encoder, latent dynamics, reward head, Q ensemble, policy prior | todo | Follow the official code (D-020); keep its MIT notice on anything adapted |
| 005 | Planner: MPPI over the latent model, with the warm start from the previous plan switchable | todo | The warm-start switch is needed for risk 1 in the workplan |
| 006 | Training loop and replay buffer; check on a standard control task | todo | Pick the task in the brief (e.g. a gymnasium classic-control task). Exploration: a random policy never reaches a maze goal in 100 steps (block 001 review), so the brief must say how the agent first finds a reward (e.g. random starts in training, scripted episodes in the buffer) |
| 007 | Train on the maze: 3 seeds, timing, probe results for agent A | todo | **Gate:** maze solved? does agent A dither (A-001)? can ~50 runs be afforded (A-007)? The GPU is currently in use by another user, so timings start on CPU |

## M3: Attractor module on its own

Can be done before or after M2.

| # | Block (draft) | Status | Notes |
|---|---|---|---|
| 008 | Leaky Hopfield update `f` and a plot of its landscape (D-008) | todo | Done when, with two options, it matches theory: one stable state for β < 2, two for β > 2, and at β = 4 switching at an input bias of about ±1.07, depending on history |

## M4: Connect options to TD-MPC2 (agents B to E)

Coarse for now; broken into blocks once M2 and M3 are done.
- One shared option interface, so agents differ only in how `c` is updated (D-001, D-002, D-003).
- `c` stored in the replay buffer and carried forward inside the planner (D-009); `f` trained over short unrolls (D-010).
- Agents B (memoryless), C (fixed-k), D (GRU, D-006), E (attractor). 4 options, with 2 and 8 as checks (D-011).
- Done when all five train on the maze, and with the option input zeroed each reproduces agent A.

## M5: Make the options meaningful — Gate

Coarse for now.
- DADS-style reward for options (D-004), for agents B to E; β increased gradually during training.
- Forced-option test: forcing different options sends the agent to different goals (A-003).
- **Gate:** if options collapse or the planner ignores them, fix that before the experiment.

## M6: Run the experiment

Coarse for now.
- Freeze the predictions, measures and settings in a commit first.
- 5 agents × 10 seeds, then the probes. Each seed is one individual (A-006).
- One script regenerates every figure from saved results.

## M7: Interpret and write up

- Compare results with the predictions, the manuscripts and the animal literature (D-014). Choose the next project.

## Later

From workplan section 7 and the secondary probe version:
- **Sight-limited barriers** (lead, 2026-12-17, at the block 002 brief): a barrier is seen only within a distance and with a clear line of sight, so the agent must also remember it. Becomes a numbered block after M1. Note from the 002 discussion: in a T-maze the whole cross-bar has a clear line of sight, so only a short sight distance changes anything; the flag then means "not seen" as well as "open", and when the agent learns of a block depends on where it is (Ott et al.).
- Egocentric observations (what the agent would sense from where it stands) instead of its position in the maze (A-009).
- `c` as an explicit goal the agent works towards (perceptual control).
- A reflective tier that deepens or flattens basins according to confidence.
- Image observations, evolving `f`, multiple agents.
