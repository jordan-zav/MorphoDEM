"""QGIS line-based swath profiling."""

from qgis.core import (
    QgsCoordinateTransform, QgsCsException, QgsGeometry, QgsProcessingException,
    QgsProcessingParameterFeatureSource, QgsProcessingParameterFileDestination,
    QgsProcessingParameterNumber, QgsProcessingParameterRasterLayer,
)

from .compat import NumberType, distance_meters, vector_line_type
from .suite_imports import ensure_suite_importable, processing_help
from .ui_labels import LocalizedAlgorithm, ui


class MDEMSwathProfileAlgorithm(LocalizedAlgorithm):
    def name(self):
        return "swath_profile"

    def displayName(self):
        return ui("Swath topographic profile")

    def groupId(self):
        return "position_roughness"

    def group(self):
        return ui("Topographic position and roughness")

    def shortHelpString(self):
        return processing_help(self)

    def helpUrl(self):
        return processing_help(self, url=True)

    def createInstance(self):
        return MDEMSwathProfileAlgorithm()

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterRasterLayer("INPUT_DEM", "Input DEM"))
        self.addParameter(QgsProcessingParameterFeatureSource(
            "INPUT_LINE", "Profile line", [vector_line_type()]))
        self.addParameter(QgsProcessingParameterNumber(
            "SWATH_WIDTH", "Total swath width (metres)", NumberType.Double, defaultValue=200, minValue=0))
        self.addParameter(QgsProcessingParameterNumber(
            "STEP_SIZE", "Profile step (metres, 0 = pixel size)", NumberType.Double, defaultValue=0, minValue=0))
        self.addParameter(QgsProcessingParameterFileDestination("OUTPUT_CSV", "Output profile CSV", "CSV files (*.csv)"))

    def processAlgorithm(self, parameters, context, feedback):
        dem = self.parameterAsRasterLayer(parameters, "INPUT_DEM", context)
        lines = self.parameterAsSource(parameters, "INPUT_LINE", context)
        if dem is None or lines is None:
            raise QgsProcessingException(ui("Input DEM and profile line are required"))
        crs = dem.crs()
        if not crs.isValid() or crs.isGeographic() or crs.mapUnits() != distance_meters():
            raise QgsProcessingException(ui("Swath distances require a projected metric CRS"))
        if not lines.sourceCrs().isValid():
            raise QgsProcessingException(ui("Profile line requires a valid CRS"))
        transform = QgsCoordinateTransform(lines.sourceCrs(), crs, context.transformContext())
        target = self.parameterAsFileOutput(parameters, "OUTPUT_CSV", context)
        width = self.parameterAsDouble(parameters, "SWATH_WIDTH", context)
        step = self.parameterAsDouble(parameters, "STEP_SIZE", context) or None
        ensure_suite_importable()
        from pymorphodem.core.execution import execution_scope, checkpoint
        from pymorphodem.swath import swath_polyline_raster

        try:
            with execution_scope(feedback.isCanceled):
                for feature in lines.getFeatures():
                    checkpoint()
                    geometry = QgsGeometry(feature.geometry())
                    if geometry.isEmpty() or geometry.length() <= 0:
                        continue
                    if lines.sourceCrs() != crs:
                        geometry.transform(transform)
                    parts = geometry.asMultiPolyline() if geometry.isMultipart() else [geometry.asPolyline()]
                    vertices = []
                    for part in parts:
                        points = [(point.x(), point.y()) for point in part]
                        if not points:
                            continue
                        if vertices and vertices[-1] != points[0]:
                            break
                        vertices.extend(points[1:] if vertices else points)
                    else:
                        if len(vertices) >= 2 and any(v != vertices[0] for v in vertices[1:]):
                            swath_polyline_raster(dem.source(), vertices, width, step, target)
                            return {"OUTPUT_CSV": target}
        except (ValueError, RuntimeError, MemoryError, OSError, QgsCsException) as error:
            raise QgsProcessingException(ui(str(error))) from error
        raise QgsProcessingException(ui("No valid connected profile line was found"))
