"""Small utilities shared by every block: device choice and seeding."""

from __future__ import annotations

import random

import numpy as np
import torch


def mps_works() -> bool:
    """Return True if Apple's GPU backend (MPS) can actually run an operation.

    ``torch.backends.mps.is_available()`` can be True while kernels still fail:
    torch 2.16 on macOS 14 raises "language version 3.2 ... incompatible with
    this OS" on the first operation. So we test with a real operation.
    """
    if not torch.backends.mps.is_available():
        return False
    try:
        return torch.ones(2, device="mps").sum().item() == 2.0
    except RuntimeError:
        return False


def get_device(prefer: str = "auto") -> torch.device:
    """Choose where tensors live.

    ``prefer`` is "auto", "cpu", "mps" or "cuda". "auto" picks CUDA (the GPU
    server) if present, otherwise CPU. MPS is used only when asked for, because
    it is unreliable on some macOS versions and gives little speed-up for
    networks this small (decision D-016).
    """
    if prefer == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if prefer == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but not available")
    if prefer == "mps" and not mps_works():
        raise RuntimeError(
            "MPS requested but it cannot run operations on this machine "
            "(often a torch/macOS version mismatch); use device 'cpu'"
        )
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
