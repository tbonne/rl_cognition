---
name: block-commit
description: Accept a built attractor_options block, commit it as one commit and push the milestone branch. Step 5 of the block loop in docs/dev/README.md.
disable-model-invocation: true
argument-hint: "<block number>"
---

The lead accepts block $ARGUMENTS. Typing this command is their go-ahead to commit and push it.

1. **Check the block is ready.** In `docs/dev/ROADMAP.md` its status must be `built`, and the **Walkthrough** in `docs/dev/blocks/$ARGUMENTS-*.md` must be filled in. Any open question in the walkthrough must be resolved, or the lead must have answered it in this conversation (record the answer in the block file). If not, stop and say what is missing.
2. **Gates.** If this is the last block of a **Gate** milestone, the lead's decision on each gate question must be in this conversation. Record it as a new `agreed` entry in `DECISIONS.md` and in the block file. If they haven't decided, stop and ask. Never decide a gate yourself.
3. **Check the branch.** Each milestone has its own branch, named `mN-short-name` (e.g. `m1-maze`). Find the block's milestone in ROADMAP.md. If the current branch isn't that milestone's branch, stop and ask: never commit to `main`. If the milestone has no branch yet, propose creating it from the previous milestone's branch (for M1, from `attractor-options`) and wait for the lead's yes.
4. **Run the checks** from `attractor_options/`: `conda run -n attractor-options pytest`, then `ruff check .` and `ruff format --check .` the same way. If anything fails, stop, show the failures and commit nothing.
5. **Set the status to `accepted`** (with today's date) in ROADMAP.md and in the block file's header.
6. **Show what will be committed.** List the block's files: its code, its tests, its block file, and any docs it changed (ROADMAP.md, ASSUMPTIONS.md, DECISIONS.md, the workplan, CLAUDE.md, READMEs, `pyproject.toml`, `environment.yml`). List separately anything else that is changed or untracked. Stage only the block's files, by name (never `git add -A` or `git add .`). Ask before adding anything from the second list. Never stage `manuscripts/`, `results/`, figures, installers or secrets.
7. **Commit once.** Message:
   - first line: `Block NNN: <short name> (docs/dev/blocks/NNN-name.md)`
   - body: a few lines on what the block adds and which assumptions or decisions it settles
   - the attribution lines from the system reminder, if there are any
8. **Push** the milestone branch to `origin` (`git push -u origin <branch>` the first time). Never force-push, and never push to `main`. If the push fails, report the error and stop; the commit stays local.
9. **End of milestone.** If every block of this milestone in ROADMAP.md is now `accepted`, open a pull request from the milestone branch into `main` with `gh pr create`, titled after the milestone, listing its blocks. Never merge it; the lead does. If `gh` isn't logged in, give the lead this link to open it themselves: `https://github.com/<owner>/<repo>/compare/main...<branch>` (owner and repo from `git remote get-url origin`).
10. **Reply** with the commit hash, the branch, and whether the push (and pull request) succeeded. Then suggest the next `todo` block in ROADMAP.md, as `/block-plan NNN`.
