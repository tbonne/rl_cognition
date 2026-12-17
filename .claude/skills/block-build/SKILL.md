---
name: block-build
description: Implement an approved attractor_options block brief, with tests. Step 3 of the block loop in docs/dev/README.md.
disable-model-invocation: true
argument-hint: "<block number>"
---

Build block $ARGUMENTS.

1. Open `docs/dev/blocks/$ARGUMENTS-*.md`. Its status must be `planned` in `docs/dev/ROADMAP.md`, or the lead must have approved the brief in this conversation. If neither is true, stop and say so. If approved here, set the status to `planned` (with today's date) in ROADMAP.md and in the block file's header, and record the lead's answers to the brief's questions in the block file.
2. Implement **only** what the brief describes:
   - Keep it to about 150 lines of code (tests don't count). If it is going to be bigger, stop and propose a split.
   - Follow the brief's signatures and design choices. If one turns out to be wrong or impossible, stop and explain before changing course.
   - Don't add work the brief doesn't ask for. Note extra ideas as new `todo` blocks in ROADMAP.md.
   - Follow CLAUDE.md: readable code, comments that explain *why*, devices from `get_device`, randomness from the generator `set_seed` returns, run outputs under `attractor_options/results/`.
   - Code adapted from the official TD-MPC2 repository keeps its MIT notice (D-020).
   - Never put in an assumption that isn't in ASSUMPTIONS.md. If a new one comes up, add it as `proposed` and flag it.
3. Write the tests from the brief's test plan in `attractor_options/tests/`. From `attractor_options/`, run `conda run -n attractor-options pytest`, then `ruff check .` and `ruff format --check .` the same way. All tests must pass, old ones included. A test over 10 s gets `@pytest.mark.slow`.
4. Don't commit. Don't write the walkthrough yet.
5. Reply with the files changed, the line counts, the test and lint results, and anything that differed from the brief. Suggest `/block-review $ARGUMENTS` as the next step.
