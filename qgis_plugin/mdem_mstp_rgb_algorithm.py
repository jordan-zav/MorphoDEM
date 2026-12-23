"""Dedicated three-band MSTP compositor for QGIS Processing."""

from pathlib import Path

from qgis.core import (
    QgsProcessingException, QgsProcessingParameterNumber,
    QgsProcessingParameterRasterDestination, QgsProcessingParameterRasterLayer,
)
from qgis.PyQt.QtGui import QIcon

from .compat import NumberType
from .relief_parameters import RGB_FIELDS, add_relief_parameters, relief_parameters
from .suite_imports import ensure_suite_importable, processing_help
from .ui_labels import LocalizedAlgorithm, ui


class MDEMMSTPRGBAlgorithm(LocalizedAlgorithm):
    def name(self):
        return "mstp_rgb"

    def displayName(self):
        return ui("Multi-scale topographic position RGB")

    def group(self):
        return ui("Relief visualization")

    def groupId(self):
        return "relief_visualization"

    def icon(self):
        return QIcon(str(Path(__file__).with_name("icon.png")))

    def shortHelpString(self):
        return processing_help(self)

    def helpUrl(self):
        return processing_help(self, url=True)

    def createInstance(self):
        return MDEMMSTPRGBAlgorithm()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterRasterLayer("INPUT_DEM", "Input DEM"))
        add_relief_parameters(self, RGB_FIELDS)
        self.addParameter(QgsProcessingParameterNumber(
            "TILE_SIZE", "Tile size (0 = full array)", NumberType.Integer, defaultValue=512, minValue=0))
        self.addParameter(QgsProcessingParameterRasterDestination("OUTPUT", "Output RGB GeoTIFF"))

    def processAlgorithm(self, parameters, context, feedback):
        dem = self.parameterAsRasterLayer(parameters, "INPUT_DEM", context)
        if dem is None:
            raise QgsProcessingException(ui("Input DEM is required"))
        output = self.parameterAsOutputLayer(parameters, "OUTPUT", context)
        ensure_suite_importable()
        from pymorphodem import compute_mstp_rgb
        from pymorphodem.core.execution import run_controlled

        try:
            options = relief_parameters(self, self.name(), parameters, context)
            result = run_controlled(compute_mstp_rgb, cancelled=feedback.isCanceled,
                                    dem_path=dem.source(), out_path=output,
                                    tile_size=self.parameterAsInt(parameters, "TILE_SIZE", context), **options)
        except (ValueError, RuntimeError, OSError) as error:
            raise QgsProcessingException(str(error)) from error
        return {"OUTPUT": str(result)}
