"""High-level API for MorphoDEM workflows."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from pymorphodem._version import __version__
from pymorphodem.methods import METHODS
from pymorphodem.core.wave3_relief import dem_smoothing_pm, smoothing_steps, surface_convexity, wind_exposition
from pymorphodem.core.structure_florinsky import maximal_curvature, minimal_curvature
from pymorphodem.mstp_rgb import compute_mstp_rgb, compute_mstp_rgb_array
from pymorphodem.output import atomic_product
from pymorphodem.qml import qml_sidecar_path, write_qml_style

from pymorphodem.core.hydrology import (
    fill_depressions, flow_accumulation_d8, twi_d8, d8_drainage_products,
    flow_accumulation_mfd, twi_mfd, spi_d8, sti_d8, hand, stream_order_strahler,
)
from pymorphodem.core.local_models import DEFAULT_MSTP_SCALES, lrm_hesse, mstp, slrm
from pymorphodem.core.geomorphons import FORM_NAMES, geomorphon_components

from pymorphodem.core.solar_relief import MDOW_AZIMUTHS, cast_shadow, mdow_hillshade
from pymorphodem.core.structure_florinsky import (
    difference_curvature, rotor, structural_coherence, structural_orientation, unsphericity_curvature,
)
from pymorphodem.core.surface_morphology import iwahashi_pike, jenness_surface_area, terrain_texture
from pymorphodem.core.hydrology import relative_slope_position, ridge_height
from pymorphodem.methods import default_window
from pymorphodem.core.morphology import (
    DEFAULT_DAH_AZIMUTH, convergence_index, diurnal_anisotropic_heat,
    hypsometric_integral, sky_illumination, tpi_landforms, tpi_windows,
)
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


__all__ = [
    "write_qml_style",
    "compute_array", "compute_raster", "compute_batch",
    "compute_rrim_array", "compute_rrim", "compute_rrim_batch",
    "compute_mstp_rgb_array", "compute_mstp_rgb",
]


def _default_azimuth(method):
    return {"anisotropic_svf": 315.0, "vat": 315.0, "cast_shadow": 315.0,
            "diurnal_anisotropic_heat": DEFAULT_DAH_AZIMUTH}.get(method, 0.0)


def compute_rrim_array(
    dem: np.ndarray,
    *,
    method: str = "rrim_baseline",
    scales: Iterable[int] | None = None,
    window: int | None = None,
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
    The default window is 9 pixels (11 for local HI, texture and Iwahashi–Pike).
    Structural strike is an axial azimuth. MDOW uses altitude_deg and z_factor.
    Cast shadows use window, one solar azimuth and altitude_deg. Ridge height
    and RSP use the same stream_threshold convention as HAND.
    DAH defaults to 202.5 degrees. TPI landforms uses the first and last
    scales (5 and 21 by default). Sky illumination uses directions and window.
    Perona–Malik uses window as its iteration count and z_factor for its
    conductivity threshold. Wind exposition is omnidirectional by default.
    Surface convexity defaults to an 11-pixel window.
    """
    dem = np.asarray(dem, dtype=np.float32).copy()
    if dem.ndim != 2 or not dem.size:
        raise ValueError("DEM must be a non-empty 2D array")
    dem[~np.isfinite(dem)] = np.nan
    if method not in METHODS:
        raise ValueError(f"Unknown method {method!r}; choose from {', '.join(METHODS)}")
    if len(cell_size) != 2 or not all(np.isfinite(v) and v > 0 for v in cell_size):
        raise ValueError("cell_size must contain positive finite (dy, dx)")
    if window is None:
        window = default_window(method)
    if not isinstance(window, (int, np.integer)) or window < 3:
        raise ValueError("window must be an integer >= 3")
    if method != "dem_smoothing_pm":
        window += int(window % 2 == 0)
    scales = None if scales is None else list(scales)
    if scales is not None:
        if any(not isinstance(s, (int, np.integer)) or s < 3 for s in scales):
            raise ValueError("scales must contain integers >= 3")
        if method not in {"msrm", "mstp", "tpi_landforms"}:
            scales = [int(s) + int(s % 2 == 0) for s in scales]
    from pymorphodem.core.rrim import _parse_azimuths
    relief_azimuth = method in {"anisotropic_svf", "vat", "diurnal_anisotropic_heat", "cast_shadow"}
    default_azimuth = _default_azimuth(method)
    wind_omnidirectional = method == "wind_exposition" and azimuth_deg is None
    parsed_azimuths = _parse_azimuths(default_azimuth if azimuth_deg is None else azimuth_deg)
    if method == "wind_exposition" and len(parsed_azimuths) != 1:
        raise ValueError("wind_exposition requires a single azimuth")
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
    elif method == "convergence_index":
        used_scales = [3]
        out = convergence_index(dem, cell_size=cell_size)
        metadata_params.update(window=3, units="index [-100, 100]")
    elif method == "hypsometric_integral":
        used_scales = [window]
        out = hypsometric_integral(dem, window=window)
        metadata_params["units"] = "dimensionless"
    elif method == "diurnal_anisotropic_heat":
        used_scales = [3]
        out = diurnal_anisotropic_heat(dem, azimuth_deg=metadata_azimuth, cell_size=cell_size)
        metadata_params.update(window=3, azimuth_deg=metadata_azimuth, units="radians")
    elif method == "tpi_landforms":
        used_scales = list(tpi_windows(scales))
        out = tpi_landforms(dem, scales=used_scales, cell_size=cell_size)
        metadata_params.update(scales=used_scales, slope_threshold_deg=5., dev_threshold=1.)
    elif method == "sky_illumination":
        used_scales = [window]
        out = sky_illumination(dem, radius=window // 2, directions=directions, cell_size=cell_size)
        metadata_params.update(radius_px=window // 2, directions=directions, nodata_ray_policy="stop",
                               units="dimensionless")
    elif method in {"structural_coherence", "structural_orientation", "terrain_texture", "iwahashi_pike"}:
        used_scales = [window]
        calculate = {
            "structural_coherence": structural_coherence, "structural_orientation": structural_orientation,
            "terrain_texture": terrain_texture, "iwahashi_pike": iwahashi_pike,
        }[method]
        geometry = {} if method == "terrain_texture" else {"cell_size": cell_size}
        out = calculate(dem, window=window, **geometry)
        metadata_params["units"] = {
            "structural_orientation": "degrees_clockwise_from_north_axial",
            "iwahashi_pike": "class_1_to_12",
        }.get(method, "dimensionless")
    elif method == "dem_smoothing_pm":
        used_scales = [window]
        out = dem_smoothing_pm(dem, window=window, cell_size=cell_size, z_factor=z_factor)
        metadata_params.update(iterations=smoothing_steps(window), z_factor=z_factor, units="elevation")
    elif method in {"maximal_curvature", "minimal_curvature"}:
        used_scales = [3]
        curvature = maximal_curvature if method == "maximal_curvature" else minimal_curvature
        out = curvature(dem, cell_size=cell_size)
        metadata_params.update(window=3, units="inverse_length")
    elif method == "surface_convexity":
        used_scales = [window]
        out = surface_convexity(dem, window=window)
        metadata_params.update(units="percent")
    elif method == "wind_exposition":
        used_scales = [window]
        bearing = None if wind_omnidirectional else metadata_azimuth
        out = wind_exposition(dem, window=window, directions=directions, azimuth_deg=bearing, cell_size=cell_size)
        metadata_params.update(azimuth_deg=bearing, directions=directions, units="dimensionless",
                               radius_px=max(1, window // 2), nodata_ray_policy="invalidate")
    elif method == "mdow_hillshade":
        used_scales = [3]
        out = mdow_hillshade(dem, altitude_deg=altitude_deg, z_factor=z_factor, cell_size=cell_size)
        metadata_params.update(window=3, azimuth_deg=list(MDOW_AZIMUTHS), altitude_deg=float(altitude_deg),
                               z_factor=float(z_factor), units="brightness_0_to_255")
    elif method == "cast_shadow":
        used_scales = [window]
        out = cast_shadow(dem, window=window, azimuth_deg=metadata_azimuth,
                          altitude_deg=altitude_deg, cell_size=cell_size)
        metadata_params.update(azimuth_deg=metadata_azimuth, altitude_deg=float(altitude_deg),
                               radius_px=window // 2, nodata_ray_policy="strict", units="dimensionless")
    elif method in {"jenness_surface_area", "unsphericity_curvature", "difference_curvature", "rotor"}:
        used_scales = [3]
        calculate = {
            "jenness_surface_area": jenness_surface_area, "unsphericity_curvature": unsphericity_curvature,
            "difference_curvature": difference_curvature, "rotor": rotor,
        }[method]
        out = calculate(dem, cell_size=cell_size)
        metadata_params.update(window=3, units="dimensionless" if method == "jenness_surface_area" else "inverse_length")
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
    elif method in {"hand", "stream_order_strahler", "ridge_height", "relative_slope_position"}:
        used_scales = []
        calculate = {"hand": hand, "stream_order_strahler": stream_order_strahler,
                     "ridge_height": ridge_height, "relative_slope_position": relative_slope_position}[method]
        out = calculate(dem, cell_size=cell_size, stream_threshold=stream_threshold)
        metadata_params.update(stream_threshold=int(stream_threshold), routing="d8",
                               depression_filling="priority_flood", nodata_boundary="open",
                               units={"stream_order_strahler": "strahler_order",
                                      "relative_slope_position": "dimensionless"}.get(method, "elevation"))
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


@atomic_product
def compute_rrim(
    dem_path: str | Path,
    out_path: str | Path,
    *,
    method: str = "rrim_baseline",
    scales: Iterable[int] | None = None,
    window: int | None = None,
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
    write_qml: bool = False,
) -> Path:
    """Write a terrain product and metadata using compute_rrim_array parameters.

    Set write_qml to generate a QGIS symbology sidecar beside the output.
    """
    if window is None:
        window = default_window(method)
    if tile_size < 0:
        raise ValueError("tile_size must be >= 0")
    if Path(dem_path).resolve() == Path(out_path).resolve():
        raise ValueError("Input DEM and output raster must be different files")
    if azimuth_deg is not None or method != "wind_exposition":
        from pymorphodem.core.rrim import _parse_azimuths
        azimuth_deg = _parse_azimuths(_default_azimuth(method) if azimuth_deg is None else azimuth_deg)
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
    if write_qml:
        if tile_size > 0:
            write_qml_style(method, out_path_obj, raster_path=out_path_obj)
        else:
            write_qml_style(method, out_path_obj, data=out)
    return out_path_obj


def compute_rrim_batch(
    dem_dir: str | Path,
    out_dir: str | Path,
    *,
    method: str = "rrim_baseline",
    pattern: str = "*",
    recursive: bool = True,
    scales: Iterable[int] | None = None,
    window: int | None = None,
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
    write_qml: bool = False,
) -> tuple[list[Path], Path]:
    """Apply compute_rrim parameters to each DEM and write a batch manifest.

    Set write_qml to generate a QGIS symbology sidecar for each output.
    """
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
            write_qml=write_qml,
        )
        written.append(produced)
        item = {"input": str(dem_path), "output": str(produced)}
        if write_qml:
            item["style"] = str(qml_sidecar_path(produced))
        manifest.append(item)

    manifest_path = target_dir / "compute_batch_manifest.json"
    manifest_path.write_text(json.dumps({"items": manifest}, indent=2), encoding="utf-8")
    return written, manifest_path


def inspect_dem(dem_path: str | Path) -> dict[str, Any]:
    """Read exact single-band statistics and estimate the hydrology working set.

    Cell size is (dy, dx) in source CRS units. Suggested odd pixel windows
    use the coarser pixel dimension for projected metre grids. Missing or
    nonfinite values are excluded; undefined statistics are returned as None.
    """
    from pymorphodem.core.execution import guard_full_grid, memory_limit_mb

    from pymorphodem.core.raster_backend import get_backend

    with get_backend().open(dem_path) as dataset:
        if dataset.count != 1:
            raise ValueError("DEM must have exactly one raster band")
        width, height = dataset.width, dataset.height
        guard_full_grid((height, width), bytes_per_cell=24)
        crs = dataset.crs
        projected = bool(crs is not None and crs.is_projected)
        metric = projected and np.isclose(crs.linear_units_factor[1], 1.0)
        a, b, _, d, e, _ = dataset.transform[:6]
        dy, dx = float(np.hypot(b, e)), float(np.hypot(a, d))
        values = dataset.read(1, masked=True).astype(np.float64).compressed()
        nodata = dataset.nodata
    values = values[np.isfinite(values)]
    valid_count = int(values.size)
    stats = np.percentile(values, (0, 2, 50, 98, 100)).tolist() if valid_count else [None] * 5
    estimate = width * height * 512 / 1024**2
    limit = memory_limit_mb()
    windows = {str(metres): max(3, 2 * round(metres / max(dy, dx) / 2) + 1)
               for metres in (10, 30, 100, 300)} if metric and max(dy, dx) > 0 else {}
    return dict(width=width, height=height, crs=crs.to_string() if crs is not None else None,
                is_projected=projected, cell_size=[dy, dx], is_square_pixels=bool(np.isclose(dy, dx)),
                nodata=float(nodata) if nodata is not None and np.isfinite(nodata) else None,
                valid_count=valid_count, nodata_fraction=1 - valid_count / (width * height),
                min=stats[0], p2=stats[1], median=stats[2], p98=stats[3], max=stats[4],
                estimated_hydrology_mb=estimate, memory_limit_mb=limit,
                hydrology_within_limit=estimate <= limit, suggested_windows_px=windows)


def compute_array(dem: np.ndarray, *, method: str = "slope", **parameters) -> tuple[np.ndarray, list[int], dict[str, Any]]:
    """Compute a single-band product. Return (array, used pixel scales, metadata).

    Accepts all compute_rrim_array options, including cell_size=(dy, dx).
    """
    return compute_rrim_array(dem, method=method, **parameters)


def compute_raster(dem_path: str | Path, out_path: str | Path, *, method: str = "slope",
                   write_qml: bool = False, **parameters) -> Path:
    """Write a single-band GeoTIFF and metadata. Return the output path.

    Set write_qml=True for a QGIS sidecar. Accepts all compute_rrim options,
    including tile_size for block processing.
    """
    return compute_rrim(dem_path, out_path, method=method, write_qml=write_qml, **parameters)


def compute_batch(dem_dir: str | Path, out_dir: str | Path, *, method: str = "slope",
                  write_qml: bool = False, **parameters) -> tuple[list[Path], Path]:
    """Apply one method to a directory of DEMs. Return output paths and manifest.

    Set write_qml=True for one QGIS sidecar per GeoTIFF. Accepts all
    compute_rrim_batch options, including pattern and recursive.
    """
    return compute_rrim_batch(dem_dir, out_dir, method=method, write_qml=write_qml, **parameters)
