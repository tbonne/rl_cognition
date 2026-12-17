# How the code is built

The code is built in small **blocks**. A block is one concept, about 50–150 lines plus tests. Each block goes through a fixed loop, so every piece of code has a written reason for being there, a human who reviewed it, and a walkthrough explaining it.

## The block loop

| Step | Who | Command | Result |
|---|---|---|---|
| 1. Plan | Claude | `/block-plan <number or name>` | `blocks/NNN-name.md` with a brief and **no code**. New decisions go in `DECISIONS.md` and new assumptions in `ASSUMPTIONS.md`, both as `proposed`. |
| 2. Approve the brief | You | (edit the file or reply) | Status in `ROADMAP.md` becomes `planned` |
| 3. Build | Claude | `/block-build NNN` | Code and tests for what the brief describes, and nothing more. Tests and lint pass. |
| 4. Walk through | Claude | `/block-review NNN` | Claude checks the code, then fills in the walkthrough, with a figure when the block produces behaviour (trajectories, landscapes, learning curves). At the end of a **Gate** milestone, it sets out the evidence for each gate question. Status becomes `built`. |
| 5. Accept | You, then Claude | `/block-commit NNN` | Typing the command is your acceptance. Tests are run again, the status becomes `accepted`, the block goes in as one commit, and the milestone branch is pushed to GitHub. When a milestone's last block is accepted, a pull request into `main` is opened (you merge it). |

At any point: `/decision <what was decided>` records a decision in `DECISIONS.md`, or your ruling on an assumption in `ASSUMPTIONS.md`.

## The files

- `../workplan.md`: the research plan. The question, the experiment, the predictions, and what each milestone must show.
- `ROADMAP.md`: what comes next. Milestones, ordered blocks, and their status. The single source of project status.
- `blocks/`: one file per block. Brief first, walkthrough after. `000-project-setup.md` is the worked example.
- `DECISIONS.md`: technical and design decisions, with alternatives and reasons.
- `ASSUMPTIONS.md`: assumptions the experiment rests on (about the task, agents, measures, the mouse comparison and feasibility). Only the project lead can mark them `approved`.

## Rules

- No code is written for a block until its brief is approved.
- A block never grows beyond its brief. Extra work found along the way goes into `ROADMAP.md` as a new block.
- Nothing is committed without the project lead's say-so, given by typing `/block-commit`. Each milestone gets its own branch (`m1-maze`, `m2-tdmpc2`, ...), each block gets one commit, and nothing is committed straight to `main`. M0 and this process were set up on the `attractor-options` branch.
- Claude never decides a gate. The lead's decision is recorded in `DECISIONS.md`.
- A test that takes more than 10 s gets `@pytest.mark.slow`, so `pytest -m "not slow"` stays a quick check. `/block-build` and `/block-commit` always run the full suite.
- Run outputs and figures go in `attractor_options/results/` (not committed). Manuscripts are never committed (D-015).
