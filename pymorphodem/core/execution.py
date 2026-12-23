"""Cooperative cancellation shared by array, windowed and QGIS execution."""
from contextlib import contextmanager
from contextvars import ContextVar
import os

from .memory import MemoryBudgetExceededError

_cancelled = ContextVar("morphodem_cancelled", default=None)


def checkpoint():
    callback = _cancelled.get()
    if callback is not None and callback():
        raise InterruptedError("MorphoDEM processing was cancelled")


@contextmanager
def execution_scope(cancelled):
    token = _cancelled.set(cancelled)
    try:
        checkpoint()
        yield
    finally:
        _cancelled.reset(token)


def memory_limit_mb():
    """Return the configured full-grid memory ceiling in MiB."""
    limit_mb = float(os.environ.get("MORPHODEM_MEMORY_LIMIT_MB", "1024"))
    if not 0 < limit_mb < float("inf"):
        raise ValueError("MORPHODEM_MEMORY_LIMIT_MB must be positive and finite")
    return limit_mb


def guard_full_grid(shape, *, bytes_per_cell=512, hydrology=False):
    """Conservative working-set estimate, not an out-of-core hydrology claim."""
    limit_mb = memory_limit_mb()
    rows, cols = int(shape[0]), int(shape[1])
    estimated = rows * cols * bytes_per_cell
    estimated_mib = estimated / 1024**2
    if estimated > limit_mb * 1024**2:
        advice = (
            " For large catchments or full hydrological analysis, use WhiteboxTools, "
            "GRASS GIS (r.watershed, r.fill.dir, r.stream.*), SAGA GIS or TauDEM."
            if hydrology else ""
        )
        raise MemoryBudgetExceededError(
            f"Full-grid working-set estimate {estimated_mib:.1f} MiB exceeds "
            f"MORPHODEM_MEMORY_LIMIT_MB={limit_mb:g}. Use windowed products or a smaller DEM. "
            f"Raise the limit only after checking available RAM.{advice}",
            estimated_mib=estimated_mib,
            limit_mib=limit_mb,
            rows=rows,
            cols=cols,
            bytes_per_cell=bytes_per_cell,
            hydrology=hydrology,
        )
    checkpoint()


def run_controlled(function, *, cancelled=None, **kwargs):
    with execution_scope(cancelled):
        return function(**kwargs)
