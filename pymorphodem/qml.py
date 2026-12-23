"""Serialize QGIS raster symbology without loading Qt or QGIS."""

from __future__ import annotations

from colorsys import hsv_to_rgb
from pathlib import Path
# This module constructs XML and never parses input XML.
from xml.etree.ElementTree import Element, SubElement, indent, tostring  # nosec B405

import numpy as np

from .methods import METHODS

__all__ = ["render_qml_xml", "write_qml_style"]

DIVERGING = frozenset({
    "slrm", "lrm_hesse", "msrm", "tpi", "dev", "mstp", "local_dominance", "openness_difference",
    "convergence_index", "diurnal_anisotropic_heat", "curvature_profile", "curvature_plan",
    "curvature_tangential", "curvature_mean", "curvature_gaussian", "difference_curvature", "rotor",
    "maximal_curvature", "minimal_curvature", "wind_exposition", "northness", "eastness",
})
ANGLES = {"aspect": 360, "structural_orientation": 180}
GRAY = frozenset({
    "hillshade", "multidirectional_hillshade", "mdow_hillshade", "hillshade_pca", "cast_shadow",
    "sky_illumination", "sky_view_factor", "anisotropic_svf", "vat", "positive_openness", "negative_openness",
})
GEOMORPHON_LABELS = ("Flat", "Peak", "Ridge", "Shoulder", "Spur", "Slope", "Hollow", "Footslope", "Valley", "Pit")
TPI_LABELS = (
    "Canyons / deeply incised streams", "Midslope drainages / shallow valleys", "Upland drainages / headwaters",
    "U-shaped valleys", "Plains", "Open slopes", "Upper slopes / mesas", "Local ridges / hills in valleys",
    "Midslope ridges / small hills", "Mountain tops / high ridges",
)
TPI_COLORS = ("#313695", "#4575b4", "#74add1", "#abd9e9", "#e6e6c8", "#fee090",
              "#fdae61", "#f46d43", "#d73027", "#a50026")
CATEGORICAL = {
    "geomorphons": (1, GEOMORPHON_LABELS,
                    ("#cccccc", "#a50026", "#d73027", "#f46d43", "#fdae61", "#ffffbf",
                     "#abd9e9", "#74add1", "#4575b4", "#313695")),
    "tpi_landforms": (1, TPI_LABELS, TPI_COLORS),
    "iwahashi_pike": (1, tuple(str(code) for code in range(1, 13)),
                     ("#662506", "#993404", "#cc4c02", "#ec7014", "#005a32", "#238443",
                      "#41ab5d", "#78c679", "#084081", "#0868ac", "#43a2ca", "#a8ddb5")),
    "geomorphon_legacy": (0, ("Flat", "Pit", "Peak", "Saddle", "Ridge", "Valley",
                             "Upper slope", "Lower slope", "Slope"),
                          ("#cccccc", "#313695", "#a50026", "#d9ef8b", "#d73027",
                           "#4575b4", "#fdae61", "#74add1", "#ffffbf")),
    "flow_direction_d8": (0, ("Outlet or sink", "N", "NE", "E", "SE", "S", "SW", "W", "NW"),
                          ("#bdbdbd", "#1b9e77", "#66a61e", "#a6761d", "#d95f02", "#e7298a",
                           "#7570b3", "#386cb0", "#1f6671")),
    "stream_order_strahler": (1, tuple(str(code) for code in range(1, 13)),
                              ("#edf8fb", "#d7eef4", "#bfe1ee", "#9ecae1", "#80b9d9", "#66a6ce",
                               "#4c92c3", "#3580b9", "#226bad", "#175596", "#0e427f", "#08306b")),
}
SEQUENTIAL_COLORS = ("#440154", "#3b528b", "#21918c", "#5ec962", "#fde725")
CYCLIC_COLORS = ("#3f518d", "#688fc1", "#b9e0d9", "#f5e9a9", "#c96661", "#874472", "#3f518d")


DIVERGING_COLORS = ("#2166ac", "#f7f7f7", "#b55437")
_STYLE_ALIASES = {
    "geomorphon_los": "geomorphons",
    "geomorphons_los": "geomorphons",
    "geomorphons_legacy": "geomorphon_legacy",
    "drainage_basins": "drainage_basins_d8",
    "stream_order": "stream_order_strahler",
    "structural_strike": "structural_orientation",
}
_DYNAMIC_CLASSES = {"drainage_basins_d8", "stream_order_strahler"}
_SAMPLE_SIZE = 128


def _style_method(method_id):
    method = _STYLE_ALIASES.get(method_id, method_id)
    if method not in METHODS and method not in CATEGORICAL:
        raise ValueError(f"No single-band raster style for {method_id!r}")
    return method


def _valid_values(data, nodata):
    values = np.ma.asarray(data).compressed()
    valid = np.isfinite(values)
    if nodata is not None:
        valid &= values != nodata
    return values[valid]


def _sample_array(data, nodata):
    array = np.ma.asarray(data)
    if array.ndim == 1:
        indices = _sample_indices(len(array))
        return _valid_values(array[indices], nodata)
    if array.ndim != 2:
        raise ValueError("Style data must be a one- or two-dimensional single-band array")
    rows, cols = map(_sample_indices, array.shape)
    return _valid_values(array[np.ix_(rows, cols)], nodata)


def _sample_indices(length):
    count = min(length, _SAMPLE_SIZE)
    return ((np.arange(count) + 0.5) * (length / max(count, 1))).astype(np.intp)


def _read_raster_values(raster_path, *, all_classes, nodata):
    from .core.execution import checkpoint
    from .core.raster_backend import get_backend

    with get_backend().open(raster_path) as raster:
        if raster.count != 1:
            raise ValueError("QML export requires a single-band raster")
        if not all_classes:
            shape = min(raster.height, _SAMPLE_SIZE), min(raster.width, _SAMPLE_SIZE)
            return _valid_values(raster.read(1, out_shape=shape, masked=True), nodata)
        values = set()
        for _, window in raster.block_windows(1):
            checkpoint()
            block = raster.read(1, window=window, masked=True)
            values.update(np.unique(_valid_values(block, nodata)).tolist())
        return np.array(sorted(values))


def _percentile_range(values):
    if len(values):
        return tuple(float(value) for value in np.percentile(values, [2, 98]))
    return 0.0, 0.0


def _continuous_style(method, low, high):
    if method in ANGLES:
        return 0.0, float(ANGLES[method]), CYCLIC_COLORS
    if method in DIVERGING:
        # Wind exposure is a ratio with neutral shelter/exposure at one.
        center = 1.0 if method == "wind_exposition" else 0.0
        bound = max(abs(low - center), abs(high - center)) or 1.0
        return center - bound, center + bound, DIVERGING_COLORS
    if low == high:
        if low == 0.0:
            low, high = 0.0, 1.0
        else:
            delta = max(abs(low) * 0.01, 0.5)
            low, high = low - delta, high + delta
    return low, high, None if method in GRAY else SEQUENTIAL_COLORS


def _basin_color(code):
    rgb = hsv_to_rgb((code * 0.618033988749895) % 1.0, 0.63, 0.82)
    return "#" + "".join(f"{round(channel * 255):02x}" for channel in rgb)


def _class_entries(method, values=()):
    if method == "drainage_basins_d8":
        return [(int(code), str(int(code)), _basin_color(int(code)))
                for code in values if code > 0 and code == int(code)]
    first, labels, colors = CATEGORICAL[method]
    entries = [(code, label, color) for code, (label, color)
               in enumerate(zip(labels, colors), start=first)]
    if method == "stream_order_strahler":
        entries.extend((int(code), str(int(code)), colors[-1])
                       for code in values if code > len(colors) and code == int(code))
    return entries


def _ramp_items(low, high, colors):
    for index, color in enumerate(colors):
        fraction = index / (len(colors) - 1)
        value = low * (1 - fraction) + high * fraction
        yield value, f"{value:.4g}", color


def render_qml_xml(method_id, *, data=None, raster_path=None, title=None, nodata=None) -> str:
    """Return QGIS 3/4 symbology for a single-band terrain product.

    Pass an array (including a masked array) or a raster path. Continuous
    ranges use finite values from a regular sample of up to 128 by 128 cells.
    Drainage basins and stream order inspect all classes. A raster path uses
    the installed Rasterio or GDAL backend. Fixed styles need neither source.
    """
    method = _style_method(method_id)
    if data is not None and raster_path is not None:
        raise ValueError("Pass data or raster_path, not both")
    dynamic = method in _DYNAMIC_CLASSES
    values = np.empty(0)
    if dynamic or (method not in CATEGORICAL and method not in ANGLES):
        if raster_path is not None:
            values = _read_raster_values(raster_path, all_classes=dynamic, nodata=nodata)
        elif data is not None:
            values = (np.unique(_valid_values(data, nodata)) if dynamic else _sample_array(data, nodata))

    qgis = Element("qgis", version="3.28.0", styleCategories="Symbology")
    if title is not None:
        qgis.set("title", str(title))
    pipe = SubElement(qgis, "pipe")
    renderer = SubElement(pipe, "rasterrenderer", opacity="1", alphaBand="-1")
    if dynamic or method in CATEGORICAL:
        renderer.attrib.update(type="paletted", band="1")
        palette = SubElement(renderer, "colorPalette")
        for code, label, color in _class_entries(method, values):
            SubElement(palette, "paletteEntry", value=str(code), label=label, color=color, alpha="255")
    else:
        low, high, colors = _continuous_style(method, *_percentile_range(values))
        if colors is None:
            renderer.attrib.update(type="singlebandgray", grayBand="1", gradient="BlackToWhite")
            contrast = SubElement(renderer, "contrastEnhancement")
            SubElement(contrast, "minValue").text = str(low)
            SubElement(contrast, "maxValue").text = str(high)
            SubElement(contrast, "algorithm").text = "StretchToMinimumMaximum"
        else:
            renderer.attrib.update(type="singlebandpseudocolor", band="1",
                                   classificationMin=str(low), classificationMax=str(high))
            shader = SubElement(renderer, "rastershader")
            ramp = SubElement(shader, "colorrampshader", colorRampType="INTERPOLATED",
                              clip="0", classificationMode="1",
                              minimumValue=str(low), maximumValue=str(high))
            for value, label, color in _ramp_items(low, high, colors):
                SubElement(ramp, "item", value=str(value), label=label, color=color, alpha="255")
    indent(qgis)
    return "<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>\n" + tostring(qgis, encoding="unicode") + "\n"


def qml_sidecar_path(raster_path) -> Path:
    """Return the default QGIS style filename beside a raster."""
    return Path(raster_path).with_suffix(".qml")


def write_qml_style(method_id, output_path, *, data=None, raster_path=None, title=None, nodata=None) -> Path:
    """Write a QML sidecar and return its path.

    The output may be a QML filename or a raster filename. Pass raster_path
    to sample an existing GeoTIFF, or data to set the range from an array.
    """
    target = qml_sidecar_path(output_path)
    xml = render_qml_xml(method_id, data=data, raster_path=raster_path, title=title, nodata=nodata)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(xml, encoding="utf-8")
    return target
