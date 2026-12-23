"""Portable, versioned recipes shared by Python, CLI and QGIS.

Legacy recommendation and workbench documents are accepted at the boundary.
Only an explicit method/parameter allowlist reaches the numerical engine.
"""
from __future__ import annotations

import json
import math
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path

from pymorphodem.qml import qml_sidecar_path, write_qml_style
from pymorphodem.api import compute_mstp_rgb, compute_rrim
from pymorphodem.core.morphology import DEFAULT_DAH_AZIMUTH, DEFAULT_HI_WINDOW, DEFAULT_TPI_SCALES, tpi_windows
from pymorphodem.mstp_rgb import (
    DEFAULT_BROAD_SCALES, DEFAULT_CUTOFF, DEFAULT_LOCAL_SCALES, DEFAULT_MESO_SCALES, rgb_parameters,
)
from pymorphodem.core.local_models import DEFAULT_MSTP_SCALES
from pymorphodem.core.rvt import DEFAULT_MSRM_SCALES
from pymorphodem.methods import METHODS, default_window
from pymorphodem.validation import inspect_dem, sha256_file
from pymorphodem.relief_blend_rgb import (
    DEFAULT_SHADE_WEIGHT, DEFAULT_SLRM_CLIP, DEFAULT_SVF_MIN, DEFAULT_WINDOW,
    _parameters as blend_parameters, compute_relief_blend_rgb,
)

FORMAT = "morphodem-recipe"
SCHEMA_VERSION = "1.0"
DEFAULT_PARAMETERS = dict(window=9, scales=[5, 15, 45], azimuth_deg=0., tile_size=0,
                          flatness_deg=1., geomorphon_skip=0, directional_weight=.5,
                          anisotropy_weight=.35, roughness_weight=.25, structural_weight=.15)


RGB_PARAMETERS = dict(local_scales=list(DEFAULT_LOCAL_SCALES), meso_scales=list(DEFAULT_MESO_SCALES),
                      broad_scales=list(DEFAULT_BROAD_SCALES), cutoff=DEFAULT_CUTOFF, tile_size=0)

BLEND_PARAMETERS = dict(window=DEFAULT_WINDOW, slrm_clip=DEFAULT_SLRM_CLIP, svf_min=DEFAULT_SVF_MIN,
                        shade_weight=DEFAULT_SHADE_WEIGHT, directions=16, tile_size=0)
RGB_COMPOSITORS = {"mstp_rgb": compute_mstp_rgb, "relief_blend_rgb": compute_relief_blend_rgb}

RELIEF_PARAMETERS = {
    "dem_smoothing_pm": dict(z_factor=1.0),
    "surface_convexity": dict(window=default_window("surface_convexity")),
    "wind_exposition": dict(directions=16, azimuth_deg=None),
    "hypsometric_integral": dict(window=DEFAULT_HI_WINDOW),
    "diurnal_anisotropic_heat": dict(azimuth_deg=DEFAULT_DAH_AZIMUTH),
    "tpi_landforms": dict(scales=list(DEFAULT_TPI_SCALES)),
    "sky_illumination": dict(directions=16),
    "terrain_texture": dict(window=default_window("terrain_texture")),
    "iwahashi_pike": dict(window=default_window("iwahashi_pike")),
    "mdow_hillshade": dict(altitude_deg=45.0, z_factor=1.0),
    "cast_shadow": dict(azimuth_deg=315.0, altitude_deg=45.0),
    "ridge_height": dict(stream_threshold=50),
    "relative_slope_position": dict(stream_threshold=50),
    "local_dominance": dict(min_radius=10, max_radius=20, directions=16),
    "anisotropic_svf": dict(directions=16, azimuth_deg=315.0),
    "hillshade_pca": dict(directions=16, altitude_deg=45.0, z_factor=1.0),
    "msrm": dict(scales=list(DEFAULT_MSRM_SCALES)),
    "mstp": dict(scales=list(DEFAULT_MSTP_SCALES)),
    "hand": dict(stream_threshold=50),
    "stream_order_strahler": dict(stream_threshold=50),
    "vat": dict(directions=16, azimuth_deg=315.0, altitude_deg=45.0, z_factor=1.0),
}


def _integer(value, name, minimum):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"Recipe {name} must be an integer >= {minimum}")


def _number(value, name, lower, upper, *, exclusive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"Recipe {name} must be finite and numeric")
    valid = lower < value < upper if exclusive else lower <= value <= upper
    if not valid:
        raise ValueError(f"Recipe {name} must be between {lower} and {upper}")


def normalize_recipe(recipe: dict) -> dict:
    """Validate all products and return a detached canonical recipe with defaults.

    Accepts morphodem-recipe/1.0, legacy recommendations schema 1.0, and
    morphodem-workbench/version 1. Does not read DEMs or create output files.
    """
    if not isinstance(recipe, dict):
        raise ValueError("Recipe must be an object")
    kind = recipe.get("format")
    if kind == FORMAT and recipe.get("schema_version") == SCHEMA_VERSION:
        entries = recipe.get("products")
    elif kind == "morphodem-workbench" and type(recipe.get("version")) is int and recipe["version"] == 1:
        entries = recipe.get("products")
    elif kind is None and recipe.get("schema_version") == "1.0":
        entries = recipe.get("recommendations")
    else:
        raise ValueError("Unsupported recipe format or schema_version")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Recipe must contain at least one product")
    if "products" in recipe and "recommendations" in recipe:
        raise ValueError("Recipe cannot contain both products and recommendations")
    assumptions = deepcopy(recipe.get("input_assumptions", {}))
    if not isinstance(assumptions, dict):
        raise ValueError("input_assumptions must be an object")
    if "pixel_size_m" in assumptions and assumptions["pixel_size_m"] is not None:
        _number(assumptions["pixel_size_m"], "pixel_size_m", 0, math.inf, exclusive=True)
    products = []
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("method") not in (*METHODS, *RGB_COMPOSITORS):
            raise ValueError("Each product must define a known method")
        supplied = entry.get("parameters", {})
        if not isinstance(supplied, dict):
            raise ValueError("Product parameters must be an object")
        method = entry["method"]
        role, rationale = entry.get("role", "unspecified"), entry.get("rationale", "")
        if not isinstance(role, str) or not isinstance(rationale, str):
            raise ValueError("Product role and rationale must be strings")
        if method == "mstp_rgb":
            unknown = supplied.keys() - RGB_PARAMETERS.keys()
            if unknown:
                raise ValueError(f"Unsupported recipe parameters: {sorted(unknown)}")
            params = deepcopy(RGB_PARAMETERS | supplied)
            _integer(params["tile_size"], "tile_size", 0)
            for key in ("local_scales", "meso_scales", "broad_scales"):
                if not isinstance(params[key], list):
                    raise ValueError(f"Recipe {key} must be a list of odd pixel windows")
            _number(params["cutoff"], "cutoff", 0, math.inf, exclusive=True)
            rgb_parameters(params["local_scales"], params["meso_scales"], params["broad_scales"], params["cutoff"])
            products.append(dict(method=method, parameters=params, role=role, rationale=rationale))
            continue
        if method == "relief_blend_rgb":
            unknown = supplied.keys() - BLEND_PARAMETERS.keys()
            if unknown:
                raise ValueError(f"Unsupported recipe parameters: {sorted(unknown)}")
            params = BLEND_PARAMETERS | supplied
            _integer(params["tile_size"], "tile_size", 0)
            _integer(params["window"], "window", 3)
            _integer(params["directions"], "directions", 4)
            for key in ("slrm_clip", "svf_min", "shade_weight"):
                _number(params[key], key, -math.inf, math.inf)
            blend_parameters(**{key: value for key, value in params.items() if key != "tile_size"})
            if params["slrm_clip"] <= 0 and params["tile_size"]:
                raise ValueError("Automatic SLRM contrast requires tile_size=0")
            products.append(dict(method=method, parameters=params, role=role, rationale=rationale))
            continue
        relief_defaults = RELIEF_PARAMETERS.get(method, {})
        unknown = set(supplied) - DEFAULT_PARAMETERS.keys() - relief_defaults.keys()
        if unknown:
            raise ValueError(f"Unsupported recipe parameters: {sorted(unknown)}")
        params = deepcopy(DEFAULT_PARAMETERS | relief_defaults)
        params.update(deepcopy(supplied))
        if params["scales"] is None:  # Legacy recommendation recipes allowed null.
            params["scales"] = deepcopy(relief_defaults.get("scales", DEFAULT_PARAMETERS["scales"]))
        _integer(params["window"], "window", 3)
        _integer(params["tile_size"], "tile_size", 0)
        _integer(params["geomorphon_skip"], "geomorphon_skip", 0)
        if not isinstance(params["scales"], list) or not params["scales"]:
            raise ValueError("Recipe scales must be a non-empty list of integers >= 3")
        for scale in params["scales"]:
            _integer(scale, "scale", 3)
        for name in ("directional_weight", "anisotropy_weight", "roughness_weight", "structural_weight"):
            _number(params[name], name, 0, 1)
        _number(params["flatness_deg"], "flatness_deg", 0, 90, exclusive=True)
        if "directions" in params:
            _integer(params["directions"], "directions", 2 if method == "hillshade_pca" else 4)
        if method == "local_dominance":
            _integer(params["min_radius"], "min_radius", 1)
            _integer(params["max_radius"], "max_radius", params["min_radius"])
        if "altitude_deg" in params:
            _number(params["altitude_deg"], "altitude_deg", 0, 90)
            _number(params["altitude_deg"], "altitude_deg", 0, math.inf, exclusive=True)
        if "z_factor" in params:
            _number(params["z_factor"], "z_factor", 0, math.inf, exclusive=True)
        if method in {"msrm", "mstp"} and any(scale % 2 == 0 for scale in params["scales"]):
            raise ValueError(f"Recipe {method.upper()} scales must be odd")
        if method == "tpi_landforms":
            tpi_windows(params["scales"])
        if method == "mstp" and len(params["scales"]) != 3:
            raise ValueError("Recipe MSTP requires exactly three scales")
        if "stream_threshold" in params:
            _integer(params["stream_threshold"], "stream_threshold", 1)
        if method == "rrim_plus" and sum(params[name] for name in (
            "anisotropy_weight", "roughness_weight", "structural_weight"
        )) > 1:
            raise ValueError("Recipe RRIM+ weights must sum to <= 1")
        if method.startswith("geomorphon"):
            radius = (params["window"] + int(params["window"] % 2 == 0)) // 2
            if radius < 2 or params["geomorphon_skip"] > radius - 2:
                raise ValueError("Geomorphon skip must be in [0, radius - 2]; window must be >= 5")
        if method == "wind_exposition" and params["azimuth_deg"] is None:
            products.append(dict(method=method, parameters=params, role=role, rationale=rationale))
            continue
        from pymorphodem.core.rrim import _parse_azimuths
        try:
            angles = _parse_azimuths(params["azimuth_deg"])
            if not all(math.isfinite(angle) for angle in angles):
                raise ValueError("Nonfinite angle")
        except (TypeError, ValueError) as error:
            raise ValueError("Recipe azimuth_deg must contain finite angles") from error
        if method == "hillshade" and angles and not 0 <= angles[0] < 360:
            raise ValueError("Recipe hillshade azimuth must be in [0, 360)")
        if method in {"anisotropic_svf", "vat", "diurnal_anisotropic_heat", "cast_shadow", "wind_exposition"} and len(angles) != 1:
            raise ValueError(f"Recipe {method} requires a single azimuth")
        params["azimuth_deg"] = angles[0] if len(angles) == 1 else angles
        products.append(dict(method=method, parameters=params, role=role, rationale=rationale))
    metadata = deepcopy(recipe.get("metadata", {}))
    if not isinstance(metadata, dict):
        raise ValueError("Recipe metadata must be an object")
    # Retain the interpretation context of recommendation documents as metadata.
    for name in ("objective", "description", "scale_windows_px", "scale_basis", "validation_note"):
        if name in recipe:
            metadata[name] = deepcopy(recipe[name])
    normalized = dict(format=FORMAT, schema_version=SCHEMA_VERSION,
                      input_assumptions=assumptions, metadata=metadata, products=products)
    try:
        json.dumps(normalized, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ValueError("Recipe must contain finite JSON-serializable values") from error
    return normalized


def create_recipe(products: list[dict], *, input_assumptions=None, metadata=None) -> dict:
    """Create a canonical recipe from explicit product methods and parameters."""
    return normalize_recipe(dict(format=FORMAT, schema_version=SCHEMA_VERSION, products=products,
                                 input_assumptions={} if input_assumptions is None else input_assumptions,
                                 metadata={} if metadata is None else metadata))


def load_recipe(path: str | Path) -> dict:
    """Load canonical or legacy JSON, accepting a Windows UTF-8 BOM."""
    return normalize_recipe(json.loads(Path(path).read_text(encoding="utf-8-sig")))


def save_recipe(recipe: dict, path: str | Path) -> Path:
    """Write a validated canonical document usable by every frontend."""
    normalized = normalize_recipe(recipe)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(normalized, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return target


def execute_recipe(recipe: dict | str | Path, *, dem_path: str | Path, out_dir: str | Path,
                   write_qml: bool = False,
                   cancelled: Callable[[], bool] | None = None,
                   progress: Callable[[float], None] | None = None) -> tuple[list[Path], Path]:
    """Execute a portable or legacy recipe, preserving outputs on failure/cancel.

    Validates every product and the DEM before creating outputs. Existing product
    files/manifests are rejected. Cancellation is checked between products. A
    cancelled run returns its completed outputs and a manifest with that status;
    computation failures write a failed manifest and re-raise the original error.
    Set write_qml to export styles for single-band products. RGB products
    carry their display colors in the GeoTIFF.
    """
    return _execute_recipe(recipe, dem_path=dem_path, out_dir=out_dir,
                           cancelled=cancelled, progress=progress, compute=compute_rrim, write_qml=write_qml)


def _execute_recipe(recipe, *, dem_path, out_dir, compute, cancelled=None, progress=None, write_qml=False):
    normalized = normalize_recipe(recipe) if isinstance(recipe, dict) else load_recipe(recipe)
    source_info = inspect_dem(dem_path, expected_pixel_size_m=normalized["input_assumptions"].get("pixel_size_m"))
    source_info["sha256"] = sha256_file(dem_path)
    target = Path(out_dir)
    manifest = target / "recipe_run_manifest.json"
    reservation = target / "recipe_run.reservation.json"
    paths = [target / f"{index:02d}_{entry['method']}.tif" for index, entry in enumerate(normalized["products"], 1)]
    styles = {path: qml_sidecar_path(path) for entry, path in zip(normalized["products"], paths)
              if write_qml and entry["method"] not in RGB_COMPOSITORS}
    for path in [manifest, reservation, *paths, *(Path(str(p) + ".meta.json") for p in paths), *styles.values()]:
        if path.resolve() == Path(dem_path).resolve():
            raise ValueError("Recipe output must differ from the input DEM")
        if path.exists():
            raise FileExistsError(f"Recipe output already exists; choose a new directory: {path}")
    target.mkdir(parents=True, exist_ok=True)
    # An exclusive, retained reservation prevents concurrent jobs from passing
    # the same preflight and overwriting each other's products. No lock cleanup.
    with reservation.open("x", encoding="utf-8") as handle:
        json.dump(dict(format="morphodem-run-reservation", input_sha256=source_info["sha256"]), handle)
    outputs, records = [], []
    report = dict(format="morphodem-run", schema_version=SCHEMA_VERSION, recipe=normalized,
                  input_dem=str(dem_path), input_validation=source_info, outputs=records,
                  status="running", error="")
    try:
        for entry, path in zip(normalized["products"], paths):
            if cancelled is not None and cancelled():
                report["status"] = "cancelled"
                break
            from pymorphodem.core.execution import execution_scope
            with execution_scope(cancelled):
                if entry["method"] in RGB_COMPOSITORS:
                    produced = RGB_COMPOSITORS[entry["method"]](dem_path, path, **entry["parameters"])
                else:
                    produced = compute(dem_path=dem_path, out_path=path, method=entry["method"], **entry["parameters"])
            outputs.append(Path(produced))
            records.append(dict(method=entry["method"], role=entry["role"], rationale=entry["rationale"],
                                parameters=entry["parameters"], output=str(produced),
                                metadata=str(produced) + ".meta.json", sha256=sha256_file(produced)))
            if path in styles:
                with execution_scope(cancelled):
                    style = write_qml_style(entry["method"], styles[path], raster_path=produced)
                records[-1]["style"] = str(style)
            if progress is not None:
                progress(100 * len(outputs) / len(paths))
        else:
            report["status"] = "complete"
        if sha256_file(dem_path) != source_info["sha256"]:
            raise RuntimeError("Input DEM changed while the recipe was running; outputs require review")
    except InterruptedError as error:
        report.update(status="cancelled", error=str(error))
    except Exception as error:
        report.update(status="failed", error=str(error))
        raise
    finally:
        manifest.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return outputs, manifest
