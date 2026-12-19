"""Processing inputs shared by individual, generic and batch relief tools."""

from qgis.core import QgsProcessingParameterNumber, QgsProcessingParameterString


RELIEF_FIELDS = {
    "min_radius": ("MIN_RADIUS", "Minimum radius (pixels)", int, 10, 1),
    "max_radius": ("MAX_RADIUS", "Maximum radius (pixels)", int, 20, 1),
    "directions": ("DIRECTIONS", "Compass directions", int, 16, 2),
    "altitude_deg": ("ALTITUDE", "Light altitude (degrees)", float, 45.0, 0.000001),
    "z_factor": ("Z_FACTOR", "Hillshade vertical factor", float, 1.0, 0.000001),
    "azimuth_deg": ("RELIEF_AZIMUTH", "Relief azimuth (degrees)", float, 315.0, None),
    "stream_threshold": ("STREAM_THRESHOLD", "Minimum contributing cells for streams", int, 50, 1),
    "scales": ("MSRM_SCALES", "MSRM / MSTP odd windows (pixels, comma-separated)", str, "5,11,21", None),
}


def add_relief_parameters(algorithm):
    for key, (name, label, value_type, default, minimum) in RELIEF_FIELDS.items():
        if value_type is str:
            algorithm.addParameter(QgsProcessingParameterString(name, label, defaultValue=default))
            continue
        number_type = (QgsProcessingParameterNumber.Integer if value_type is int
                       else QgsProcessingParameterNumber.Double)
        bounds = {} if minimum is None else {"minValue": minimum}
        if key == "altitude_deg":
            bounds["maxValue"] = 90
        algorithm.addParameter(QgsProcessingParameterNumber(
            name, label, number_type, defaultValue=default, **bounds))


def relief_parameters(algorithm, method, parameters, context):
    from pymorphodem.recipes import RELIEF_PARAMETERS

    result = {}
    for key in RELIEF_PARAMETERS.get(method, {}):
        name, _, value_type, _, _ = RELIEF_FIELDS[key]
        if value_type is str:
            raw = algorithm.parameterAsString(parameters, name, context)
            result[key] = [int(token) for token in raw.split(",") if token.strip()]
        else:
            getter = algorithm.parameterAsInt if value_type is int else algorithm.parameterAsDouble
            result[key] = getter(parameters, name, context)
    return result
