"""Tests for MorphoDEM 1.3.1 RAM telemetry and structured budget exceptions."""
import os
import pytest

from pymorphodem.core.execution import guard_full_grid
from pymorphodem.core.memory import MemoryBudgetExceededError, get_system_memory_mib


def test_system_memory_mib_shape():
    info = get_system_memory_mib()
    if info is not None:
        assert set(info.keys()) == {"total_mib", "available_mib", "used_mib"}
        assert info["total_mib"] > 0
        assert 0 <= info["available_mib"] <= info["total_mib"] * 1.05
        assert info["used_mib"] >= 0


def test_guard_full_grid_raises_structured_error(monkeypatch):
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "1024")
    with pytest.raises(MemoryBudgetExceededError) as exc_info:
        guard_full_grid((2366, 1603), bytes_per_cell=512, hydrology=False)
    err = exc_info.value
    assert isinstance(err, MemoryError)
    assert err.rows == 2366
    assert err.cols == 1603
    assert err.limit_mib == pytest.approx(1024.0)
    assert err.estimated_mib == pytest.approx((2366 * 1603 * 512) / (1024**2))
    assert "MORPHODEM_MEMORY_LIMIT_MB=1024" in str(err)


def test_guard_full_grid_allows_when_limit_raised(monkeypatch):
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "4096")
    guard_full_grid((2366, 1603), bytes_per_cell=512, hydrology=False)
    assert os.environ["MORPHODEM_MEMORY_LIMIT_MB"] == "4096"


def test_guard_full_grid_hydrology_advice(monkeypatch):
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "1")
    with pytest.raises(MemoryBudgetExceededError) as exc_info:
        guard_full_grid((100, 100), bytes_per_cell=512, hydrology=True)
    assert exc_info.value.hydrology is True
    assert "WhiteboxTools" in str(exc_info.value)
