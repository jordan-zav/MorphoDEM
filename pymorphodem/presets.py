"""Ready-to-run product lists with optional physical scale adaptation."""

import math

# Each scale pair is (target diameter in metres, fallback odd pixel window).
PRESETS = {
    "archaeology_microrelief": (
        ("mdow_hillshade", None), ("slrm", (30, 31)), ("local_dominance", (30, 31)),
        ("vat", (15, 15)), ("sky_view_factor", (15, 15)),
    ),
    "structural_lineaments": (
        ("mdow_hillshade", None), ("structural_orientation", (150, 15)),
        ("structural_coherence", (150, 15)), ("anisotropic_svf", (150, 15)),
        ("unsphericity_curvature", None),
    ),
    "landforms_slopes": (
        ("slope", None), ("tpi_landforms", ((50, 5), (210, 21))),
        ("geomorphons", (210, 21)), ("convergence_index", None), ("relative_slope_position", None),
    ),
    "regional_geomorphology": (
        ("mdow_hillshade", None), ("mstp", ((100, 5), (220, 11), (420, 21))),
        ("vrm", (220, 11)), ("hypsometric_integral", (220, 11)), ("hand", None), ("twi_mfd", None),
    ),
}


def build_preset_products(preset_id: str, pixel_size_m: float | None = None) -> list[dict]:
    """Return independent recipe products, with windows ranging from 3 to 101 pixels."""
    if preset_id not in PRESETS:
        raise ValueError(f"Unknown MorphoDEM preset: {preset_id}")
    if pixel_size_m is not None and (not math.isfinite(pixel_size_m) or pixel_size_m <= 0):
        raise ValueError("pixel_size_m must be finite and positive")

    def pixels(scale):
        target, fallback = scale
        if pixel_size_m is None:
            return fallback
        return min(101, max(3, 2 * round(min(target / pixel_size_m / 2, 50)) + 1))

    products = []
    for method, scale in PRESETS[preset_id]:
        parameters = {}
        if method in {"tpi_landforms", "mstp"}:
            windows = [pixels(item) for item in scale]
            # Keep increasing scales even when clipping would collapse them.
            for index in range(len(windows)):
                lower = windows[index - 1] + 2 if index else 3
                upper = 101 - 2 * (len(windows) - index - 1)
                windows[index] = min(upper, max(lower, windows[index]))
            parameters["scales"] = windows
        elif method == "local_dominance":
            radius = pixels(scale) // 2
            parameters.update(min_radius=max(1, 2 * radius // 3), max_radius=radius)
        elif scale is not None:
            parameters["window"] = max(5 if method == "geomorphons" else 3, pixels(scale))
        products.append({"method": method, "parameters": parameters})
    return products

