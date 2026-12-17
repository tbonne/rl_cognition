"""Small utilities shared by every block: device choice and seeding."""

from __future__ import annotations

import random

import numpy as np
import torch


def get_device(prefer: str = "auto") -> torch.device:
    """Choose where tensors live.

    ``prefer`` is "auto", "cpu" or "cuda". "auto" picks CUDA if the GPU can be
    used, otherwise CPU, so the same code runs whether or not the server's GPU
    is free (decision D-018).
    """
    if prefer == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if prefer not in {"cpu", "cuda"}:
        raise ValueError(f"unknown device {prefer!r}; use 'auto', 'cpu' or 'cuda'")
    if prefer == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but not available")
    return torch.device(prefer)


def set_seed(seed: int) -> np.random.Generator:
    """Seed Python, NumPy and PyTorch, and return a NumPy generator.

    Each training seed is treated as one individual in the experiment (A-006), so
    runs must be reproducible from their seed. Code should draw randomness from
    the returned generator, not from the global NumPy state.
    """
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    return np.random.default_rng(seed)
