"""Named Processing algorithms for every shared method; no numerical duplication."""
from .mdem_suite_compute_algorithm import MDEMSuiteComputeAlgorithm
from .relief_parameters import RELIEF_FIELDS


class MDEMMethodAlgorithm(MDEMSuiteComputeAlgorithm):
    def __init__(self, method):
        super().__init__()
        self.method_id = method

    def name(self):
        return "terrain_" + self.method_id

    def displayName(self):
        from pymorphodem.methods import RELIEF_LABELS
        if self.method_id in RELIEF_LABELS:
            return RELIEF_LABELS[self.method_id]
        return self.method_id.replace("rrim", "RRIM").replace("tpi", "TPI").replace("tri", "TRI").replace("_", " ")

    def groupId(self):
        if self.method_id.startswith("rrim_"):
            return "rrim_experimental"
        if self.method_id.startswith("geomorphon"):
            return "terrain_forms"
        from pymorphodem.methods import HYDROLOGY_METHODS, RELIEF_METHODS
        if self.method_id in RELIEF_METHODS:
            return "microrelief"
        if self.method_id in HYDROLOGY_METHODS:
            return "hydrology_additional"
        return "geomorphometry"

    def group(self):
        return {"microrelief": "Relief visualization", "rrim_experimental": "RRIM (experimental)", "terrain_forms": "Terrain forms",
                "hydrology_additional": "Hydrology (additional)", "geomorphometry": "Geomorphometry"}[self.groupId()]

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
            if parameter.name() not in relevant:
                parameter.setFlags(parameter.flags() | QgsProcessingParameterDefinition.FlagAdvanced)

    def shortHelpString(self):
        text = "Compute " + self.displayName() + " from a single-band DEM. NoData is preserved; windows are in pixels. "
        if self.groupId() == "microrelief":
            from pymorphodem.methods import RELIEF_DESCRIPTIONS
            return text + RELIEF_DESCRIPTIONS[self.method_id]
        if self.groupId() == "rrim_experimental":
            text += "Experimental composition using DEM spacing for gradients and pixel windows for local statistics."
        elif self.groupId() == "hydrology_additional":
            text += "Global hydrology loads the full DEM even when a block size is supplied."
        else:
            text += "Use a projected CRS and matching horizontal/elevation units."
        if self.method_id == "sti_d8":
            text += " Use a projected CRS and elevations in metres."
        elif self.method_id == "hand":
            text += " Height above the first downstream stream cell. Unconnected cells are NoData."
        elif self.method_id == "stream_order_strahler":
            text += " Headwaters have order one. Valid non-stream cells are zero."
        elif self.method_id == "mstp":
            text += " Selects the signed DEV of greatest magnitude across three odd windows."
        return text

    def selected_method(self, parameters, context):
        return self.method_id

    def createInstance(self):
        return MDEMMethodAlgorithm(self.method_id)
