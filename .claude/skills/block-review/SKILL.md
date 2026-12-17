---
name: block-review
description: Check a built attractor_options block and write its walkthrough so the lead can review it. Step 4 of the block loop in docs/dev/README.md.
disable-model-invocation: true
argument-hint: "<block number>"
---

Write the walkthrough for block $ARGUMENTS. Use the walkthrough in `docs/dev/blocks/000-project-setup.md` as the format example.

1. Read the block's brief and the code and tests it produced (`git diff` and new files).
2. Check the code as a reviewer would before writing anything: shape and broadcasting mistakes, gradients flowing where they shouldn't (or not where they should), `detach` and `no_grad` in the right places, seeding that isn't reproducible, results that depend on the device, tests that pass for the wrong reason. Fix real bugs, rerun the tests, and list each fix in the walkthrough.
3. Fill in the **Walkthrough** section of `docs/dev/blocks/$ARGUMENTS-*.md`:
   - **Reading order:** the files and functions in the order the lead should read them, with one to three sentences on what each does.
   - **Key lines:** the few lines that carry the main idea, or that are easy to get wrong.
   - **See it run:** a small runnable snippet (`conda run -n attractor-options python ...`) or the relevant test output, so the lead can poke at it.
   - **Figure:** if the block produces behaviour (maze trajectories, an attractor landscape, learning curves, probe results), save a figure in `attractor_options/results/block-NNN/` (ignored by git), give its full path, and say what the lead should look for in it.
   - **How the tests show it works:** a table of test → behaviour checked, and whether the milestone's *Done when* in the workplan is now met.
   - **Links to the manuscripts and predictions:** where the block's results bear on a workplan prediction or a manuscript idea, say so briefly. Skip it otherwise.
   - **Fixes made during review**, if any.
   - **Differences from the brief:** anything that changed, and why.
   - **Gate evidence:** if this is the last block of a **Gate** milestone, set out the evidence for each gate question. Don't answer the gate.
   - **Open questions:** for the lead.
4. Set the block's status to `built` in `docs/dev/ROADMAP.md` and the block file's header.
5. Reply with a short summary, the figure path, and the open questions. Don't commit. The lead accepts the block by typing `/block-commit NNN`, which commits and pushes it; suggest that as the next step.
