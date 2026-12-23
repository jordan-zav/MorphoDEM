"""Signed multiscale topographic position as a masked RGB GeoTIFF."""

from __future__ import annotations

import json
from functools import partial
from pathlib import Path
from typing import Iterable

import numpy as np

from pymorphodem._version import __version__
from pymorphodem.core.execution import checkpoint, guard_full_grid
from pymorphodem.core.io import raster_cell_size
from pymorphodem.core.raster_backend import get_backend
from pymorphodem.core.terrain import dev
from pymorphodem.output import atomic_product

DEFAULT_LOCAL_SCALES = (3, 5, 7)
DEFAULT_MESO_SCALES = (9, 15, 21)
DEFAULT_BROAD_SCALES = (25, 45, 65)
DEFAULT_CUTOFF = 2.5


def rgb_parameters(local_scales, meso_scales, broad_scales, cutoff):
    """Validate and return ordered window groups and the contrast cutoff."""
    groups = tuple(tuple(group) for group in (local_scales, meso_scales, broad_scales))
    for group in groups:
        if not group or any(
            isinstance(size, (bool, np.bool_)) or not isinstance(size, (int, np.integer))
            or size < 3 or size % 2 == 0 for size in group
        ):
            raise ValueError("Each MSTP RGB scale group requires odd integer windows >= 3")
    if isinstance(cutoff, (bool, np.bool_)) or not np.isfinite(cutoff) or cutoff <= 0:
        raise ValueError("MSTP RGB cutoff must be positive and finite")
    return tuple(tuple(map(int, group)) for group in groups), float(cutoff)


def _compose(dem, groups, cutoff):
    valid = np.isfinite(dem)
    rgb = np.empty((3, *dem.shape), dtype=np.uint8)
    for band, windows in enumerate(reversed(groups)):
        selected = dev(dem, window=windows[0])
        for window in windows[1:]:
            candidate = dev(dem, window=window)
            take = np.isfinite(candidate) & (~np.isfinite(selected) | (np.abs(candidate) > np.abs(selected)))
            selected[take] = candidate[take]
        band_valid = np.isfinite(selected)
        valid &= band_valid
        signed = np.clip(np.where(band_valid, selected, 0).astype(np.float64) / cutoff, -1, 1)
        rgb[band] = np.rint(128 + 127 * signed).astype(np.uint8)
    rgb[:, ~valid] = 0
    return rgb, valid


def compute_mstp_rgb_array(
    dem: np.ndarray, *,
    local_scales: Iterable[int] = DEFAULT_LOCAL_SCALES,
    meso_scales: Iterable[int] = DEFAULT_MESO_SCALES,
    broad_scales: Iterable[int] = DEFAULT_BROAD_SCALES,
    cutoff: float = DEFAULT_CUTOFF,
) -> tuple[np.ndarray, np.ndarray]:
    """Return uint8 (3, H, W) RGB and a boolean (H, W) validity mask.

    Each channel uses the signed DEV of greatest absolute magnitude in its
    group. The first finite scale wins ties. R is broad, G meso, B local.
    A pixel needs at least one finite DEV in each group. Valid values map
    linearly from [-cutoff, cutoff] to [1, 255]. Masked bytes are zero.
    """
    groups, cutoff = rgb_parameters(local_scales, meso_scales, broad_scales, cutoff)
    values = np.asarray(dem, dtype=np.float32)
    if values.ndim != 2 or not values.size:
        raise ValueError("DEM must be a non-empty 2D array")
    return _compose(values, groups, cutoff)


@atomic_product
def compute_mstp_rgb(
    dem_path: str | Path, out_path: str | Path, *,
    local_scales: Iterable[int] = DEFAULT_LOCAL_SCALES,
    meso_scales: Iterable[int] = DEFAULT_MESO_SCALES,
    broad_scales: Iterable[int] = DEFAULT_BROAD_SCALES,
    cutoff: float = DEFAULT_CUTOFF,
    tile_size: int = 0,
) -> Path:
    """Write a 3-band GeoTIFF with an internal validity mask and JSON metadata."""
    groups, cutoff = rgb_parameters(local_scales, meso_scales, broad_scales, cutoff)
    return _write_rgb(
        dem_path, out_path, tile_size=tile_size, halo=max(max(group) for group in groups) // 2,
        method="mstp_rgb", band_order=["broad", "meso", "local"],
        parameters=dict(local_scales=groups[0], meso_scales=groups[1], broad_scales=groups[2], cutoff=cutoff),
        compositor=lambda profile: partial(_compose, groups=groups, cutoff=cutoff),
    )


def _write_rgb(dem_path, out_path, *, tile_size, halo, method, parameters, band_order, compositor):
    """Write RGB blocks through the same internal-mask pipeline."""
    if not isinstance(tile_size, int) or tile_size < 0:
        raise ValueError("tile_size must be an integer >= 0")
    target = Path(out_path)
    if target.resolve() == Path(dem_path).resolve():
        raise ValueError("Input DEM and output raster must be different files")
    backend = get_backend()
    Window = backend.windows.Window
    with backend.open(dem_path) as src:
        if src.count != 1:
            raise ValueError("DEM must have exactly one raster band")
        raster_cell_size(src.profile, method=method)
        compose = compositor(src.profile)
        if not tile_size:
            guard_full_grid((src.height, src.width))
        step = tile_size or max(src.height, src.width)
        profile = dict(driver="GTiff", width=src.width, height=src.height, count=3,
                       crs=src.crs, transform=src.transform, dtype="uint8", nodata=None,
                       tiled=True, compress="lzw", photometric="RGB", blockxsize=256, blockysize=256)
        metadata = dict(framework="MorphoDEM", version=__version__, method=method,
                        shape=[3, src.height, src.width], input_dem=str(Path(dem_path).resolve()),
                        parameters=dict(parameters, tile_size=tile_size),
                        band_order=band_order, nodata_policy="internal_mask")
        target.parent.mkdir(parents=True, exist_ok=True)
        sidecar = target.with_suffix(target.suffix + ".meta.json")
        with backend.Env(GDAL_TIFF_INTERNAL_MASK=True), backend.open(target, "w", **profile) as dst:
            for row in range(0, src.height, step):
                for col in range(0, src.width, step):
                    checkpoint()
                    width, height = min(step, src.width - col), min(step, src.height - row)
                    x, y = max(0, col - halo), max(0, row - halo)
                    right = min(src.width, col + width + halo)
                    bottom = min(src.height, row + height + halo)
                    dem = src.read(1, window=Window(x, y, right - x, bottom - y), masked=True)
                    rgb, valid = compose(dem.astype(np.float32).filled(np.nan))
                    crop = np.s_[row - y:row - y + height, col - x:col - x + width]
                    block = Window(col, row, width, height)
                    for band, channel in enumerate(rgb, 1):
                        dst.write(channel[crop], band, window=block)
                    dst.write_mask(valid[crop], window=block)
        sidecar.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return target
