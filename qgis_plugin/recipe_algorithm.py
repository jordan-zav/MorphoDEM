"""Execute the same portable recipes used by the dock, CLI and Python API."""
from .ui_labels import ui
from qgis.core import (
    QgsProcessingAlgorithm, QgsProcessingException, QgsProcessingOutputFile,
    QgsProcessingParameterFile, QgsProcessingParameterFolderDestination,
    QgsProcessingParameterRasterLayer,
)

from .suite_imports import ensure_suite_importable


class MDEMRecipeAlgorithm(QgsProcessingAlgorithm):
    def name(self):
        return "run_recipe"

    def displayName(self):
        return "Run portable recipe"

    def group(self):
        return ui("Batch, recipes and benchmarks")

    def groupId(self):
        return "batch_tools"

    def shortHelpString(self):
        from .suite_imports import processing_help

        return processing_help(self)

    def helpUrl(self):
        from .suite_imports import processing_help

        return processing_help(self, url=True)

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterRasterLayer("INPUT_DEM", "Input DEM"))
        self.addParameter(QgsProcessingParameterFile("RECIPE", "MorphoDEM JSON recipe", extension="json"))
        self.addParameter(QgsProcessingParameterFolderDestination("OUT_DIR", "New output folder"))
        self.addOutput(QgsProcessingOutputFile("MANIFEST", "Recipe execution manifest"))

    def processAlgorithm(self, parameters, context, feedback):
        layer = self.parameterAsRasterLayer(parameters, "INPUT_DEM", context)
        if layer is None:
            raise QgsProcessingException("Input DEM is required")
        ensure_suite_importable()
        from pymorphodem.recipes import execute_recipe
        try:
            outputs, manifest = execute_recipe(
                self.parameterAsFile(parameters, "RECIPE", context), dem_path=layer.source(),
                out_dir=self.parameterAsString(parameters, "OUT_DIR", context),
                cancelled=feedback.isCanceled, progress=feedback.setProgress,
            )
        except Exception as error:
            raise QgsProcessingException(str(error)) from error
        feedback.pushInfo(f"Completed products: {len(outputs)}; manifest: {manifest}")
        return {"OUT_DIR": self.parameterAsString(parameters, "OUT_DIR", context), "MANIFEST": str(manifest)}

    def createInstance(self):
        return MDEMRecipeAlgorithm()
