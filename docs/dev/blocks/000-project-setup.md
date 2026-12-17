# Block 000: Project setup

**Status:** accepted (2026-12-17; commit fd3c1f8, before the block process; brief and walkthrough written after the fact)
**Files:** `attractor_options/{pyproject.toml, environment.yml, README.md}`, `attractor_options/src/attractor_options/{__init__.py, utils.py}`, `attractor_options/tests/test_setup.py`, `attractor_options/configs/.gitkeep`, `attractor_options/results/.gitignore`, `CLAUDE.md`
**Decisions:** D-013, D-018, D-019 · **Assumptions:** A-006

**Update (2026-12-17):** the project moved to the Linux GPU server. Mac-only device support (MPS) was removed from `utils.py` and its test; this file describes the code as it is now.

---

## Brief

**Goal.** Create the `attractor_options/` project folder, so that one command installs it and one runs the tests (workplan Block 0, *Done when*).

**Why.** Every later block needs a place for code, a reproducible environment, a way to choose the device, and seeding that makes each run repeatable. Seeding matters for the science, not just for debugging: each seed is one individual in the experiment (A-006).

**Inputs → outputs.**
- `get_device(prefer="auto") -> torch.device`: `"auto"` gives CUDA if available, otherwise CPU. `"cuda"` and `"cpu"` force a device; CUDA raises a clear `RuntimeError` if it can't be used, and any other name raises `ValueError`.
- `set_seed(seed: int) -> np.random.Generator`: seeds Python, NumPy and PyTorch, and returns a NumPy generator to draw randomness from.

**Design choices.**
- **One conda environment per project, package installed in editable mode** (D-019). Rejected: a shared environment, which would tie projects' dependencies together.
- **"auto" falls back to CPU** (D-018), so the same code runs whether or not the shared GPU is free. Rejected: failing when CUDA is missing.
- **Randomness from a returned generator**, not global NumPy state, so a function's randomness is visible in its arguments.
- **Own top-level folder** (D-013), so a second project can sit beside it.

**Assumptions.** A-006 (each seed is one individual).

**Out of scope.** Any environment, agent or training code; configs (the folder is a placeholder until M2).

**Test plan** (`tests/test_setup.py`):

| Test | Behaviour it shows |
|---|---|
| `test_package_imports` | The package is installed and has a version |
| `test_device_auto_returns_usable_device` | "auto" gives CUDA or CPU, and a tensor can be made and summed there |
| `test_device_cpu_always_available` | CPU can always be forced |
| `test_unknown_device_is_rejected` | A device name other than auto, cpu or cuda gives a clear error, not a crash later |
| `test_seeding_is_reproducible` | The same seed gives the same NumPy and torch numbers |

---

## Walkthrough

**Reading order.**
1. **`environment.yml`, then `pyproject.toml`.** The environment is just Python 3.11 and pip; pip installs the package itself with its `dev` extras (`-e .[dev]`), so dependencies are listed once, in `pyproject.toml`: numpy, torch, gymnasium, matplotlib, plus pytest and ruff.
2. **`utils.py`, `get_device`.** Chooses the device, falling back to CPU when the GPU can't be used.
3. **`utils.py`, `set_seed`.** Seeds all three random sources and returns the generator code should use.
4. **`tests/test_setup.py`.** The five checks above.

**Key lines.**
- `return torch.device("cuda" if torch.cuda.is_available() else "cpu")`: the whole "auto" rule.
- `return np.random.default_rng(seed)`: new code should take this generator as an argument rather than call `np.random.*`.

**See it run.**
```bash
cd attractor_options
conda run -n attractor-options pytest -q
# 5 passed
```
While another user's CUDA MPS daemon holds the GPU, CUDA initialisation prints a warning and `get_device()` falls back to CPU, as intended.

**How the tests show it works.** See the test plan; all five pass. The workplan's *Done when* is met: `conda env create -f attractor_options/environment.yml` installs, `pytest` tests.

**Differences from the brief.** None (written after the fact).

**Open questions.** None.
