"""Enum locations shared by QGIS 3.28+ and QGIS 4."""

from qgis import core


def _enum(name, legacy):
    return getattr(getattr(core, "Qgis", None), name, legacy)


NumberType = _enum("ProcessingNumberParameterType", core.QgsProcessingParameterNumber)


def folder_behavior():
    return _enum("ProcessingFileParameterBehavior", core.QgsProcessingParameterFile).Folder


def advanced_flag():
    flags = getattr(core.Qgis, "ProcessingParameterFlag", None)
    return flags.Advanced if flags else core.QgsProcessingParameterDefinition.FlagAdvanced


def raster_filter():
    return _enum("LayerFilter", core.QgsMapLayerProxyModel).RasterLayer


def interpolated():
    methods = getattr(core.Qgis, "ShaderInterpolationMethod", None)
    return methods.Linear if methods else core.QgsColorRampShader.Interpolated


def stretch_to_minmax():
    algorithms = getattr(core.QgsContrastEnhancement, "ContrastEnhancementAlgorithm", None)
    return algorithms.StretchToMinimumMaximum if algorithms else core.QgsContrastEnhancement.StretchToMinimumMaximum


def distance_meters():
    units = getattr(core.Qgis, "DistanceUnit", None)
    return units.Meters if units else core.QgsUnitTypes.DistanceMeters


def vector_line_type():
    return _enum("ProcessingSourceType", core.QgsProcessing).VectorLine if hasattr(
        core.Qgis, "ProcessingSourceType") else core.QgsProcessing.TypeVectorLine


def can_cancel():
    flags = getattr(core.QgsTask, "Flag", None)
    return flags.CanCancel if hasattr(flags, "CanCancel") else core.QgsTask.CanCancel
