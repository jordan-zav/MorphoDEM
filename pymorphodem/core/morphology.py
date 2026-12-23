"""Local morphology on north-up grids with physical (dy, dx) spacing."""

import math

import numpy as np

from .execution import checkpoint
from .focal import local_stat
from .terrain import _horizon_angles, _safe_gradient, dev, slope_deg

DEFAULT_TPI_SCALES = (5, 21)
DEFAULT_DAH_AZIMUTH = 202.5
DEFAULT_HI_WINDOW = 11


def convergence_index(dem, *, cell_size=(1.0, 1.0)):
    """Compare eight downslope vectors with the directions toward the centre."""
    gy, gx = _safe_gradient(dem, cell_size=cell_size)
    dy, dx = cell_size
    rows, cols = dem.shape
    gy, gx = (np.pad(axis, 1, mode="edge") for axis in (gy, gx))
    total = np.zeros(dem.shape, dtype=np.float64)
    for dr, dc in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1),
                   (1, -1), (1, 0), (1, 1)):
        checkpoint()
        region = np.s_[1 + dr:1 + dr + rows, 1 + dc:1 + dc + cols]
        row_grad = gy[region].astype(np.float64)
        col_grad = gx[region].astype(np.float64)
        magnitude = np.hypot(row_grad, col_grad)
        cosine = np.where(np.isfinite(magnitude), 0.0, np.nan)
        np.divide(row_grad * (dr * dy) + col_grad * (dc * dx),
                  magnitude * math.hypot(dr * dy, dc * dx),
                  out=cosine, where=magnitude > 0)
        total += np.degrees(np.arccos(np.clip(cosine, -1, 1)))
    return np.where(np.isfinite(dem), (total / 8 - 90) * (100 / 90), np.nan).astype(np.float32)


def hypsometric_integral(dem, *, window=DEFAULT_HI_WINDOW):
    """Return (local mean − minimum) / (maximum − minimum), or 0.5 on flats."""
    return local_stat(dem, window, "hypsometric_integral", use_rust=False).astype(np.float32)


def diurnal_anisotropic_heat(dem, *, azimuth_deg=DEFAULT_DAH_AZIMUTH, cell_size=(1.0, 1.0)):
    """Signed exposure proxy in radians for a compass azimuth in degrees."""
    gy, gx = _safe_gradient(dem, cell_size=cell_size)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    exposure = np.cos(math.radians(azimuth_deg % 360) - aspect) * slope
    return np.where(slope == 0, 0, exposure).astype(np.float32)


def tpi_windows(scales):
    """Validate odd windows and select the first and last for classification."""
    windows = DEFAULT_TPI_SCALES if scales is None else tuple(scales)
    if len(windows) < 2 or any(
        not isinstance(size, (int, np.integer)) or size < 3 or size % 2 == 0
        for size in windows
    ) or windows[0] >= windows[-1]:
        raise ValueError("TPI landforms requires at least two odd windows >= 3, with first < last")
    return int(windows[0]), int(windows[-1])


def tpi_landforms(dem, *, scales=DEFAULT_TPI_SCALES, cell_size=(1.0, 1.0)):
    """Ten landform classes from two standardized position windows and slope."""
    small, large = tpi_windows(scales)
    local, broad = dev(dem, window=small), dev(dem, window=large)
    slope = slope_deg(dem, cell_size=cell_size)
    local_bin = (local > -1).astype(np.intp) + (local >= 1)
    broad_bin = (broad > -1).astype(np.intp) + (broad >= 1)
    classes = np.array([[1, 2, 3], [4, 5, 7], [8, 9, 10]])[local_bin, broad_bin]
    classes[(classes == 5) & (slope > 5)] = 6
    valid = np.isfinite(local) & np.isfinite(broad) & np.isfinite(slope)
    return np.where(valid, classes, np.nan).astype(np.float32)


def sky_illumination(dem, *, radius, directions=16, cell_size=(1.0, 1.0)):
    """Mean nonnegative directional illumination relative to an open flat sky."""
    if not isinstance(directions, (int, np.integer)) or directions < 4:
        raise ValueError("directions must be an integer >= 4")
    horizons = _horizon_angles(dem, radius=radius, directions=directions, cell_size=cell_size)
    gy, gx = _safe_gradient(dem, cell_size=cell_size)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    cos_slope, sin_slope = np.cos(slope), np.sin(slope)
    total = np.zeros(dem.shape, dtype=np.float64)
    for index, horizon in enumerate(horizons):
        checkpoint()
        theta = math.tau * index / directions
        h = np.maximum(horizon, 0)
        sector = (cos_slope * np.cos(h)**2
                  + sin_slope * np.cos(theta - aspect) * (math.pi / 2 - h - 0.5 * np.sin(2 * h)))
        total += np.maximum(sector, 0)
    return np.clip(total / directions, 0, 1).astype(np.float32)
