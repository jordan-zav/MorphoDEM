"""Native raster renderers for Workbench outputs."""

import numpy as np
from qgis.PyQt.QtGui import QColor
from qgis.core import (
    QgsColorRampShader, QgsContrastEnhancement, QgsPalettedRasterRenderer, QgsRasterShader,
    QgsSingleBandGrayRenderer, QgsSingleBandPseudoColorRenderer,
)

from .compat import interpolated, stretch_to_minmax
from .ui_labels import ui
from pymorphodem.qml import (
    ANGLES, CATEGORICAL, _DYNAMIC_CLASSES, _class_entries, _continuous_style,
    _percentile_range, _ramp_items, _read_raster_values, _style_method,
)


def _percentiles(provider):
    """Linear-interpolated percentiles of a bounded, regular sample of band 1."""
    width, height = min(provider.xSize(), 128), min(provider.ySize(), 128)
    if width <= 0 or height <= 0:
        return 0.0, 0.0
    block = provider.block(1, provider.extent(), width, height)
    if not block.isValid():
        return 0.0, 0.0
    values = np.array([block.value(i) for i in range(width * height) if not block.isNoData(i)])
    return _percentile_range(values[np.isfinite(values)])


def _ramp(provider, low, high, colors):
    shader = QgsColorRampShader(low, high, None, interpolated())
    shader.setColorRampItemList([
        QgsColorRampShader.ColorRampItem(value, QColor(color), label)
        for value, label, color in _ramp_items(low, high, colors)
    ])
    raster_shader = QgsRasterShader(low, high)
    raster_shader.setRasterShaderFunction(shader)
    renderer = QgsSingleBandPseudoColorRenderer(provider, 1, raster_shader)
    renderer.setClassificationMin(low)
    renderer.setClassificationMax(high)
    return renderer


def apply_perceptual_style(layer, method):
    """Apply the method-specific renderer to a valid single-band raster layer."""
    if not layer.isValid() or layer.bandCount() != 1:
        return False
    try:
        method = _style_method(method)
    except ValueError:
        return False
    provider = layer.dataProvider()
    if method in CATEGORICAL or method in _DYNAMIC_CLASSES:
        values = ()
        if method in _DYNAMIC_CLASSES:
            values = _read_raster_values(layer.source(), all_classes=True, nodata=None)
        entries = [QgsPalettedRasterRenderer.Class(code, QColor(color), ui(label))
                   for code, label, color in _class_entries(method, values)]
        renderer = QgsPalettedRasterRenderer(provider, 1, entries)
    else:
        low, high = (0.0, 0.0) if method in ANGLES else _percentiles(provider)
        low, high, colors = _continuous_style(method, low, high)
        if colors is None:
            renderer = QgsSingleBandGrayRenderer(provider, 1)
            contrast = QgsContrastEnhancement(provider.dataType(1))
            contrast.setContrastEnhancementAlgorithm(stretch_to_minmax())
            contrast.setMinimumValue(low, False)
            contrast.setMaximumValue(high)
            renderer.setContrastEnhancement(contrast)
        else:
            renderer = _ramp(provider, low, high, colors)
    layer.setRenderer(renderer)
    layer.triggerRepaint()
    return True
