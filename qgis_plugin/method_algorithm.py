"""Named Processing algorithms for every shared method; no numerical duplication."""
from .ui_labels import ui
from .mdem_suite_compute_algorithm import MDEMSuiteComputeAlgorithm
from .relief_parameters import RELIEF_FIELDS


class MDEMMethodAlgorithm(MDEMSuiteComputeAlgorithm):
    def __init__(self, method):
        super().__init__()
        self.method_id = method

    def name(self):
        return "terrain_" + self.method_id

    def displayName(self):
        from pymorphodem.catalogue import method_label
        return ui(method_label(self.method_id))

    def groupId(self):
        from pymorphodem.catalogue import CATEGORY_OF
        return CATEGORY_OF[self.method_id]

    def group(self):
        from pymorphodem.catalogue import CATEGORY_LABELS
        return ui(CATEGORY_LABELS[self.groupId()])

    def initAlgorithm(self, config=None):
        super().initAlgorithm(config)
        self.removeParameter(self.METHOD)
        from qgis.core import QgsProcessingParameterDefinition
        from pymorphodem.methods import HYDROLOGY_METHODS, WINDOW_METHODS
        from pymorphodem.recipes import RELIEF_PARAMETERS
        relevant = {self.INPUT_DEM, self.OUTPUT}
        if self.method_id not in HYDROLOGY_METHODS | {"hillshade_pca"}:
            relevant.add(self.TILE_SIZE)
        if self.method_id in WINDOW_METHODS - {"local_dominance", "msrm"}:
            relevant.add(self.WINDOW)
        if self.method_id.endswith("multiscale"):
            relevant.add(self.SCALES)
        if self.method_id.startswith("rrim_anisotropic") or "structural" in self.method_id or self.method_id == "rrim_plus":
            relevant.add(self.AZIMUTH)
        if self.method_id.startswith("geomorphon"):
            relevant.update({self.FLATNESS, self.GEOMORPHON_SKIP})
        relevant.update(RELIEF_FIELDS[key][0] for key in RELIEF_PARAMETERS.get(self.method_id, {}))
        for parameter in self.parameterDefinitions():
            parameter.setDescription(ui(parameter.description()))
            if parameter.name() not in relevant:
                parameter.setFlags(parameter.flags() | QgsProcessingParameterDefinition.FlagAdvanced)

    def shortHelpString(self):
        from .suite_imports import processing_help

        if self.groupId() == "microrelief":  # Compatibility with earlier catalogues.
            from pymorphodem.methods import RELIEF_DESCRIPTIONS
            return RELIEF_DESCRIPTIONS[self.method_id]
        return processing_help(self)

    def helpUrl(self):
        from .suite_imports import processing_help

        return processing_help(self, url=True)

    def selected_method(self, parameters, context):
        return self.method_id

    def createInstance(self):
        return MDEMMethodAlgorithm(self.method_id)
