"""A T-maze with noisy continuous movement (block 001, docs/dev/blocks/001-maze.md).

A start stem leads up to a cross-bar, with a goal at each end of the cross-bar
(D-021). The agent observes its own position in the maze (allocentric, A-009),
moves without momentum (D-022), and is paid a goal's value once, on arrival,
after which it stays at the goal until the fixed-length episode ends (D-012,
D-023).
"""

from __future__ import annotations

from dataclasses import dataclass

import gymnasium as gym
import numpy as np


@dataclass(frozen=True)
class MazeConfig:
    """Maze geometry and movement. Lengths are in corridor widths."""

    stem_length: float = 4.0
    arm_length: float = 4.0  # from the centre line to each goal
    width: float = 1.0
    goal_radius: float = 0.5
    goal_values: tuple[float, float] = (1.0, 1.0)  # (left, right)
    speed: float = 0.25  # largest step per time step
    noise_std: float = 0.05  # per axis, per step (A-008)
    episode_steps: int = 100
    start: tuple[float, float] = (0.0, 0.5)

    def rectangles(self) -> list[tuple[float, float, float, float]]:
        """Free space as (x_min, x_max, y_min, y_max) rectangles: stem, then cross-bar."""
        half, top = self.width / 2, self.stem_length + self.width
        return [
            (-half, half, 0.0, self.stem_length),
            (-self.arm_length - half, self.arm_length + half, self.stem_length, top),
        ]

    def goals(self) -> np.ndarray:
        """Goal centres, shape (2, 2): row 0 is the left goal, row 1 the right."""
        y = self.stem_length + self.width / 2
        return np.array([[-self.arm_length, y], [self.arm_length, y]])

    def is_free(self, position: np.ndarray) -> bool:
        x, y = position
        return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in self.rectangles())


class TMaze(gym.Env):
    """Gymnasium environment for the T-maze. Observation: scaled position in [-1, 1]^2."""

    def __init__(self, config: MazeConfig | None = None):
        self.config = config or MazeConfig()
        c = self.config
        self.observation_space = gym.spaces.Box(-1.0, 1.0, shape=(2,), dtype=np.float32)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(2,), dtype=np.float32)
        # Linear map from maze coordinates to [-1, 1] on each axis.
        self._x_max = c.arm_length + c.width / 2
        self._y_max = c.stem_length + c.width
        self._goals = c.goals()
        self._position = np.array(c.start, dtype=float)
        self._goal: int | None = None
        self._t = 0

    def is_free(self, position: np.ndarray) -> bool:
        return self.config.is_free(position)

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)  # seeds self.np_random, the only source of noise
        self._position = np.array(self.config.start, dtype=float)
        self._goal = None
        self._t = 0
        return self._observe(), self._info()

    def step(self, action):
        c = self.config
        reward = 0.0
        if self._goal is None:  # once at a goal the agent stays there (D-012)
            a = np.clip(np.asarray(action, dtype=float), -1.0, 1.0)
            norm = np.linalg.norm(a)
            if norm > 1.0:  # cap the length, so diagonal moves aren't faster
                a = a / norm
            delta = c.speed * a + c.noise_std * self.np_random.normal(size=2)
            self._move(delta)
            reward = self._check_arrival()
        self._t += 1
        truncated = self._t >= c.episode_steps
        return self._observe(), reward, False, truncated, self._info()

    def _move(self, delta: np.ndarray) -> None:
        # One axis at a time: a move that would leave the maze is dropped for
        # that axis only, so the agent slides along walls instead of sticking
        # at corners (including the corners of the choice point).
        for axis in (0, 1):
            candidate = self._position.copy()
            candidate[axis] += delta[axis]
            if self.is_free(candidate):
                self._position = candidate

    def _check_arrival(self) -> float:
        # Checked at the end of each step only: a step (0.25 plus small noise)
        # is shorter than the goal's diameter, so a goal can't be jumped over.
        distances = np.linalg.norm(self._goals - self._position, axis=1)
        for i, d in enumerate(distances):
            if d <= self.config.goal_radius:
                self._goal = i
                return float(self.config.goal_values[i])  # paid once (D-023)
        return 0.0

    def _observe(self) -> np.ndarray:
        x, y = self._position
        return np.array([x / self._x_max, 2 * y / self._y_max - 1], dtype=np.float32)

    def _info(self) -> dict:
        return {"position": self._position.copy(), "goal": self._goal, "t": self._t}
