"""Shared method catalogue for the API and every frontend.

Append methods at the end: saved Processing models use enum indices.
"""

METHODS = (
    "rrim_baseline", "rrim_multiscale", "rrim_anisotropic",
    "rrim_anisotropic_multiscale", "rrim_structural", "rrim_plus",
    "rrim_structural_multiscale", "slope", "aspect", "hillshade",
    "multidirectional_hillshade", "positive_openness", "negative_openness",
    "sky_view_factor", "curvature_profile", "curvature_plan", "curvature_mean",
    "tpi", "tri", "wetness_proxy", "local_relief", "tri_riley",
    "fill_depressions", "flow_accumulation_d8", "twi_d8",
    "geomorphons", "geomorphon_ternary",
    "flow_direction_d8", "drainage_basins_d8", "flow_length_d8",
    "flow_accumulation_mfd", "twi_mfd",
    "curvature_tangential", "curvature_gaussian", "northness", "eastness", "vrm",
    "dev", "elevation_std", "surface_area_ratio", "openness_difference", "spi_d8", "sti_d8",
    "local_dominance", "anisotropic_svf", "hillshade_pca", "msrm", "vat",
    "slrm", "lrm_hesse", "mstp", "hand", "stream_order_strahler",
    "convergence_index", "hypsometric_integral", "diurnal_anisotropic_heat",
    "tpi_landforms", "sky_illumination",
    "structural_coherence", "structural_orientation", "ridge_height", "relative_slope_position",
    "terrain_texture", "iwahashi_pike", "mdow_hillshade", "cast_shadow", "jenness_surface_area",
    "unsphericity_curvature", "difference_curvature", "rotor",
    "dem_smoothing_pm", "maximal_curvature", "minimal_curvature", "surface_convexity", "wind_exposition",
)

def default_window(method: str) -> int:
    """Default focal window in pixels for the selected method."""
    return 11 if method in {"hypsometric_integral", "terrain_texture", "iwahashi_pike", "surface_convexity"} else 9


RELIEF_LABELS = {
    "local_dominance": "Local Dominance",
    "anisotropic_svf": "Anisotropic Sky-View Factor",
    "hillshade_pca": "Hillshade PCA",
    "msrm": "Multi-Scale Relief Model",
    "vat": "Visualization for Archaeological Topography",
    "slrm": "Simple Local Relief Model",
    "lrm_hesse": "Local Relief Model (Hesse)",
}
RELIEF_METHODS = frozenset(RELIEF_LABELS)
RELIEF_DESCRIPTIONS = {
    "local_dominance": "Mean signed inclination in a pixel ring. Missing cells stop each ray.",
    "anisotropic_svf": "Sky visibility weighted along an azimuth axis. Search radius is half the pixel window.",
    "hillshade_pca": "First component of evenly spaced hillshades. Loads the whole DEM for global scaling.",
    "msrm": "Mean elevation residual across odd pixel windows, in elevation units.",
    "vat": "Equal-weight grayscale blend of illumination, slope, openness and sky visibility. Search radius is half the pixel window.",
    "slrm": "Elevation residual from a circular Gaussian low-pass with NoData-aware weights.",
    "lrm_hesse": "Elevation residual from a trend interpolated locally from subcell zero crossings.",
}

HYDROLOGY_METHODS = frozenset({
    "fill_depressions", "flow_accumulation_d8", "twi_d8",
    "flow_direction_d8", "drainage_basins_d8", "flow_length_d8",
    "flow_accumulation_mfd", "twi_mfd", "spi_d8", "sti_d8", "hand", "stream_order_strahler",
    "ridge_height", "relative_slope_position",
})

GLOBAL_METHODS = HYDROLOGY_METHODS | {"hillshade_pca", "iwahashi_pike"} | frozenset(m for m in METHODS if m.startswith("rrim_"))

WINDOW_METHODS = frozenset({
    "local_dominance", "anisotropic_svf", "msrm", "vat", "slrm", "lrm_hesse",
    "tpi", "tri", "local_relief", "wetness_proxy", "positive_openness",
    "negative_openness", "sky_view_factor", "openness_difference", "vrm", "dev", "elevation_std",
    "hypsometric_integral", "sky_illumination", "dem_smoothing_pm", "surface_convexity", "wind_exposition",
    "structural_coherence", "structural_orientation", "terrain_texture", "iwahashi_pike", "cast_shadow",
}) | frozenset(m for m in METHODS if m.startswith(("rrim_", "geomorphon")))
