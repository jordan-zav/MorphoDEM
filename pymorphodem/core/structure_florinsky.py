"""Structure-tensor azimuths and curvature from the shared 3x3 stencil."""

import numpy as np

from .focal import local_stat
from .terrain import _curvature_terms, _flat_safe_curvature, _safe_gradient, _validate_dem, mean_curvature, profile_curvature


def _structure_tensor(dem, window, cell_size):
    _validate_dem(dem)
    gy, gx = _safe_gradient(dem, cell_size=cell_size)
    valid = np.isfinite(dem)
    gx, gy = (np.where(valid, axis.astype(np.float64), np.nan) for axis in (gx, gy))
    return tuple(local_stat(component, window, "mean", use_rust=False)
                 for component in (gx * gx, gx * gy, gy * gy))


def structural_coherence(dem, *, window=9, cell_size=(1.0, 1.0)):
    """Normalized eigenvalue gap in [0, 1], with zero for finite flats."""
    xx, xy, yy = _structure_tensor(dem, window, cell_size)
    trace = xx + yy
    gap = np.hypot(xx - yy, 2 * xy)
    out = np.where(np.isfinite(trace), 0., np.nan)
    np.divide(gap, trace, out=out, where=trace > 1e-12)
    return np.clip(out, 0, 1).astype(np.float32)


def structural_orientation(dem, *, window=9, cell_size=(1.0, 1.0)):
    """Return clockwise axial strike from north in [0, 180) degrees."""
    xx, xy, yy = _structure_tensor(dem, window, cell_size)
    # The dominant direction from East toward raster South has the same
    # angle as its perpendicular measured clockwise from geographic North.
    strike = np.degrees(0.5 * np.arctan2(2 * xy, xx - yy))
    valid = (xx + yy > 1e-12) & (np.hypot(xx - yy, 2 * xy) > 1e-12)
    # Wrap after rounding as float32, which could otherwise produce 180.
    strike = np.where(valid, strike, np.nan).astype(np.float32) % np.float32(180)
    return np.where(strike == 180, np.float32(0), strike)


def unsphericity_curvature(dem, *, cell_size=(1.0, 1.0)):
    """Half the absolute gap between principal curvatures, in inverse length."""
    p, q, r, s, t, g = _curvature_terms(dem, cell_size=cell_size)
    # Express H² − K via the symmetric shape operator in an orthonormal
    # tangent basis. The eigenvalue gap avoids cancellation near umbilics.
    length = np.sqrt(1 + p * p)
    normal = np.sqrt(1 + g)
    mixed = (1 + p * p) * s - p * q * r
    a = r / (length**2 * normal)
    b = mixed / (length**2 * normal**2)
    c = ((1 + p * p)**2 * t - 2 * p * q * (1 + p * p) * s + (p * q)**2 * r)
    c /= length**2 * normal**3
    return (0.5 * np.hypot(a - c, 2 * b)).astype(np.float32)


def maximal_curvature(dem, *, cell_size=(1.0, 1.0)):
    """Largest principal curvature H + M in inverse length."""
    return mean_curvature(dem, cell_size=cell_size) + unsphericity_curvature(dem, cell_size=cell_size)


def minimal_curvature(dem, *, cell_size=(1.0, 1.0)):
    """Smallest principal curvature H - M in inverse length."""
    return mean_curvature(dem, cell_size=cell_size) - unsphericity_curvature(dem, cell_size=cell_size)


def difference_curvature(dem, *, cell_size=(1.0, 1.0)):
    """Profile curvature minus mean curvature, in inverse length."""
    return profile_curvature(dem, cell_size=cell_size) - mean_curvature(dem, cell_size=cell_size)


def rotor(dem, *, cell_size=(1.0, 1.0)):
    """Flow-line torsion with the same near-flat guard as plan curvature."""
    p, q, r, s, t, g = _curvature_terms(dem, cell_size=cell_size)
    return _flat_safe_curvature((p * p - q * q) * s - p * q * (r - t),
                                g**1.5, g, minimum_g=1e-6)

