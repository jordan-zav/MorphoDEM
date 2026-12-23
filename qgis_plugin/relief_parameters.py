"""Processing inputs shared by individual, generic and batch relief tools."""

from .compat import NumberType
from qgis.core import QgsProcessingParameterNumber, QgsProcessingParameterString


RELIEF_FIELDS = {
    "convexity_window": ("CONVEXITY_WINDOW", "Surface convexity window (pixels)", int, 11, 3),
    "wind_azimuth": ("WIND_AZIMUTH", "Wind azimuth (blank = all directions)", str, "", None),
    "dah_azimuth": ("DAH_AZIMUTH", "Maximum heat exposure azimuth (degrees)", float, 202.5, None),
    "tpi_scales": ("TPI_SCALES", "TPI odd windows (pixels, first and last)", str, "5,21", None),
    "texture_window": ("TEXTURE_WINDOW", "Terrain texture window (pixels)", int, 11, 3),
    "hi_window": ("HI_WINDOW", "Local hypsometric window (pixels)", int, 11, 3),
    "local_scales": ("LOCAL_SCALES", "Local odd windows (blue)", str, "3,5,7", None),
    "meso_scales": ("MESO_SCALES", "Meso odd windows (green)", str, "9,15,21", None),
    "broad_scales": ("BROAD_SCALES", "Broad odd windows (red)", str, "25,45,65", None),
    "cutoff": ("CUTOFF", "Signed DEV cutoff", float, 2.5, 0.000001),
    "min_radius": ("MIN_RADIUS", "Minimum radius (pixels)", int, 10, 1),
    "max_radius": ("MAX_RADIUS", "Maximum radius (pixels)", int, 20, 1),
    "directions": ("DIRECTIONS", "Compass directions", int, 16, 2),
    "altitude_deg": ("ALTITUDE", "Light altitude (degrees)", float, 45.0, 0.000001),
    "z_factor": ("Z_FACTOR", "Hillshade vertical factor", float, 1.0, 0.000001),
    "azimuth_deg": ("RELIEF_AZIMUTH", "Relief azimuth (degrees)", float, 315.0, None),
    "stream_threshold": ("STREAM_THRESHOLD", "Minimum contributing cells for streams", int, 50, 1),
    "scales": ("MSRM_SCALES", "MSRM / MSTP odd windows (pixels, comma-separated)", str, "5,11,21", None),
}


RGB_FIELDS = ("local_scales", "meso_scales", "broad_scales", "cutoff")
_METHOD_FIELDS = {
    "surface_convexity": {"window": "convexity_window"},
    "wind_exposition": {"azimuth_deg": "wind_azimuth"},
    "terrain_texture": {"window": "texture_window"},
    "iwahashi_pike": {"window": "texture_window"},
    "hypsometric_integral": {"window": "hi_window"},
    "diurnal_anisotropic_heat": {"azimuth_deg": "dah_azimuth"},
    "tpi_landforms": {"scales": "tpi_scales"},
}


def method_fields(method):
    from pymorphodem.recipes import RELIEF_PARAMETERS
    if method == "mstp_rgb":
        return {key: key for key in RGB_FIELDS}
    aliases = _METHOD_FIELDS.get(method, {})
    return {key: aliases.get(key, key) for key in RELIEF_PARAMETERS.get(method, {})}


def add_relief_parameters(algorithm, fields=None):
    if fields is None:
        fields = (key for key in RELIEF_FIELDS if key not in RGB_FIELDS)
    for key in fields:
        name, label, value_type, default, minimum = RELIEF_FIELDS[key]
        if value_type is str:
            algorithm.addParameter(QgsProcessingParameterString(name, label, defaultValue=default, optional=key == "wind_azimuth"))
            continue
        number_type = (NumberType.Integer if value_type is int
                       else NumberType.Double)
        bounds = {} if minimum is None else {"minValue": minimum}
        if key == "altitude_deg":
            bounds["maxValue"] = 90
        algorithm.addParameter(QgsProcessingParameterNumber(
            name, label, number_type, defaultValue=default, **bounds))


def relief_parameters(algorithm, method, parameters, context):
    result = {}
    for key, field in method_fields(method).items():
        name, _, value_type, _, _ = RELIEF_FIELDS[field]
        # The generic tools also accept their usual WINDOW and SCALES inputs.
        fallback = {"hi_window": "WINDOW", "texture_window": "WINDOW", "convexity_window": "WINDOW", "tpi_scales": "SCALES", "dah_azimuth": "AZIMUTH"}.get(field)
        if name not in parameters and fallback in parameters:
            name = fallback
        if value_type is str:
            raw = algorithm.parameterAsString(parameters, name, context)
            result[key] = (raw.strip() or None) if field == "wind_azimuth" else [
                int(token) for token in raw.split(",") if token.strip()]
        else:
            getter = algorithm.parameterAsInt if value_type is int else algorithm.parameterAsDouble
            result[key] = getter(parameters, name, context)
    return result
