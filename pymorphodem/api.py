"""High-level API for MorphoDEM workflows."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from pymorphodem._version import __version__
from pymorphodem.methods import METHODS
from pymorphodem.core.hydrology import (
    fill_depressions, flow_accumulation_d8, twi_d8, d8_drainage_products,
    flow_accumulation_mfd, twi_mfd, spi_d8, sti_d8, hand, stream_order_strahler,
)
from pymorphodem.core.local_models import DEFAULT_MSTP_SCALES, lrm_hesse, mstp, slrm
from pymorphodem.core.geomorphons import FORM_NAMES, geomorphon_components

from pymorphodem.core.io import raster_cell_size, read_dem, write_raster
from pymorphodem.core.rrim import (
    rrim_anisotropic,
    rrim_anisotropic_multiscale,
    rrim_baseline,
    rrim_multiscale,
    rrim_plus,
    rrim_plus_components,
    rrim_structural,
    rrim_structural_multiscale,
)
from pymorphodem.core.rvt import (
    DEFAULT_MSRM_SCALES, anisotropic_svf, hillshade_pca, local_dominance, msrm, vat,
)
from pymorphodem.core.terrain import (
    aspect_deg,
    curvature_tangential,
    curvature_gaussian,
    northness,
    eastness,
    vrm,
    dev,
    elevation_std,
    surface_area_ratio,
    openness_difference,
    hillshade,
    mean_curvature,
    multidirectional_hillshade,
    negative_openness,
    plan_curvature,
    positive_openness,
    profile_curvature,
    sky_view_factor,
    slope_deg,
    tpi,
    tri,
    wetness_proxy,
    local_relief,
    tri_riley,
)


def compute_rrim_array(
    dem: np.ndarray,
    *,
    method: str = "rrim_baseline",
    scales: Iterable[int] | None = None,
    window: int = 9,
    azimuth_deg: float | Iterable[float] | str | None = None,
    directional_weight: float = 0.5,
    anisotropy_weight: float = 0.35,
    roughness_weight: float = 0.25,
    structural_weight: float = 0.15,
    cell_size: tuple[float, float] = (1.0, 1.0),
    flatness_deg: float = 1.0,
    geomorphon_skip: int = 0,
    min_radius: int = 10,
    max_radius: int = 20,
    directions: int = 16,
    altitude_deg: float = 45.0,
    z_factor: float = 1.0,
    stream_threshold: int = 50,
) -> tuple[np.ndarray, list[int], dict[str, Any]]:
    """Compute a catalogue method using (dy, dx) spacing and pixel windows.

    Match horizontal and elevation units for physical derivatives. Use metres
    for STI. RRIM uses the spacing for slopes and directional gradients.
    Local Dominance uses min_radius and max_radius in pixels. ASVF and VAT search
    to window // 2 and default to azimuth 315 degrees. MSRM defaults to scales
    (5, 11, 21). Hillshade PCA and VAT accept altitude_deg and z_factor.
    Directions applies to Local Dominance, ASVF, Hillshade PCA and VAT.
    SLRM and Hesse LRM use a circular Gaussian derived from window. MSTP
    uses three odd windows (5, 11, 21 by default). HAND and Strahler use
    stream_threshold contributing cells, including the stream cell itself.
    """
    dem = np.asarray(dem, dtype=np.float32).copy()
    if dem.ndim != 2 or not dem.size:
        raise ValueError("DEM must be a non-empty 2D array")
    dem[~np.isfinite(dem)] = np.nan
    if method not in METHODS:
        raise ValueError(f"Unknown method {method!r}; choose from {', '.join(METHODS)}")
    if len(cell_size) != 2 or not all(np.isfinite(v) and v > 0 for v in cell_size):
        raise ValueError("cell_size must contain positive finite (dy, dx)")
    if not isinstance(window, (int, np.integer)) or window < 3:
        raise ValueError("window must be an integer >= 3")
    window += int(window % 2 == 0)
    scales = None if scales is None else list(scales)
    if scales is not None:
        if any(not isinstance(s, (int, np.integer)) or s < 3 for s in scales):
            raise ValueError("scales must contain integers >= 3")
        if method not in {"msrm", "mstp"}:
            scales = [int(s) + int(s % 2 == 0) for s in scales]
    from pymorphodem.core.rrim import _parse_azimuths
    relief_azimuth = method in {"anisotropic_svf", "vat"}
    default_azimuth = 315.0 if relief_azimuth else 0.0
    parsed_azimuths = _parse_azimuths(default_azimuth if azimuth_deg is None else azimuth_deg)
    if relief_azimuth and len(parsed_azimuths) != 1:
        raise ValueError(f"{method} requires a single azimuth")
    if not all(np.isfinite(a) for a in parsed_azimuths):
        raise ValueError("azimuths must be finite")
    azimuth_deg = parsed_azimuths
    if not all(np.isfinite(w) for w in (
        directional_weight, anisotropy_weight, roughness_weight, structural_weight,
    )):
        raise ValueError("weights must be finite")
    metadata_azimuth = parsed_azimuths if len(parsed_azimuths) > 1 else (parsed_azimuths[0] if parsed_azimuths else 0.0)

    metadata_params: dict[str, Any] = {"window": window, "cell_size": list(cell_size)}
    if method.startswith("rrim_"):
        metadata_params["spacing_policy"] = "physical_cell_size"
    if method == "rrim_baseline":
        out = rrim_baseline(dem, window=window, cell_size=cell_size)
        used_scales: list[int] = [window]
    elif method == "rrim_multiscale":
        used_scales = [int(s) for s in (scales if scales is not None else [5, 15, 45])]
        out = rrim_multiscale(dem, used_scales, cell_size=cell_size)
        metadata_params["scales"] = used_scales
    elif method == "rrim_anisotropic":
        used_scales = [window]
        out = rrim_anisotropic(
            dem,
            window=window,
            azimuth_deg=azimuth_deg,
            cell_size=cell_size,
            directional_weight=directional_weight,
        )
        metadata_params["azimuth_deg"] = metadata_azimuth
        metadata_params["directional_weight"] = float(directional_weight)
    elif method == "rrim_anisotropic_multiscale":
        used_scales = [int(s) for s in (scales if scales is not None else [5, 15, 45])]
        out = rrim_anisotropic_multiscale(
            dem,
            scales=used_scales,
            azimuth_deg=azimuth_deg,
            cell_size=cell_size,
            directional_weight=directional_weight,
        )
        metadata_params["scales"] = used_scales
        metadata_params["azimuth_deg"] = metadata_azimuth
        metadata_params["directional_weight"] = float(directional_weight)
    elif method == "rrim_structural":
        used_scales = [window]
        out = rrim_structural(dem, window=window, azimuth_deg=azimuth_deg, cell_size=cell_size)
        metadata_params["azimuth_deg"] = metadata_azimuth
    elif method == "rrim_structural_multiscale":
        used_scales = [int(s) for s in (scales if scales is not None else [5, 15, 45])]
        out = rrim_structural_multiscale(
            dem,
            scales=used_scales,
            azimuth_deg=azimuth_deg,
            cell_size=cell_size,
        )
        metadata_params["scales"] = used_scales
        metadata_params["azimuth_deg"] = metadata_azimuth
    elif method == "rrim_plus":
        used_scales = [window]
        out = rrim_plus(
            dem,
            window=window,
            azimuth_deg=azimuth_deg,
            cell_size=cell_size,
            anisotropy_weight=anisotropy_weight,
            roughness_weight=roughness_weight,
            structural_weight=structural_weight,
        )
        metadata_params["azimuth_deg"] = metadata_azimuth
        metadata_params["anisotropy_weight"] = float(anisotropy_weight)
        metadata_params["roughness_weight"] = float(roughness_weight)
        metadata_params["structural_weight"] = float(structural_weight)
    elif method == "slope":
        used_scales = [window]
        out = slope_deg(dem, cell_size=cell_size)
    elif method == "aspect":
        used_scales = [window]
        out = aspect_deg(dem, cell_size=cell_size)
    elif method == "hillshade":
        used_scales = [window]
        first_az = float(parsed_azimuths[0]) if parsed_azimuths else 315.0
        out = hillshade(dem, azimuth_deg=first_az, altitude_deg=45.0, z_factor=1.0, cell_size=cell_size)
        metadata_params["azimuth_deg"] = first_az
    elif method == "multidirectional_hillshade":
        used_scales = [window]
        out = multidirectional_hillshade(dem, cell_size=cell_size)
        metadata_params["directions"] = 8
    elif method in {"positive_openness", "negative_openness", "sky_view_factor", "openness_difference"}:
        calculate = {
            "positive_openness": positive_openness, "negative_openness": negative_openness,
            "sky_view_factor": sky_view_factor, "openness_difference": openness_difference,
        }[method]
        used_scales = [window]
        radius = window // 2
        out = calculate(dem, radius=radius, cell_size=cell_size)
        metadata_params.update(radius_px=radius, directions=16, nodata_ray_policy="stop")
    elif method == "local_dominance":
        used_scales = []
        out = local_dominance(dem, min_radius=min_radius, max_radius=max_radius,
                              directions=directions, cell_size=cell_size)
        metadata_params.update(min_radius=int(min_radius), max_radius=int(max_radius),
                               directions=int(directions), units="degrees", nodata_ray_policy="stop")
    elif method in {"anisotropic_svf", "vat"}:
        used_scales = [window]
        radius = window // 2
        ray_params = dict(radius=radius, directions=directions, azimuth_deg=parsed_azimuths[0],
                          cell_size=cell_size)
        if method == "vat":
            out = vat(dem, altitude_deg=altitude_deg, z_factor=z_factor, **ray_params)
            metadata_params.update(altitude_deg=float(altitude_deg), z_factor=float(z_factor))
        else:
            out = anisotropic_svf(dem, **ray_params)
        metadata_params.update(radius_px=radius, directions=int(directions), azimuth_deg=parsed_azimuths[0],
                               nodata_ray_policy="stop")
    elif method == "hillshade_pca":
        used_scales = []
        out = hillshade_pca(dem, directions=directions, altitude_deg=altitude_deg,
                            z_factor=z_factor, cell_size=cell_size)
        metadata_params.update(directions=int(directions), altitude_deg=float(altitude_deg),
                               z_factor=float(z_factor))
    elif method == "msrm":
        sizes = DEFAULT_MSRM_SCALES if scales is None else scales
        out = msrm(dem, scales=sizes)
        used_scales = [int(s) for s in sizes]
        metadata_params.update(scales=used_scales, units="elevation")
    elif method in {"slrm", "lrm_hesse"}:
        out = (slrm if method == "slrm" else lrm_hesse)(dem, window=window, cell_size=cell_size)
        used_scales = [window]
        metadata_params.update(units="elevation", sigma=window // 2 * min(cell_size) / 2)
    elif method == "mstp":
        sizes = DEFAULT_MSTP_SCALES if scales is None else scales
        out = mstp(dem, scales=sizes)
        used_scales = [int(s) for s in sizes]
        metadata_params.update(scales=used_scales, selection="signed_max_absolute_dev_first_tie")
    elif method in {"hand", "stream_order_strahler"}:
        used_scales = []
        calculate = hand if method == "hand" else stream_order_strahler
        out = calculate(dem, cell_size=cell_size, stream_threshold=stream_threshold)
        metadata_params.update(stream_threshold=int(stream_threshold), routing="d8",
                               depression_filling="priority_flood", nodata_boundary="open",
                               units="elevation" if method == "hand" else "strahler_order")
    elif method.startswith("curvature_") or method in {"northness", "eastness", "surface_area_ratio"}:
        calculate = {
            "curvature_profile": profile_curvature, "curvature_plan": plan_curvature,
            "curvature_mean": mean_curvature, "curvature_tangential": curvature_tangential,
            "curvature_gaussian": curvature_gaussian, "northness": northness, "eastness": eastness,
            "surface_area_ratio": surface_area_ratio,
        }[method]
        used_scales = [window]
        out = calculate(dem, cell_size=cell_size)
    elif method == "vrm":
        used_scales = [window]
        out = vrm(dem, window=window, cell_size=cell_size)
    elif method in {"dev", "elevation_std"}:
        used_scales = [window]
        out = (dev if method == "dev" else elevation_std)(dem, window=window)
    elif method == "tpi":
        used_scales = [window]
        out = tpi(dem, window=window)
    elif method == "tri":
        used_scales = [window]
        out = tri(dem, window=window)
    elif method == "wetness_proxy":
        used_scales = [window]
        out = wetness_proxy(dem, window=window, cell_size=cell_size)
    elif method == "local_relief":
        used_scales = [window]
        out = local_relief(dem, window=window)
    elif method == "tri_riley":
        used_scales = [3]
        out = tri_riley(dem)
        metadata_params["window"] = 3
    elif method in {"geomorphons", "geomorphon_ternary"}:
        components = geomorphon_components(
            dem, radius=window // 2, flatness_deg=flatness_deg,
            skip=geomorphon_skip, cell_size=cell_size,
        )
        used_scales = [window]
        out = components["forms" if method == "geomorphons" else "ternary"]
        metadata_params.update({
            "radius_px": window // 2, "flatness_deg": float(flatness_deg),
            "geomorphon_skip": int(geomorphon_skip), "comparison": "anglev1",
            "search_distance": (window // 2) * max(cell_size),
            "search_boundary": "strict", "missing_ray_policy": "require_all_eight",
            "nodata_ray_policy": "stop", "extended_correction": False,
        })
        if method == "geomorphons":
            metadata_params["classes"] = FORM_NAMES
    elif method in {"flow_direction_d8", "drainage_basins_d8", "flow_length_d8"}:
        used_scales = []
        out = d8_drainage_products(dem, cell_size=cell_size)[method]
        metadata_params.update({"depression_filling": "priority_flood", "nodata_boundary": "open"})
        if method == "flow_direction_d8":
            metadata_params["classes"] = {0: "outlet", 1: "N", 2: "NE", 3: "E", 4: "SE",
                                          5: "S", 6: "SW", 7: "W", 8: "NW"}
        elif method == "drainage_basins_d8":
            metadata_params["labels"] = "row_major_outlets_starting_at_1"
            if np.isfinite(out).any() and np.nanmax(out) > 2 ** 24:
                raise ValueError("Too many basin IDs for exact float32 raster output")
        else:
            metadata_params["units"] = "CRS_horizontal_units"
    elif method in {"flow_accumulation_mfd", "twi_mfd"}:
        used_scales = []
        out = (flow_accumulation_mfd if method == "flow_accumulation_mfd" else twi_mfd)(dem, cell_size=cell_size)
        metadata_params.update({"depression_filling": "priority_flood", "nodata_boundary": "open",
                                "routing": "freeman_mfd", "exponent": 1.1,
                                "flat_routing": "priority_flood_tree", "contour_weighting": False})
        if method == "flow_accumulation_mfd":
            metadata_params["units"] = "fractional_contributing_cells_including_self"
        else:
            metadata_params.update(contour_width="sqrt_cell_area", slope_tangent_floor=1e-6)
    elif method in {"fill_depressions", "flow_accumulation_d8", "twi_d8"}:
        used_scales = []
        metadata_params.update({"depression_filling": "priority_flood", "nodata_boundary": "open"})
        if method == "fill_depressions":
            out = fill_depressions(dem)
        elif method == "flow_accumulation_d8":
            out = flow_accumulation_d8(dem, cell_size=cell_size)
            metadata_params["units"] = "contributing_cells_including_self"
        else:
            out = twi_d8(dem, cell_size=cell_size)
            metadata_params.update({"contour_width": "sqrt_cell_area", "slope_tangent_floor": 1e-6})
    elif method in {"spi_d8", "sti_d8"}:
        used_scales = []
        out = (spi_d8 if method == "spi_d8" else sti_d8)(dem, cell_size=cell_size)
        metadata_params.update(depression_filling="priority_flood", nodata_boundary="open",
                               contour_width="sqrt_cell_area", slope_surface="filled_dem")
        if method == "spi_d8":
            metadata_params["stream_power_floor"] = 1e-6
    else:
        raise ValueError(f"Method has no implementation: {method}")

    out[~np.isfinite(dem)] = np.nan
    return out, used_scales, metadata_params


def _write_debug_intermediates(
    *,
    dem: np.ndarray,
    profile: dict[str, Any],
    debug_dir: Path,
    method: str,
    window: int,
    azimuth_deg: float,
    anisotropy_weight: float,
    roughness_weight: float,
    structural_weight: float,
) -> list[str]:
    debug_dir.mkdir(parents=True, exist_ok=True)
    written: list[str] = []

    if method != "rrim_plus":
        return written

    comps = rrim_plus_components(
        dem,
        cell_size=raster_cell_size(profile, method=method),
        window=window,
        azimuth_deg=azimuth_deg,
        anisotropy_weight=anisotropy_weight,
        roughness_weight=roughness_weight,
        structural_weight=structural_weight,
    )
    for name, arr in comps.items():
        target = debug_dir / f"{name}.tif"
        write_raster(target, arr, profile)
        written.append(str(target))
    return written


from .output import atomic_product


@atomic_product
def compute_rrim(
    dem_path: str | Path,
    out_path: str | Path,
    *,
    method: str = "rrim_baseline",
    scales: Iterable[int] | None = None,
    window: int = 9,
    azimuth_deg: float | Iterable[float] | str | None = None,
    directional_weight: float = 0.5,
    anisotropy_weight: float = 0.35,
    roughness_weight: float = 0.25,
    structural_weight: float = 0.15,
    debug_dir: str | Path | None = None,
    tile_size: int = 0,
    flatness_deg: float = 1.0,
    geomorphon_skip: int = 0,
    min_radius: int = 10,
    max_radius: int = 20,
    directions: int = 16,
    altitude_deg: float = 45.0,
    z_factor: float = 1.0,
    stream_threshold: int = 50,
    scratch_dir: str | Path | None = None,
) -> Path:
    """Write a terrain product and metadata using compute_rrim_array parameters."""
    if tile_size < 0:
        raise ValueError("tile_size must be >= 0")
    if Path(dem_path).resolve() == Path(out_path).resolve():
        raise ValueError("Input DEM and output raster must be different files")
    if azimuth_deg is None:
        azimuth_deg = 315.0 if method in {"anisotropic_svf", "vat"} else 0.0
    from pymorphodem.core.rrim import _parse_azimuths
    azimuth_deg = _parse_azimuths(azimuth_deg)
    scales = None if scales is None else list(scales)
    if debug_dir is not None and tile_size > 0:
        raise ValueError("Debug intermediates require tile_size=0")
    if tile_size > 0:
        from pymorphodem.tiling import compute_tiled
        from pymorphodem.core.raster_backend import get_backend
        rasterio = get_backend()

        used_scales, metadata_params = compute_tiled(
            input_path=dem_path,
            output_path=out_path,
            method=method,
            tile_size=tile_size,
            window=window,
            scales=scales,
            azimuth_deg=azimuth_deg,
            directional_weight=directional_weight,
            anisotropy_weight=anisotropy_weight,
            roughness_weight=roughness_weight,
            structural_weight=structural_weight,
            flatness_deg=flatness_deg,
            geomorphon_skip=geomorphon_skip,
            min_radius=min_radius, max_radius=max_radius, directions=directions,
            altitude_deg=altitude_deg, z_factor=z_factor, stream_threshold=stream_threshold,
            scratch_dir=scratch_dir,
        )

        with rasterio.open(out_path) as dst:
            height, width = dst.height, dst.width
            vmin, vmax = float("inf"), float("-inf")
            for _, window_obj in dst.block_windows(1):
                block = dst.read(1, window=window_obj)
                valid = block[~np.isnan(block)]
                if valid.size > 0:
                    vmin = min(vmin, float(np.min(valid)))
                    vmax = max(vmax, float(np.max(valid)))
            value_range = [vmin, vmax] if vmin != float("inf") else [None, None]

        metadata = {
            "framework": "MorphoDEM",
            "version": __version__,
            "method": method,
            "scales": used_scales,
            "parameters": metadata_params,
            "shape": [height, width],
            "value_range": value_range,
            "intermediates": [],
        }

    else:
        from pymorphodem.core.execution import guard_full_grid
        from pymorphodem.core.io import _require_rasterio
        from pymorphodem.methods import HYDROLOGY_METHODS

        with _require_rasterio().open(dem_path) as dataset:
            guard_full_grid((dataset.height, dataset.width), hydrology=method in HYDROLOGY_METHODS)
        dem, profile = read_dem(dem_path)
        out, used_scales, metadata_params = compute_rrim_array(
            dem,
            method=method,
            scales=scales,
            window=window,
            azimuth_deg=azimuth_deg,
            directional_weight=directional_weight,
            anisotropy_weight=anisotropy_weight,
            roughness_weight=roughness_weight,
            structural_weight=structural_weight,
            cell_size=raster_cell_size(profile, method=method),
            flatness_deg=flatness_deg,
            geomorphon_skip=geomorphon_skip,
            min_radius=min_radius, max_radius=max_radius, directions=directions,
            altitude_deg=altitude_deg, z_factor=z_factor, stream_threshold=stream_threshold,
        )

        write_raster(out_path, out, profile)

        intermediates: list[str] = []
        if debug_dir is not None:
            intermediates = _write_debug_intermediates(
                dem=dem,
                profile=profile,
                debug_dir=Path(debug_dir),
                method=method,
                window=window,
                azimuth_deg=azimuth_deg,
                anisotropy_weight=anisotropy_weight,
                roughness_weight=roughness_weight,
                structural_weight=structural_weight,
            )

        metadata = {
            "framework": "MorphoDEM",
            "version": __version__,
            "method": method,
            "scales": used_scales,
            "parameters": metadata_params,
            "shape": [int(out.shape[0]), int(out.shape[1])],
            "value_range": ([float(np.nanmin(out)), float(np.nanmax(out))]
                            if np.isfinite(out).any() else [None, None]),
            "intermediates": intermediates,
        }

    metadata["input_dem"] = str(Path(dem_path).resolve())
    metadata["nodata_policy"] = "propagate_unknown"
    out_path_obj = Path(out_path)
    sidecar = out_path_obj.with_suffix(out_path_obj.suffix + ".meta.json")
    sidecar.write_text(json.dumps(metadata, indent=2, allow_nan=False), encoding="utf-8")
    return out_path_obj


def compute_rrim_batch(
    dem_dir: str | Path,
    out_dir: str | Path,
    *,
    method: str = "rrim_baseline",
    pattern: str = "*",
    recursive: bool = True,
    scales: Iterable[int] | None = None,
    window: int = 9,
    azimuth_deg: float | Iterable[float] | str | None = None,
    directional_weight: float = 0.5,
    anisotropy_weight: float = 0.35,
    roughness_weight: float = 0.25,
    structural_weight: float = 0.15,
    save_debug: bool = False,
    tile_size: int = 0,
    flatness_deg: float = 1.0,
    geomorphon_skip: int = 0,
    min_radius: int = 10,
    max_radius: int = 20,
    directions: int = 16,
    altitude_deg: float = 45.0,
    z_factor: float = 1.0,
    stream_threshold: int = 50,
    scratch_dir: str | Path | None = None,
) -> tuple[list[Path], Path]:
    """Apply compute_rrim parameters to each DEM and write a batch manifest."""
    source_dir = Path(dem_dir)
    target_dir = Path(out_dir)
    source_resolved, target_resolved = source_dir.resolve(), target_dir.resolve()
    if target_resolved == source_resolved or source_resolved.is_relative_to(target_resolved):
        raise ValueError("Output directory must not contain the input directory")
    scales = None if scales is None else list(scales)
    target_dir.mkdir(parents=True, exist_ok=True)

    iterator = source_dir.rglob(pattern) if recursive else source_dir.glob(pattern)
    files = [p for p in iterator if p.is_file() and p.suffix.lower() in {".tif", ".tiff"}
             and not p.resolve().is_relative_to(target_resolved)]
    if not files:
        raise ValueError("No DEM files found for compute batch")

    written: list[Path] = []
    manifest: list[dict[str, Any]] = []
    for dem_path in sorted(files):
        rel = dem_path.relative_to(source_dir)
        out_path = target_dir / rel.with_suffix(".tif")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        debug_dir = None
        if save_debug:
            debug_dir = out_path.parent / (out_path.stem + "_debug")

        produced = compute_rrim(
            dem_path=dem_path,
            out_path=out_path,
            method=method,
            scales=scales,
            window=window,
            azimuth_deg=azimuth_deg,
            directional_weight=directional_weight,
            anisotropy_weight=anisotropy_weight,
            roughness_weight=roughness_weight,
            structural_weight=structural_weight,
            debug_dir=debug_dir,
            tile_size=tile_size,
            flatness_deg=flatness_deg,
            geomorphon_skip=geomorphon_skip,
            min_radius=min_radius, max_radius=max_radius, directions=directions,
            altitude_deg=altitude_deg, z_factor=z_factor, stream_threshold=stream_threshold,
            scratch_dir=scratch_dir,
        )
        written.append(produced)
        manifest.append({"input": str(dem_path), "output": str(produced)})

    manifest_path = target_dir / "compute_batch_manifest.json"
    manifest_path.write_text(json.dumps({"items": manifest}, indent=2), encoding="utf-8")
    return written, manifest_path
