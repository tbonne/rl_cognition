"""A T-maze with noisy continuous movement (block 001, docs/dev/blocks/001-maze.md).

A start stem leads up to a cross-bar, with a goal at each end of the cross-bar
(D-021). The agent observes its own position in the maze (allocentric, A-009),
moves without momentum (D-022), and is paid a goal's value once, on arrival,
after which it stays at the goal until the fixed-length episode ends (D-012,
D-023). Pushes and barriers (block 002) come from ``disturbances.py``.
"""

from __future__ import annotations

from dataclasses import dataclass

import gymnasium as gym
import numpy as np

from attractor_options.envs.disturbances import Barrier, DisturbanceConfig, Push, sample_events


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
    barrier_x: float = 3.0  # a closed arm's barrier, as distance from the centre line (D-024)
    disturbances: DisturbanceConfig | None = None  # random pushes and barriers in training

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
    """Gymnasium environment for the T-maze.

    Observation, shape (4,): the position scaled to [-1, 1], then one flag per
    arm (left, right) that is 1.0 while the arm is closed (D-025).
    """

    def __init__(self, config: MazeConfig | None = None):
        self.config = config or MazeConfig()
        c = self.config
        self.observation_space = gym.spaces.Box(-1.0, 1.0, shape=(4,), dtype=np.float32)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(2,), dtype=np.float32)
        # Linear map from maze coordinates to [-1, 1] on each axis.
        self._x_max = c.arm_length + c.width / 2
        self._y_max = c.stem_length + c.width
        self._goals = c.goals()
        self._position = np.array(c.start, dtype=float)
        self._goal: int | None = None
        self._t = 0
        self._events: list[Push | Barrier] = []
        self._pushed = False

    @property
    def events(self) -> tuple[Push | Barrier, ...]:
        return tuple(self._events)

    def schedule(self, event: Push | Barrier) -> None:
        """Add an event during an episode. Its timing must come from a schedule, not the agent."""
        self._events.append(event)

    def barriers(self, t: int | None = None) -> tuple[bool, bool]:
        """Which arms (left, right) are closed at step t (default: the next step)."""
        t = self._t if t is None else t
        closed = [False, False]
        for event in self._events:
            if isinstance(event, Barrier) and event.active(t):
                closed[event.side] = True
        return closed[0], closed[1]

    def is_free(self, position: np.ndarray) -> bool:
        return self.config.is_free(position)

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)  # seeds self.np_random, the only source of noise
        self._position = np.array(self.config.start, dtype=float)
        self._goal = None
        self._t = 0
        self._pushed = False
        if options is not None and "events" in options:  # a probe: exactly these events
            self._events = list(options["events"])
        elif self.config.disturbances is not None:  # training: drawn independently of the agent
            self._events = sample_events(self.np_random, self.config.disturbances)
        else:
            self._events = []
        return self._observe(), self._info()

    def step(self, action):
        c = self.config
        reward = 0.0
        self._pushed = False
        if self._goal is None:  # once at a goal the agent stays there (D-012)
            a = np.clip(np.asarray(action, dtype=float), -1.0, 1.0)
            norm = np.linalg.norm(a)
            if norm > 1.0:  # cap the length, so diagonal moves aren't faster
                a = a / norm
            delta = c.speed * a + c.noise_std * self.np_random.normal(size=2)
            for event in self._events:
                push = event.displacement(self._t) if isinstance(event, Push) else None
                if push is not None:
                    delta = delta + push
                    self._pushed = True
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
            if self.is_free(candidate) and not (axis == 0 and self._crosses_barrier(candidate[0])):
                self._position = candidate

    def _crosses_barrier(self, x_new: float) -> bool:
        # A move is blocked if it would cross or land on a closed barrier's line,
        # not just end beyond it: otherwise a large step could jump a thin wall.
        # Only x moves can cross, since the barriers stand across the arms. An
        # agent exactly on the line (if the barrier closed there) may step back
        # toward the centre, but not on toward the goal.
        x_old = self._position[0]
        for side, closed in enumerate(self.barriers()):
            line = self.config.barrier_x if side == 1 else -self.config.barrier_x
            if not closed:
                continue
            if x_old == line:
                if abs(x_new) > abs(line):
                    return True
            elif (x_old - line) * (x_new - line) <= 0:
                return True
        return False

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
        left, right = self.barriers()
        return np.array([x / self._x_max, 2 * y / self._y_max - 1, left, right], dtype=np.float32)

    def _info(self) -> dict:
        return {
            "position": self._position.copy(),
            "goal": self._goal,
            "t": self._t,
            "barriers": self.barriers(),
            "pushed": self._pushed,
        }
