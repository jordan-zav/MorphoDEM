"""Objective-driven, reproducible terrain-visualization recommendations.

This module deliberately does not decide scientific interpretation.  It turns a
declared mapping objective and the physical size of a target feature into a
transparent processing recipe that a user can inspect, save, modify and rerun.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any

from pymorphodem.api import compute_rrim


@dataclass(frozen=True)
class Recommendation:
    """A method recipe and the reason it was selected."""

    method: str
    role: str
    parameters: dict[str, Any]
    rationale: str


_OBJECTIVES: dict[str, tuple[str, tuple[tuple[str, str, str], ...]]] = {
    "hydrology_mfd": (
        "Drainage exploration with Freeman multiple flow, exponent 1.1.",
        (("fill_depressions", "diagnostic", "Shows how depressions were filled."),
         ("flow_accumulation_mfd", "primary", "Distributes flow among lower neighbours."),
         ("twi_mfd", "support", "Topographic index with multiple-flow area; not observed wetness.")),
    ),
    "drainage": (
        "Direction, basins and downstream length of the D8 network.",
        (("flow_direction_d8", "primary", "Records the outflow direction of each cell."),
         ("drainage_basins_d8", "primary", "Groups the cells that share a DEM outlet."),
         ("flow_length_d8", "diagnostic", "Measures the downstream distance to the outlet.")),
    ),
    "landforms": (
        "Exploratory classification into ten landforms from horizons in eight directions.",
        (
            ("geomorphons", "primary", "Classifies landforms from line-of-sight patterns; anglev1 comparison."),
            ("geomorphon_ternary", "diagnostic", "Keeps the invariant pattern to review the classification."),
            ("slope", "context", "Lets the classes be checked against terrain slope."),
        ),
    ),
    "general_relief": (
        "General reading of the relief without depending on a single light direction.",
        (
            ("multidirectional_hillshade", "context", "Avoids hiding slopes that face away from a single light."),
            ("rrim_multiscale", "detail", "Combines local contrast at several scales."),
            ("slope", "diagnostic", "Shows which slopes explain the contrast."),
        ),
    ),
    "microtopography": (
        "Search for subtle small features such as ditches, mounds or terraces.",
        (
            ("positive_openness", "primary", "Measures how open the upper hemisphere is and highlights subtle forms."),
            ("rrim_multiscale", "secondary", "Highlights local relief at small and medium scales."),
            ("tpi", "diagnostic", "Separates highs and lows relative to their neighbourhood."),
            ("multidirectional_hillshade", "context", "Helps check the morphology visually without single-light bias."),
        ),
    ),
    "lineaments": (
        "Exploratory recognition of lineaments, scarps and discontinuities.",
        (
            ("rrim_structural_multiscale", "primary", "Measures local coherence and orientation at several scales."),
            ("rrim_anisotropic_multiscale", "secondary", "Adds complementary directional contrast."),
            ("slope", "diagnostic", "Helps rule out responses caused only by steep slopes."),
        ),
    ),
    "paleochannels": (
        "Exploratory identification of depressions and abandoned drainage forms.",
        (
            ("negative_openness", "primary", "Highlights the openness of the lower hemisphere, useful for depressions and incised forms."),
            ("rrim_multiscale", "secondary", "Keeps local variation at more than one scale."),
            ("tpi", "diagnostic", "Reveals relatively low areas."),
            ("wetness_proxy", "support", "Adds an auxiliary topographic signal, not a hydrological model."),
        ),
    ),
    "landslides": (
        "Inspection of scarps, roughness and local slope changes related to mass movement.",
        (
            ("rrim_plus", "primary", "Combines local relief, slope, roughness and structure."),
            ("curvature_profile", "diagnostic", "Helps locate changes of convexity along the steepest direction."),
            ("tri_riley", "diagnostic", "Riley roughness against eight neighbours."),
        ),
    ),
    "hydrology": (
        "Surface drainage exploration with depression filling and D8 flow.",
        (
            ("fill_depressions", "diagnostic", "Shows how depressions were modified."),
            ("flow_accumulation_d8", "primary", "Counts contributing cells after filling depressions."),
            ("twi_d8", "support", "Combines D8 contributing area and slope; does not model observed wetness."),
        ),
    ),
}


def available_objectives() -> tuple[str, ...]:
    """Return stable objective identifiers accepted by :func:`recommend`.
    """
    return tuple(_OBJECTIVES)


def _odd_window(value: int) -> int:
    value = max(3, int(value))
    return value if value % 2 else value + 1


def recommend(
    objective: str,
    *,
    pixel_size_m: float,
    feature_min_m: float | None = None,
    feature_max_m: float | None = None,
) -> dict[str, Any]:
    """Build a transparent processing recipe for a terrain-mapping objective.

    Feature dimensions are optional. When supplied, they are converted to odd
    pixel windows. This keeps the recommendation tied to DEM resolution instead
    of to arbitrary hard-coded raster windows.
    """
    if objective not in _OBJECTIVES:
        raise ValueError(f"objective must be one of: {', '.join(available_objectives())}")
    if not math.isfinite(pixel_size_m) or pixel_size_m <= 0:
        raise ValueError("pixel_size_m must be > 0")
    if (feature_min_m is None) != (feature_max_m is None):
        raise ValueError("feature_min_m and feature_max_m must be provided together")
    if feature_min_m is not None and (not math.isfinite(feature_min_m) or feature_max_m is None
                                    or not math.isfinite(feature_max_m)
                                    or feature_min_m <= 0 or feature_max_m < feature_min_m):
        raise ValueError("feature sizes must be positive and feature_max_m must be >= feature_min_m")

    if feature_min_m is None:
        scales = [5, 15, 45]
        scale_basis = "default pixel windows; provide feature_min_m and feature_max_m for physical calibration"
    else:
        mid_m = (feature_min_m + feature_max_m) / 2.0
        scales = sorted({_odd_window(feature_min_m / pixel_size_m), _odd_window(mid_m / pixel_size_m), _odd_window(feature_max_m / pixel_size_m)})
        scale_basis = "windows derived from requested feature sizes and DEM pixel size"

    description, entries = _OBJECTIVES[objective]
    recommendations: list[Recommendation] = []
    for method, role, rationale in entries:
        parameters: dict[str, Any] = {}
        if method in {"geomorphons", "geomorphon_ternary"}:
            # Radius >= 3 permits multiple samples along diagonal rays.
            parameters.update(window=max(7, scales[len(scales) // 2]), flatness_deg=1.0, geomorphon_skip=0)
        elif "multiscale" in method:
            parameters["scales"] = scales
        elif method in {
            "rrim_plus",
            "tpi",
            "tri",
            "wetness_proxy",
            "positive_openness",
            "negative_openness",
            "sky_view_factor",
        }:
            parameters["window"] = scales[len(scales) // 2]
        recommendations.append(Recommendation(method, role, parameters, rationale))

    return {
        "schema_version": "1.0",
        "objective": objective,
        "objective_description": description,
        "input_assumptions": {
            "pixel_size_m": float(pixel_size_m),
            "feature_min_m": feature_min_m,
            "feature_max_m": feature_max_m,
        },
        "scale_windows_px": scales,
        "scale_basis": scale_basis,
        "recommendations": [asdict(item) for item in recommendations],
        "validation_note": "Recommendations guide visual exploration; confirm interpreted features against independent data or field evidence.",
    }


def execute_recipe(recipe, *, dem_path, out_dir):
    """Compatibility entry point; accepts all supported recipe formats."""
    from pymorphodem.recipes import _execute_recipe
    return _execute_recipe(recipe, dem_path=dem_path, out_dir=out_dir, compute=compute_rrim)
