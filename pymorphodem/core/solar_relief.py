"""Directional terrain illumination on north-up DEMs."""

import math

import numpy as np

from .execution import checkpoint
from .terrain import _safe_gradient, _validate_dem

MDOW_AZIMUTHS = (225., 270., 315., 360.)


def _illumination(azimuth, altitude, slope, aspect):
    return np.clip(math.sin(altitude) * np.cos(slope)
                   + math.cos(altitude) * np.sin(slope) * np.cos(azimuth - aspect), 0, 1)


def _solar_geometry(dem, altitude_deg, cell_size, z_factor=1.):
    _validate_dem(dem)
    if not 0 < altitude_deg <= 90:
        raise ValueError("altitude_deg must be in (0, 90]")
    gy, gx = _safe_gradient(dem, cell_size=cell_size)
    magnitude = np.hypot(gx.astype(np.float64), gy)
    return math.radians(altitude_deg), np.arctan(z_factor * magnitude), np.arctan2(-gx, gy), magnitude == 0


def mdow_hillshade(dem, *, altitude_deg=45., z_factor=1., cell_size=(1.0, 1.0)):
    """Mark oblique weights with local aspect and 45° default illumination."""
    if not math.isfinite(z_factor) or z_factor <= 0:
        raise ValueError("z_factor must be positive and finite")
    altitude, slope, aspect, flat = _solar_geometry(dem, altitude_deg, cell_size, z_factor)
    total = np.zeros(dem.shape, dtype=np.float64)
    weights = np.zeros_like(total)
    for angle in MDOW_AZIMUTHS:
        azimuth = math.radians(angle)
        weight = np.where(flat, 0.25, np.sin(aspect - azimuth)**2)
        total += weight * _illumination(azimuth, altitude, slope, aspect)
        weights += weight
    return np.where(np.isfinite(dem), 255 * total / weights, np.nan).astype(np.float32)


def _ray_cells(azimuth, radius, cell_size):
    """Yield intersected cells in order, up to a radius in pixel coordinates."""
    dy, dx = cell_size
    row = -math.cos(azimuth) / dy
    col = math.sin(azimuth) / dx
    length = math.hypot(row, col)
    row, col = row / length, col / length
    row_step = math.copysign(1, row)
    col_step = math.copysign(1, col)
    row_delta = 1 / abs(row) if abs(row) > 1e-15 else math.inf
    col_delta = 1 / abs(col) if abs(col) > 1e-15 else math.inf
    next_row, next_col = row_delta / 2, col_delta / 2
    r = c = 0
    while min(next_row, next_col) <= radius:
        crossing = min(next_row, next_col)
        if math.isclose(next_row, crossing, rel_tol=1e-12):
            r += int(row_step)
            next_row += row_delta
        if math.isclose(next_col, crossing, rel_tol=1e-12):
            c += int(col_step)
            next_col += col_delta
        yield r, c


def cast_shadow(dem, *, window=9, azimuth_deg=315., altitude_deg=45., cell_size=(1.0, 1.0)):
    """Direct illumination with an opaque terrain horizon and strict ray NoData."""
    if not math.isfinite(azimuth_deg):
        raise ValueError("azimuth_deg must be finite")
    if not isinstance(window, (int, np.integer)) or window < 3:
        raise ValueError("window must be an integer >= 3")
    azimuth = math.radians(azimuth_deg % 360)
    altitude, slope, aspect, _ = _solar_geometry(dem, altitude_deg, cell_size)
    valid = np.isfinite(dem)
    rows, cols = dem.shape
    dy, dx = cell_size
    values = dem.astype(np.float64)
    shadowed = np.zeros(dem.shape, dtype=bool)
    for r, c in _ray_cells(azimuth, window // 2, cell_size):
        checkpoint()
        if abs(r) >= rows or abs(c) >= cols:
            break
        centers = np.s_[max(-r, 0):min(rows - r, rows), max(-c, 0):min(cols - c, cols)]
        samples = np.s_[max(r, 0):min(rows + r, rows), max(c, 0):min(cols + c, cols)]
        neighbour = values[samples]
        valid[centers] &= np.isfinite(neighbour)
        horizon = np.arctan2(neighbour - values[centers], math.hypot(r * dy, c * dx))
        shadowed[centers] |= horizon > altitude
    illumination = _illumination(azimuth, altitude, slope, aspect)
    return np.where(valid & np.isfinite(illumination),
                    np.where(shadowed, 0., illumination), np.nan).astype(np.float32)

