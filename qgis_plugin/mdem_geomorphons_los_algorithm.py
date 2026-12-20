"""Ten-class line-of-sight geomorphons; separate ID from the legacy model."""

from .ui_labels import ui
from qgis.core import QgsProcessingParameterNumber, QgsProcessingParameterRasterDestination

from .mdem_geomorphons_algorithm import MDEMGeomorphonsAlgorithm
from .suite_imports import ensure_suite_importable


class MDEMGeomorphonsLOSAlgorithm(MDEMGeomorphonsAlgorithm):
    OUTPUT_TERNARY = "OUTPUT_TERNARY"
    SKIP = "SKIP"

    def name(self):
        return "mdem_geomorphons_los"

    def displayName(self):
        return ui("Geomorphons, line of sight (10 forms)")

    def shortHelpString(self):
        from .suite_imports import processing_help

        return processing_help(self)

    def helpUrl(self):
        from .suite_imports import processing_help

        return processing_help(self, url=True)

    def initAlgorithm(self, config=None):
        # Import here as the base module already provides QGIS' raster parameter.
        from qgis.core import QgsProcessingParameterRasterLayer
        self.addParameter(QgsProcessingParameterRasterLayer(self.INPUT_DEM, "Input DEM (projected CRS)"))
        self.addParameter(QgsProcessingParameterNumber(
            self.RADIUS, "Search radius (cells)", QgsProcessingParameterNumber.Integer,
            defaultValue=4, minValue=2,
        ))
        self.addParameter(QgsProcessingParameterNumber(
            self.THRESHOLD, "Flatness threshold (degrees)", QgsProcessingParameterNumber.Double,
            defaultValue=1.0, minValue=0.000001, maxValue=89.999999,
        ))
        self.addParameter(QgsProcessingParameterNumber(
            self.SKIP, "Inner steps to skip", QgsProcessingParameterNumber.Integer,
            defaultValue=0, minValue=0,
        ))
        self.addParameter(QgsProcessingParameterRasterDestination(self.OUTPUT_CLASS, "Landform classes (1-10)"))
        self.addParameter(QgsProcessingParameterRasterDestination(self.OUTPUT_TERNARY, "Canonical ternary pattern"))

    def processAlgorithm(self, parameters, context, feedback):
        from qgis.core import QgsProcessingException
        layer = self.parameterAsRasterLayer(parameters, self.INPUT_DEM, context)
        if layer is None:
            raise QgsProcessingException("Input DEM is required")
        out_class = self.parameterAsOutputLayer(parameters, self.OUTPUT_CLASS, context)
        out_ternary = self.parameterAsOutputLayer(parameters, self.OUTPUT_TERNARY, context)
        ensure_suite_importable()
        from pymorphodem.blocks import compute_geomorphons_block
        compute_geomorphons_block(
            layer.source(), out_class, out_ternary,
            radius=self.parameterAsInt(parameters, self.RADIUS, context),
            flatness_deg=self.parameterAsDouble(parameters, self.THRESHOLD, context),
            skip=self.parameterAsInt(parameters, self.SKIP, context),
        )
        return {self.OUTPUT_CLASS: out_class, self.OUTPUT_TERNARY: out_ternary}

    def createInstance(self):
        return MDEMGeomorphonsLOSAlgorithm()
