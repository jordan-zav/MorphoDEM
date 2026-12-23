"""Windowed processing with method-specific halos and full-grid safeguards."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable
import warnings

import numpy as np
from pymorphodem.core.raster_backend import get_backend

from pymorphodem.core.io import raster_cell_size, read_dem, write_raster
from pymorphodem.methods import GLOBAL_METHODS, METHODS, RELIEF_METHODS, WINDOW_METHODS, default_window

rasterio = get_backend()
Window = rasterio.windows.Window


def compute_tiled(
    input_path: str | Path,
    output_path: str | Path,
    *,
    method: str,
    tile_size: int = 1024,
    window: int | None = None,
    scales: Iterable[int] | None = None,
    azimuth_deg: float | Iterable[float] | str | None = None,
    directional_weight: float = 0.5,
    anisotropy_weight: float = 0.35,
    roughness_weight: float = 0.25,
    structural_weight: float = 0.15,
    flatness_deg: float = 1.0,
    geomorphon_skip: int = 0,
    min_radius: int = 10,
    max_radius: int = 20,
    directions: int = 16,
    altitude_deg: float = 45.0,
    z_factor: float = 1.0,
    stream_threshold: int = 50,
    scratch_dir: str | Path | None = None,
) -> tuple[list[int], dict]:
    """Compute local products with halos; global methods explicitly use full memory.

    RRIM normalization and hydrological connectivity depend on the whole DEM.
    Computing them independently per tile would change the scientific result.
    """
    from pymorphodem.api import _default_azimuth, compute_rrim_array

    if not isinstance(tile_size, int) or tile_size < 1:
        raise ValueError("tile_size must be a positive integer")
    if window is None:
        window = default_window(method)
    if not isinstance(window, (int, np.integer)) or window < 3:
        raise ValueError("window must be an integer >= 3")
    if method not in METHODS:
        raise ValueError(f"Unknown method: {method}")
    if Path(input_path).resolve() == Path(output_path).resolve():
        raise ValueError("Input DEM and output raster must be different files")
    if method != "dem_smoothing_pm":
        window += int(window % 2 == 0)
    scales = None if scales is None else list(scales)
    if azimuth_deg is not None or method != "wind_exposition":
        from pymorphodem.core.rrim import _parse_azimuths
        azimuth_deg = _parse_azimuths(_default_azimuth(method) if azimuth_deg is None else azimuth_deg)
    parameters = dict(
        method=method, window=window, scales=scales, azimuth_deg=azimuth_deg,
        directional_weight=directional_weight, anisotropy_weight=anisotropy_weight,
        roughness_weight=roughness_weight, structural_weight=structural_weight,
        flatness_deg=flatness_deg, geomorphon_skip=geomorphon_skip,
        min_radius=min_radius, max_radius=max_radius, directions=directions,
        altitude_deg=altitude_deg, z_factor=z_factor, stream_threshold=stream_threshold,
    )
    if method.startswith("rrim_"):
        from pymorphodem.streaming import compute_rrim_streamed
        return compute_rrim_streamed(
            input_path, output_path, method=method, tile_size=tile_size, window=window,
            scales=scales, azimuth_deg=azimuth_deg,
            directional_weight=directional_weight,
            anisotropy_weight=anisotropy_weight, roughness_weight=roughness_weight,
            structural_weight=structural_weight,
            scratch_dir=scratch_dir,
        )
    if method in GLOBAL_METHODS:
        from pymorphodem.core.execution import guard_full_grid
        from pymorphodem.methods import HYDROLOGY_METHODS
        with rasterio.open(input_path) as dataset:
            guard_full_grid((dataset.height, dataset.width), hydrology=method in HYDROLOGY_METHODS)
        warnings.warn(
            f"{method} requires global context: using full DEM in memory; "
            "tile_size does not bound memory for this method.",
            RuntimeWarning, stacklevel=2,
        )
        dem, profile = read_dem(input_path)
        out, used_scales, metadata = compute_rrim_array(
            dem, cell_size=raster_cell_size(profile, method=method), **parameters,
        )
        write_raster(output_path, out, profile)
        metadata.update(processing_mode="full_grid_fallback", requested_tile_size=tile_size)
        return used_scales, metadata

    if method in RELIEF_METHODS & WINDOW_METHODS or method in {
        "mstp", "convergence_index", "hypsometric_integral", "diurnal_anisotropic_heat",
        "tpi_landforms", "sky_illumination",
    }:
        from pymorphodem.streaming import relief_halo
        pad = relief_halo(method, window=window, scales=scales, max_radius=max_radius)
    elif method == "dem_smoothing_pm":
        from pymorphodem.core.wave3_relief import smoothing_steps
        pad = smoothing_steps(window)
    elif method in {"vrm", "structural_coherence", "structural_orientation", "terrain_texture", "surface_convexity"}:
        pad = window // 2 + 1  # Focal mean over a one-cell stencil.
    elif method.startswith("curvature_") or method in {
        "slope", "aspect", "hillshade", "multidirectional_hillshade", "tri_riley",
        "northness", "eastness", "surface_area_ratio", "mdow_hillshade",
        "jenness_surface_area", "unsphericity_curvature", "difference_curvature", "rotor",
        "maximal_curvature", "minimal_curvature",
    }:
        pad = 1
    elif method in {"cast_shadow", "wind_exposition"}:
        pad = max(window // 2, 1)
    else:
        pad = window // 2

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(input_path) as src:
        if src.count != 1:
            raise ValueError("DEM must have exactly one raster band")
        profile = src.profile.copy()
        cell_size = raster_cell_size(profile, method=method)
        if method in {"geomorphons", "geomorphon_ternary"}:
            from pymorphodem.core.geomorphons import search_geometry
            _, pad = search_geometry(window // 2, geomorphon_skip, cell_size)
        profile.update(dtype="float32", count=1, nodata=np.nan,
                       tiled=True, blockxsize=256, blockysize=256)
        with rasterio.open(output_path, "w", **profile) as dst:
            for ty in range(0, src.height, tile_size):
                for tx in range(0, src.width, tile_size):
                    from pymorphodem.core.execution import checkpoint
                    checkpoint()
                    tile_w = min(tile_size, src.width - tx)
                    tile_h = min(tile_size, src.height - ty)
                    rx, ry = max(0, tx - pad), max(0, ty - pad)
                    rw = min(src.width, tx + tile_w + pad) - rx
                    rh = min(src.height, ty + tile_h + pad) - ry
                    dem = src.read(1, window=Window(rx, ry, rw, rh), masked=True)
                    dem = dem.astype(np.float32).filled(np.nan)
                    out, used_scales, metadata = compute_rrim_array(
                        dem, cell_size=cell_size, **parameters,
                    )
                    # Keep the actual raster edge: pre-padding would alter derivatives.
                    y0, x0 = ty - ry, tx - rx
                    dst.write(out[y0:y0 + tile_h, x0:x0 + tile_w].astype(np.float32),
                              1, window=Window(tx, ty, tile_w, tile_h))
    metadata.update(processing_mode="windowed", tile_size=tile_size, halo_px=pad)
    return used_scales, metadata
