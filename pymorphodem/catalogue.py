"""Task-oriented grouping and display names shared by every frontend.

METHODS in methods.py keeps its order for saved Processing models; this module
only decides how the methods are presented.
"""

from __future__ import annotations

from .methods import METHODS

# Ordered as a user meets them: see the terrain, measure it, classify it, route water.
CATEGORIES: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("relief_visualization", "Relief visualization", (
        "hillshade", "multidirectional_hillshade", "hillshade_pca",
        "sky_view_factor", "anisotropic_svf", "positive_openness", "negative_openness",
        "openness_difference", "local_dominance", "slrm", "lrm_hesse", "msrm", "mstp", "vat",
        "diurnal_anisotropic_heat", "sky_illumination", "mdow_hillshade", "cast_shadow",
        "dem_smoothing_pm", "wind_exposition",
    )),
    ("rrim", "Red relief image map (RRIM)", (
        "rrim_baseline", "rrim_multiscale", "rrim_anisotropic", "rrim_anisotropic_multiscale",
        "rrim_structural", "rrim_structural_multiscale", "rrim_plus",
    )),
    ("slope_aspect", "Slope and aspect", ("slope", "aspect", "northness", "eastness", "structural_orientation")),
    ("curvature", "Curvature", (
        "curvature_profile", "curvature_plan", "curvature_tangential", "curvature_mean",
        "curvature_gaussian", "unsphericity_curvature", "difference_curvature", "rotor",
        "maximal_curvature", "minimal_curvature",
    )),
    ("position_roughness", "Topographic position and roughness", (
        "tpi", "dev", "local_relief", "elevation_std", "tri", "tri_riley", "vrm",
        "structural_coherence", "terrain_texture", "jenness_surface_area", "surface_convexity",
        "surface_area_ratio", "convergence_index", "hypsometric_integral",
    )),
    ("landforms", "Landforms", ("geomorphons", "geomorphon_ternary", "tpi_landforms", "iwahashi_pike")),
    ("hydrology", "Hydrology", (
        "fill_depressions", "flow_direction_d8", "flow_accumulation_d8", "flow_accumulation_mfd",
        "flow_length_d8", "drainage_basins_d8", "stream_order_strahler", "hand", "ridge_height", "relative_slope_position",
        "twi_d8", "twi_mfd", "wetness_proxy", "spi_d8", "sti_d8",
    )),
)

# Group for the fixed tools (recipes, multi-method runs, benchmarks).
TOOLS_GROUP = ("batch_tools", "Batch, recipes and benchmarks")

METHOD_LABELS: dict[str, str] = {
    "dem_smoothing_pm": "Feature-preserving DEM smoothing (Perona-Malik)",
    "maximal_curvature": "Maximal curvature",
    "minimal_curvature": "Minimal curvature",
    "surface_convexity": "Surface convexity",
    "wind_exposition": "Wind exposition index",
    "structural_coherence": "Structural coherence",
    "structural_orientation": "Structural strike orientation",
    "ridge_height": "Height below nearest divide",
    "relative_slope_position": "Relative slope position (RSP)",
    "terrain_texture": "Terrain surface texture",
    "iwahashi_pike": "Iwahashi-Pike landform classification (12 classes)",
    "mdow_hillshade": "Multidirectional oblique-weighted hillshade (MDOW)",
    "cast_shadow": "Direct insolation with cast shadows",
    "jenness_surface_area": "3D surface area ratio (Jenness)",
    "unsphericity_curvature": "Unsphericity curvature",
    "difference_curvature": "Difference curvature",
    "rotor": "Flow-line torsion (rotor)",
    "convergence_index": "Convergence index",
    "hypsometric_integral": "Local hypsometric integral",
    "diurnal_anisotropic_heat": "Diurnal anisotropic heat (DAH)",
    "tpi_landforms": "TPI landform classification (10 classes)",
    "sky_illumination": "Sky illumination",
    "hillshade": "Hillshade",
    "multidirectional_hillshade": "Multidirectional hillshade",
    "hillshade_pca": "Hillshade PCA",
    "sky_view_factor": "Sky-view factor",
    "anisotropic_svf": "Anisotropic sky-view factor",
    "positive_openness": "Positive openness",
    "negative_openness": "Negative openness",
    "openness_difference": "Openness difference",
    "local_dominance": "Local dominance",
    "slrm": "Simple local relief model (SLRM)",
    "lrm_hesse": "Local relief model (Hesse)",
    "msrm": "Multi-scale relief model (MSRM)",
    "mstp": "Multi-scale topographic position (MSTP)",
    "vat": "Visualization for archaeological topography (VAT)",
    "rrim_baseline": "RRIM baseline",
    "rrim_multiscale": "RRIM multiscale",
    "rrim_anisotropic": "RRIM anisotropic",
    "rrim_anisotropic_multiscale": "RRIM anisotropic multiscale",
    "rrim_structural": "RRIM structural",
    "rrim_structural_multiscale": "RRIM structural multiscale",
    "rrim_plus": "RRIM plus",
    "slope": "Slope",
    "aspect": "Aspect",
    "northness": "Northness",
    "eastness": "Eastness",
    "curvature_profile": "Profile curvature",
    "curvature_plan": "Plan curvature",
    "curvature_tangential": "Tangential curvature",
    "curvature_mean": "Mean curvature",
    "curvature_gaussian": "Gaussian curvature",
    "tpi": "Topographic position index (TPI)",
    "dev": "Deviation from mean elevation (DEV)",
    "local_relief": "Local relief",
    "elevation_std": "Elevation standard deviation",
    "tri": "Terrain ruggedness index (TRI)",
    "tri_riley": "Terrain ruggedness index (Riley)",
    "vrm": "Vector ruggedness measure (VRM)",
    "surface_area_ratio": "Surface area ratio",
    "geomorphons": "Geomorphons",
    "geomorphon_ternary": "Geomorphon ternary pattern",
    "fill_depressions": "Fill depressions",
    "flow_direction_d8": "Flow direction (D8)",
    "flow_accumulation_d8": "Flow accumulation (D8)",
    "flow_accumulation_mfd": "Flow accumulation (MFD)",
    "flow_length_d8": "Flow length (D8)",
    "drainage_basins_d8": "Drainage basins (D8)",
    "stream_order_strahler": "Strahler stream order",
    "hand": "Height above nearest drainage (HAND)",
    "twi_d8": "Topographic wetness index (D8)",
    "twi_mfd": "Topographic wetness index (MFD)",
    "wetness_proxy": "Wetness proxy",
    "spi_d8": "Stream power index (D8)",
    "sti_d8": "Sediment transport index (D8)",
}

CATEGORY_OF: dict[str, str] = {m: cid for cid, _, methods in CATEGORIES for m in methods}
CATEGORY_LABELS: dict[str, str] = {cid: label for cid, label, _ in CATEGORIES}


def method_label(method: str) -> str:
    """Human-readable name of a method."""
    return METHOD_LABELS.get(method, method.replace("_", " ").capitalize())


def methods_in(category_id: str) -> tuple[str, ...]:
    """Methods of a category in presentation order."""
    for cid, _, methods in CATEGORIES:
        if cid == category_id:
            return methods
    raise KeyError(category_id)


def _check() -> None:
    listed = [m for _, _, methods in CATEGORIES for m in methods]
    if sorted(listed) != sorted(METHODS) or len(listed) != len(set(listed)):
        raise RuntimeError("catalogue categories must list every method exactly once")
    if set(METHOD_LABELS) != set(METHODS):
        raise RuntimeError("catalogue labels must cover every method")


_check()
