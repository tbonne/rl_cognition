"""Block 0 checks: the package imports, a device is found, and seeding is reproducible."""

import pytest
import torch

import attractor_options
from attractor_options.utils import get_device, mps_works, set_seed


def test_package_imports():
    assert attractor_options.__version__


def test_device_auto_returns_usable_device():
    device = get_device()
    assert device.type in {"cuda", "cpu"}
    x = torch.ones(3, device=device)
    assert x.sum().item() == 3.0


def test_device_cpu_always_available():
    assert get_device("cpu").type == "cpu"


def test_mps_request_fails_clearly_when_unusable():
    if mps_works():
        assert get_device("mps").type == "mps"
    else:
        with pytest.raises(RuntimeError, match="MPS requested"):
            get_device("mps")


def test_seeding_is_reproducible():
    rng = set_seed(123)
    a = (rng.normal(size=3), torch.randn(3))
    rng = set_seed(123)
    b = (rng.normal(size=3), torch.randn(3))
    assert (a[0] == b[0]).all()
    assert torch.equal(a[1], b[1])
