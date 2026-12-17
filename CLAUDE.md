# CLAUDE.md

## Project

Code to run animal cognitive tests on reinforcement learning (RL) agents. Licensed under AGPL-3.0.

## Planning and implementing

I would like to follow a workflow that makes it clear what is being coded and how the final program works. I'd like to plan, build, review, and commit blocks of changes. I would also like to keep a list of assumptions and main decisions we make along the way.

## Design goals

This project will hold folders with different projects in each folder. Each project will be a different cognitive experiments with RL algorithms and environments. I would like to test and refine RL algorithms based on the theories and empirical results from animal behaviour and animal cognition trials.

## Background and theory

I've placed two manuscripts that can be used for general knowledge about the types of questions and theories that i'm particularly interested in. Please use these and point out where parts of the project meet some of the ideas in these manuscripts: /manuscripts/RL_eco_evo_devo_Nov20_2026.docx and The_animal_in_AI_Nov11_2026.docx.

## Repository layout

- `docs/workplan.md`: current work plan, split into build blocks. Mark a block's status when it is built and committed.
- `docs/decisions.md`: decision (D) and assumption (A) log. Add an entry for every design choice made while building; mark replaced entries instead of deleting them.
- `attractor_options/`: project 1, attractor-based options in TD-MPC2. Each project is a self-contained folder with its own `pyproject.toml`, conda environment and tests.
- `manuscripts/`: unpublished drafts, git-ignored. Never commit them.

## Commands (attractor_options)

The default `python3` on this machine is an old x86 Anaconda build. Always use the project's conda environment (miniforge, arm64).

```bash
conda env create -f attractor_options/environment.yml   # first time
conda env update -f attractor_options/environment.yml --prune   # after dependency changes
conda activate attractor-options

cd attractor_options
pytest                                                   # all tests
pytest tests/test_setup.py::test_seeding_is_reproducible  # one test
ruff check . && ruff format --check .                    # lint
```

From a non-interactive shell, prefix commands with `conda run -n attractor-options`.

## Conventions

- Get devices from `attractor_options.utils.get_device`: "auto" picks CUDA, otherwise CPU. MPS fails on this Mac (torch 2.16 on macOS 14), so it is used only when asked for (D16).
- Seed through `set_seed` and draw randomness from the returned generator. Each seed is one individual in the experiment.
- Training outputs go in `attractor_options/results/`, which is git-ignored.
