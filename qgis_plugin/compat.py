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


def can_cancel():
    flags = getattr(core.QgsTask, "Flag", None)
    return flags.CanCancel if hasattr(flags, "CanCancel") else core.QgsTask.CanCancel
