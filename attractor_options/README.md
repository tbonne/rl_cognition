# attractor_options

Does a persistent, attractor-based option state help a planning agent (TD-MPC2) hold a goal through small disturbances and let go when the goal is blocked?

- Design, experiment and build blocks: [../docs/workplan.md](../docs/workplan.md)
- How the code is built, roadmap, decisions and assumptions: [../docs/dev/](../docs/dev/)

## Setup

Run from the repository root:

```bash
conda env create -f attractor_options/environment.yml
conda activate attractor-options
```

## Tests and lint

```bash
cd attractor_options
pytest                                   # all tests
pytest tests/test_setup.py::test_seeding_is_reproducible   # one test
ruff check . && ruff format --check .
```

## Layout

| Folder | Contents |
|---|---|
| `src/attractor_options/` | The package |
| `tests/` | pytest tests |
| `configs/` | Experiment settings (from Block 2) |
| `results/` | Run outputs, not committed |
