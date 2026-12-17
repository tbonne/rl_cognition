"""Draw the T-maze and agent paths (block 001)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle

from attractor_options.envs.maze import MazeConfig


def plot_maze(config: MazeConfig, ax=None, barriers=(False, False)):
    """Draw free space in white on grey, the goals shaded by value, and closed arms' barriers."""
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 4))
    ax.set_facecolor("0.6")
    for x0, x1, y0, y1 in config.rectangles():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color="white", zorder=0))
    top = max(config.goal_values) or 1.0
    for (gx, gy), value in zip(config.goals(), config.goal_values, strict=True):
        shade = plt.cm.Greens(0.3 + 0.6 * value / top)
        ax.add_patch(Circle((gx, gy), config.goal_radius, color=shade, alpha=0.6, zorder=1))
        ax.text(gx, gy, f"{value:g}", ha="center", va="center", fontsize=8, zorder=3)
    x0, x1, y0, y1 = config.rectangles()[1]
    for side, closed in enumerate(barriers):
        if closed:
            x = config.barrier_x if side == 1 else -config.barrier_x
            ax.plot([x, x], [y0, y1], color="tab:red", lw=4, solid_capstyle="butt", zorder=3)
    pad = 0.3
    ax.set_xlim(x0 - pad, x1 + pad)
    ax.set_ylim(-pad, config.stem_length + config.width + pad)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    return ax


def plot_trajectories(
    config: MazeConfig, trajectories, ax=None, labels=None, barriers=(False, False)
):
    """Draw the maze and one line per path, with its start (o) and end (x) marked.

    ``trajectories`` is a list of arrays of shape (steps + 1, 2) in maze coordinates.
    """
    ax = plot_maze(config, ax, barriers)
    labels = labels if labels is not None else [None] * len(trajectories)
    for path, label in zip(trajectories, labels, strict=True):
        path = np.asarray(path)
        (line,) = ax.plot(path[:, 0], path[:, 1], lw=1, alpha=0.8, label=label, zorder=2)
        ax.plot(*path[0], "o", color=line.get_color(), ms=4, zorder=2)
        ax.plot(*path[-1], "x", color=line.get_color(), ms=6, zorder=2)
    if any(label is not None for label in labels):
        ax.legend(fontsize=7, loc="lower right")
    return ax
