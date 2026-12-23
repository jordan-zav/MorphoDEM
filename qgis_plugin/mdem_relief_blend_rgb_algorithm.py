"""Processing tool for the masked relief blend compositor."""

from qgis.core import (
    QgsProcessingException, QgsProcessingParameterNumber,
    QgsProcessingParameterRasterDestination, QgsProcessingParameterRasterLayer,
)

from .compat import NumberType
from .suite_imports import ensure_suite_importable, processing_help
from .ui_labels import LocalizedAlgorithm, ui


class MDEMReliefBlendRGBAlgorithm(LocalizedAlgorithm):
    def name(self):
        return "relief_blend_rgb"

    def displayName(self):
        return ui("Multi-layer relief blend RGB")

    def groupId(self):
        return "relief_visualization"

    def group(self):
        return ui("Relief visualization")

    def shortHelpString(self):
        return processing_help(self)

    def helpUrl(self):
        return processing_help(self, url=True)

    def createInstance(self):
        return MDEMReliefBlendRGBAlgorithm()

    def initAlgorithm(self, config=None):
        ensure_suite_importable()
        from pymorphodem.relief_blend_rgb import (
            DEFAULT_SHADE_WEIGHT, DEFAULT_SLRM_CLIP, DEFAULT_SVF_MIN, DEFAULT_WINDOW,
        )

        self.addParameter(QgsProcessingParameterRasterLayer("INPUT_DEM", "Input DEM"))
        for name, label, default, minimum in (
            ("WINDOW", "Window", DEFAULT_WINDOW, 3), ("DIRECTIONS", "Compass directions", 16, 4),
            ("TILE_SIZE", "Tile size (0 = full array)", 0, 0),
        ):
            self.addParameter(QgsProcessingParameterNumber(
                name, label, NumberType.Integer, defaultValue=default, minValue=minimum))
        self.addParameter(QgsProcessingParameterNumber(
            "SLRM_CLIP", "SLRM clip (0 or less = automatic)", NumberType.Double, defaultValue=DEFAULT_SLRM_CLIP))
        for name, label, default in (
            ("SVF_MIN", "Minimum sky-view factor", DEFAULT_SVF_MIN),
            ("SHADE_WEIGHT", "Hillshade weight", DEFAULT_SHADE_WEIGHT),
        ):
            self.addParameter(QgsProcessingParameterNumber(
                name, label, NumberType.Double, defaultValue=default, minValue=0, maxValue=1))
        self.addParameter(QgsProcessingParameterRasterDestination("OUTPUT", "Output RGB GeoTIFF"))

    def processAlgorithm(self, parameters, context, feedback):
        dem = self.parameterAsRasterLayer(parameters, "INPUT_DEM", context)
        if dem is None:
            raise QgsProcessingException(ui("Input DEM is required"))
        output = self.parameterAsOutputLayer(parameters, "OUTPUT", context)
        from pymorphodem import compute_relief_blend_rgb
        from pymorphodem.core.execution import run_controlled

        options = {name.lower(): self.parameterAsInt(parameters, name, context)
                   for name in ("WINDOW", "DIRECTIONS", "TILE_SIZE")}
        options.update({name.lower(): self.parameterAsDouble(parameters, name, context)
                        for name in ("SLRM_CLIP", "SVF_MIN", "SHADE_WEIGHT")})
        try:
            result = run_controlled(compute_relief_blend_rgb, cancelled=feedback.isCanceled,
                                    dem_path=dem.source(), out_path=output, **options)
        except (ValueError, RuntimeError, MemoryError, OSError) as error:
            raise QgsProcessingException(str(error)) from error
        return {"OUTPUT": str(result)}
