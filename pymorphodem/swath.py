"""Topographic profiles sampled from finite DEM cell centres."""

from __future__ import annotations

import csv
import os
from pathlib import Path
from uuid import uuid4

import numpy as np

from .core.execution import checkpoint, guard_full_grid
from .core.raster_backend import GridTransform, get_backend

CSV_FIELDS = ("bin_index", "distance_m", "count", "min", "q25", "median",
              "mean", "q75", "max", "std", "relief")


def compute_swath_profile(
    dem, *, transform_or_origin=None, cell_size=(1.0, 1.0),
    start_xy, end_xy, swath_width, step_size=None,
):
    """Summarize finite pixel centres in a rectangular swath along a straight line.

    Pass an affine (a, b, c, d, e, f), a north-up (x, y) corner origin, or
    omit the transform for grid coordinates (x right, y down, origin at corner).
    Distances use the coordinate units (metres for metric grids). Empty bins
    are omitted. The final bin includes the endpoint and may be shorter.
    Standard deviation uses the population convention.
    """
    return compute_swath_polyline(dem, vertices=(start_xy, end_xy),
                                  transform_or_origin=transform_or_origin, cell_size=cell_size,
                                  swath_width=swath_width, step_size=step_size)


def compute_swath_polyline(
    dem, *, vertices, transform_or_origin=None, cell_size=(1.0, 1.0), swath_width, step_size=None,
):
    """Profile connected segments, assigning each cell to its nearest eligible segment."""
    values = np.asarray(dem)
    if values.ndim != 2 or not values.size:
        raise ValueError("DEM must be a non-empty 2D array")
    dy, dx = cell_size
    if not all(np.isfinite(v) and v > 0 for v in (dy, dx)):
        raise ValueError("cell_size must contain positive finite (dy, dx)")
    transform = transform_or_origin
    if transform is None:
        transform = GridTransform(dx, 0, 0, 0, dy, 0)
    elif len(transform) == 2:
        x0, y0 = transform
        transform = GridTransform(dx, 0, x0, 0, -dy, y0)
    a, b, c, d, e, f = transform[:6]
    if not np.isfinite([a, b, c, d, e, f]).all() or a * e == b * d:
        raise ValueError("DEM affine transform must be finite and non-singular")
    step = max(np.hypot(a, d), np.hypot(b, e)) if step_size is None else float(step_size)
    width = float(swath_width)
    if not all(np.isfinite(v) and v > 0 for v in (width, step)):
        raise ValueError("swath_width and step_size must be positive and finite")
    vertices = np.asarray(vertices, dtype=np.float64)
    if vertices.ndim != 2 or vertices.shape[1] != 2 or len(vertices) < 2 or not np.isfinite(vertices).all():
        raise ValueError("A swath requires at least two finite (x, y) vertices")
    vectors = np.diff(vertices, axis=0)
    lengths = np.hypot(vectors[:, 0], vectors[:, 1])
    length = float(lengths.sum())
    bin_ratio = length / step
    if not np.isfinite(bin_ratio) or length <= 0 or bin_ratio >= np.iinfo(np.int64).max:
        raise ValueError("The swath requires a positive line length and a representable bin count")
    bin_count = max(1, int(np.ceil(bin_ratio)))
    rows, cols = np.nonzero(np.isfinite(values))
    x = a * (cols + 0.5) + b * (rows + 0.5) + c
    y = d * (cols + 0.5) + e * (rows + 0.5) + f
    best = np.full(x.shape, np.inf)
    distance = np.zeros(x.shape)
    offset = 0.0
    for (x0, y0), (vx, vy), segment_length in zip(vertices, vectors, lengths):
        checkpoint()
        if segment_length == 0:
            continue
        ux, uy = vx / segment_length, vy / segment_length
        along = (x - x0) * ux + (y - y0) * uy
        cross = np.abs((y - y0) * ux - (x - x0) * uy)
        take = (along >= 0) & (along <= segment_length) & (cross <= width / 2) & (cross < best)
        best[take] = cross[take]
        distance[take] = offset + along[take]
        offset += segment_length

    selected = np.isfinite(best)
    bins = np.minimum(np.floor(distance[selected] / step).astype(np.int64), bin_count - 1)
    heights = values[rows[selected], cols[selected]].astype(np.float64)
    order = np.argsort(bins, kind="stable")
    bins, heights = bins[order], heights[order]
    occupied, starts, counts = np.unique(bins, return_index=True, return_counts=True)
    profile = []
    for index, start, count in zip(occupied, starts, counts):
        checkpoint()
        z = heights[start:start + count]
        zmin, q25, median, q75, zmax = np.percentile(z, (0, 25, 50, 75, 100)).tolist()
        left = int(index) * step
        center = left + (min(length, left + step) - left) / 2
        profile.append(dict(bin_index=int(index), distance_m=center, count=int(count), min=zmin,
                            q25=q25, median=median, mean=float(z.mean()), q75=q75, max=zmax,
                            std=float(z.std()), relief=zmax - zmin))
    return profile


def compute_swath_profile_raster(dem_path, start_xy, end_xy, swath_width, step_size=None, out_csv=None):
    """Read a single-band DEM and optionally publish its straight swath as UTF-8 CSV."""
    return swath_polyline_raster(dem_path, (start_xy, end_xy), swath_width, step_size, out_csv)


def swath_polyline_raster(dem_path, vertices, swath_width, step_size=None, out_csv=None):
    """Read a projected metric DEM or an unreferenced grid for polyline sampling."""
    with get_backend().open(dem_path) as src:
        if src.count != 1:
            raise ValueError("DEM must have exactly one raster band")
        crs = src.crs
        if crs is not None and (not crs.is_projected or not np.isclose(crs.linear_units_factor[1], 1)):
            raise ValueError("Swath distances require a projected metric CRS")
        guard_full_grid((src.height, src.width), bytes_per_cell=128)
        values = src.read(1, masked=True).astype(np.float64).filled(np.nan)
        profile = compute_swath_polyline(values, vertices=vertices, transform_or_origin=src.transform,
                                        swath_width=swath_width, step_size=step_size)
    if out_csv is not None:
        target = Path(out_csv)
        source = Path(dem_path)
        if target.resolve() == source.resolve() or (target.exists() and target.samefile(source)):
            raise ValueError("Input DEM and output CSV must be different files")
        target.parent.mkdir(parents=True, exist_ok=True)
        staged = target.with_name(f".{target.stem}.{uuid4().hex}.partial.csv")
        with staged.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
            writer.writeheader()
            writer.writerows(profile)
        checkpoint()
        os.replace(staged, target)
    return profile
