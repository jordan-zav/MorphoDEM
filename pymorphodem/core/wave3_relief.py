"""Local diffusion, surface convexity and topographic wind exposure."""

import numpy as np

from .execution import checkpoint
from .focal import local_stat
from .terrain import _horizon_angles, _safe_gradient, _validate_dem


def smoothing_steps(window):
    """Number of explicit diffusion iterations and exact tile halo."""
    return max(2, min(window, 25))


def dem_smoothing_pm(dem, *, window=9, z_factor=1.0, cell_size=(1.0, 1.0)):
    """Diffuse elevation with zero flux at NoData and raster boundaries."""
    _validate_dem(dem)
    if not np.isfinite(z_factor) or z_factor <= 0:
        raise ValueError("z_factor must be positive and finite")
    values = np.where(np.isfinite(dem), dem, np.nan).astype(np.float64)
    dy, dx = cell_size
    kappa = max(0.10 * z_factor, 1e-6)
    distances = (dy, dy, dx, dx)
    for _ in range(smoothing_steps(window)):
        checkpoint()
        p = np.pad(values, 1, mode="edge")
        flux = np.zeros_like(values)
        for neighbor, distance in zip((p[:-2, 1:-1], p[2:, 1:-1],
                                       p[1:-1, :-2], p[1:-1, 2:]), distances):
            delta = neighbor - values
            delta = np.where(np.isfinite(delta), delta, 0)
            flux += delta / (1 + (delta / (distance * kappa))**2)
        values += 0.15 * flux
    return values.astype(np.float32)


def surface_convexity(dem, *, window=11):
    """Percentage of positive 3x3 mean residuals in a complete window."""
    _validate_dem(dem)
    values = np.where(np.isfinite(dem), dem, np.nan).astype(np.float64)
    residual = values - local_stat(values, 3, "mean", use_rust=False)
    convex = np.where(np.isfinite(residual), residual > 0, np.nan)
    return (100 * local_stat(convex, window, "mean", use_rust=False)).astype(np.float32)


def wind_exposition(dem, *, window=9, directions=16, azimuth_deg=None, cell_size=(1.0, 1.0)):
    """Return a sheltered (<1) to exposed (>1) directional terrain index."""
    radius = max(1, window // 2)
    horizons = _horizon_angles(dem, radius=radius, directions=directions,
                               cell_size=cell_size, strict_nodata=True)
    gy, gx = _safe_gradient(dem, cell_size=cell_size)
    azimuths = 2 * np.pi * np.arange(directions) / directions
    weights = np.ones(directions)
    if azimuth_deg is not None:
        weights = np.maximum(np.cos(azimuths - np.radians(azimuth_deg)), 0)**2
    exposure = np.zeros(dem.shape, dtype=np.float64)
    for horizon, azimuth, weight in zip(horizons, azimuths, weights):
        projected = gx * np.sin(azimuth) - gy * np.cos(azimuth)
        shelter = np.maximum(horizon, 0)
        openness = np.maximum(-horizon, 0)
        angle = -np.arctan(projected) + openness - shelter
        exposure += weight * angle
    return np.exp(exposure / weights.sum()).astype(np.float32)
