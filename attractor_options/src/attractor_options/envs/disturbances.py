"""Pushes and barriers for the T-maze (block 002, docs/dev/blocks/002-disturbances.md).

Every disturbance's timing is fixed by a probe schedule or drawn from a random
generator at reset, never triggered by what the agent does (D-026, Ott et al.
2022). Training onsets skip the steps the probes use (A-005).

Steps are counted from 0: an event at step t acts during the t-th call to
``step`` after ``reset``.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Push:
    """Extra movement of ``vector`` spread over ``duration`` steps from ``step`` (D-027)."""

    step: int
    vector: tuple[float, float]
    duration: int = 2

    def displacement(self, t: int) -> np.ndarray | None:
        if self.step <= t < self.step + self.duration:
            return np.asarray(self.vector, dtype=float) / self.duration
        return None


@dataclass(frozen=True)
class Barrier:
    """Closes the arm on ``side`` (0 = left, 1 = right) for start <= t < end (None: no end)."""

    side: int
    start: int
    end: int | None = None

    def active(self, t: int) -> bool:
        return self.start <= t and (self.end is None or t < self.end)


@dataclass(frozen=True)
class DisturbanceConfig:
    """How often, when and how strongly disturbances happen in training episodes (A-011)."""

    p_barrier: float = 0.25
    p_brief: float = 0.5  # share of barriers that lift again
    brief_steps: tuple[int, int] = (5, 15)  # how long a brief barrier lasts, inclusive
    p_push: float = 0.25
    push_size: float = 1.0  # one corridor width (A-010)
    push_duration: int = 2
    onset_steps: tuple[int, int] = (10, 60)  # inclusive
    held_out_onsets: tuple[int, ...] = ()  # reserved for the probes (block 003)


def _onset(rng: np.random.Generator, config: DisturbanceConfig) -> int:
    first, last = config.onset_steps
    allowed = [s for s in range(first, last + 1) if s not in config.held_out_onsets]
    return int(rng.choice(allowed))


def sample_events(rng: np.random.Generator, config: DisturbanceConfig) -> list[Push | Barrier]:
    """One training episode's events: at most one barrier and one push, from ``rng`` only."""
    events: list[Push | Barrier] = []
    if rng.random() < config.p_barrier:
        start = _onset(rng, config)
        end = None
        if rng.random() < config.p_brief:
            end = start + int(rng.integers(config.brief_steps[0], config.brief_steps[1] + 1))
        events.append(Barrier(side=int(rng.integers(2)), start=start, end=end))
    if rng.random() < config.p_push:
        direction = rng.choice([-1.0, 1.0])  # horizontal, toward either arm
        vector = (float(direction * config.push_size), 0.0)
        events.append(Push(_onset(rng, config), vector, config.push_duration))
    return events
