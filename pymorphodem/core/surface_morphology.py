"""Focal surface texture, terrain classes and triangular surface area."""

import math

import numpy as np

from .execution import checkpoint
from .focal import local_stat
from .terrain import _validate_dem, slope_deg

DEFAULT_TEXTURE_WINDOW = 11


def terrain_texture(dem, *, window=DEFAULT_TEXTURE_WINDOW):
    """Fraction of 3x3 median departures in the surrounding window."""
    _validate_dem(dem)
    dem = np.where(np.isfinite(dem), dem, np.nan).astype(np.float64)
    padded = np.pad(dem, 1, mode="edge")
    peaks_and_pits = np.empty_like(dem)
    for row in range(dem.shape[0]):
        if row % 32 == 0:
            checkpoint()
        cells = np.lib.stride_tricks.sliding_window_view(padded[row:row + 3], (3, 3))[0]
        difference = np.abs(dem[row] - np.median(cells, axis=(-2, -1)))
        peaks_and_pits[row] = np.where(np.isfinite(difference), difference > 1e-9, np.nan)
    return local_stat(peaks_and_pits, window, "mean", use_rust=False).astype(np.float32)


def iwahashi_pike(dem, *, window=DEFAULT_TEXTURE_WINDOW, cell_size=(1.0, 1.0)):
    """Classify slope, fine texture and high convexity using scene means."""
    texture = terrain_texture(dem, window=window)
    dem = np.where(np.isfinite(dem), dem, np.nan).astype(np.float64)
    slope = slope_deg(dem, cell_size=cell_size)
    residual = dem - local_stat(dem, 3, "mean", use_rust=False)
    convex = np.where(np.isfinite(residual), residual > 0, np.nan)
    convexity = local_stat(convex, window, "mean", use_rust=False)
    valid = np.isfinite(slope) & np.isfinite(texture) & np.isfinite(convexity)
    out = np.full(dem.shape, np.nan, dtype=np.float32)
    if not valid.any():
        return out
    steep = valid & (slope > slope[valid].mean(dtype=np.float64))
    remaining = valid & ~steep
    moderate = remaining & (slope > slope[remaining].mean(dtype=np.float64))
    fine = texture > texture[valid].mean(dtype=np.float64)
    high = convexity > convexity[valid].mean()
    codes = np.where(steep, 1, np.where(moderate, 5, 9)) + 2 * ~fine + ~high
    out[valid] = codes[valid]
    return out


def jenness_surface_area(dem, *, cell_size=(1.0, 1.0)):
    """Eight half-edge triangles per pixel divided by horizontal pixel area."""
    _validate_dem(dem)
    dy, dx = cell_size
    if not all(math.isfinite(v) and v > 0 for v in (dy, dx)):
        raise ValueError("cell_size must contain positive finite (dy, dx)")
    dem = np.where(np.isfinite(dem), dem, np.nan).astype(np.float64)
    rows, cols = dem.shape
    padded = np.pad(dem, 1, constant_values=np.nan)
    offsets = ((-1, 0), (-1, 1), (0, 1), (1, 1),
               (1, 0), (1, -1), (0, -1), (-1, -1))
    total = np.zeros_like(dem)
    flat = np.isfinite(dem)
    for (r1, c1), (r2, c2) in zip(offsets, offsets[1:] + offsets[:1]):
        checkpoint()
        z1 = padded[1 + r1:1 + r1 + rows, 1 + c1:1 + c1 + cols]
        z2 = padded[1 + r2:1 + r2 + rows, 1 + c2:1 + c2 + cols]
        flat &= (z1 == dem) & (z2 == dem)
        a = np.hypot(math.hypot(r1 * dy, c1 * dx), z1 - dem) / 2
        b = np.hypot(math.hypot(r2 * dy, c2 * dx), z2 - dem) / 2
        c = np.hypot(math.hypot((r1 - r2) * dy, (c1 - c2) * dx), z1 - z2) / 2
        # Sorted form of Heron's formula reduces cancellation for thin triangles.
        a, b, c = np.sort(np.stack((a, b, c)), axis=0)[::-1]
        area = np.sqrt(np.maximum((a + (b + c)) * (c - (a - b))
                                  * (c + (a - b)) * (a + (b - c)), 0)) / 4
        total += area
    return np.where(flat, 1., np.maximum(total / (dx * dy), 1.))

