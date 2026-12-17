# CLAUDE.md

## Project

Code to run animal cognitive tests on reinforcement learning (RL) agents. Licensed under AGPL-3.0.

## Planning and implementing

I would like to follow a workflow that makes it clear what is being coded and how the final program works. I'd like to plan, build, review, and commit blocks of changes. I would also like to keep a list of assumptions and main decisions we make along the way.

### How we work: small blocks

Code is built in blocks of one concept each (about 50–150 lines plus tests), following the loop in `docs/dev/README.md`: brief → my approval → build → walkthrough → my acceptance → one commit. The slash commands `/block-plan`, `/block-build`, `/block-review`, `/block-commit` and `/decision` carry out the steps. Do not write code for a block whose brief I haven't approved. Do not grow a block beyond its brief; add extra work to `docs/dev/ROADMAP.md` instead. Do not commit until I accept. Never decide a gate for me. Design decisions go in `docs/dev/DECISIONS.md`; assumptions go in `docs/dev/ASSUMPTIONS.md` as `proposed`, and only I mark them approved.

Project status and the next blocks live in `docs/dev/ROADMAP.md`; keep that file, not this one or the workplan, up to date.

## Design goals

This project will hold folders with different projects in each folder. Each project will be a different cognitive experiments with RL algorithms and environments. I would like to test and refine RL algorithms based on the theories and empirical results from animal behaviour and animal cognition trials.

## Background and theory

I've placed two manuscripts that can be used for general knowledge about the types of questions and theories that i'm particularly interested in. Please use these and point out where parts of the project meet some of the ideas in these manuscripts: /manuscripts/RL_eco_evo_devo_Nov20_2026.docx and The_animal_in_AI_Nov11_2026.docx.

## Repository layout

- `docs/workplan.md`: the research plan for project 1: question, experiment, predictions, and the milestones (its "build blocks").
- `docs/dev/`: how the code is built. `README.md` (the block loop), `ROADMAP.md` (milestones, blocks, status), `DECISIONS.md` (D-numbers), `ASSUMPTIONS.md` (A-numbers), `blocks/` (one brief + walkthrough per block). Entries are never deleted; replaced ones are marked `superseded`.
- `attractor_options/`: project 1, attractor-based options in TD-MPC2. Each project is a self-contained folder with its own `pyproject.toml`, conda environment and tests.
- `manuscripts/`: unpublished drafts, git-ignored. Never commit them.

## Commands (attractor_options)

Work happens on the Linux GPU server (RTX 4090). Always use the project's conda environment, from miniforge installed at `/data/tyler/miniforge3`. Keep environments, caches and run outputs on `/data`: the root disk (which holds `/home`) is small and shared.

```bash
conda env create -f attractor_options/environment.yml   # first time
conda env update -f attractor_options/environment.yml --prune   # after dependency changes
conda activate attractor-options

cd attractor_options
pytest                                                   # all tests
pytest tests/test_setup.py::test_seeding_is_reproducible  # one test
ruff check . && ruff format --check .                    # lint
```

From a non-interactive shell, prefix commands with `conda run -n attractor-options`. If `conda` isn't on the PATH, use `/data/tyler/miniforge3/bin/conda`.

## Conventions

- Get devices from `attractor_options.utils.get_device`: "auto" picks CUDA, otherwise CPU (D-018). The GPU is shared with other users; when it is busy, run on CPU rather than working around another user's setup.
- Seed through `set_seed` and draw randomness from the returned generator. Each seed is one individual in the experiment.
- Training outputs go in `attractor_options/results/`, which is git-ignored.
