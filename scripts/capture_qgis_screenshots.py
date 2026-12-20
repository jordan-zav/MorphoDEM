"""Capture native QGIS widgets using the Python launcher of QGIS 3.44."""

import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]


def capture(app, args, dem):
    from qgis.core import (
        QgsApplication,
        QgsProject,
        QgsRasterLayer,
        QgsRasterShader,
        QgsColorRampShader,
        QgsSingleBandPseudoColorRenderer,
        QgsRectangle,
    )
    from qgis.gui import QgsMapCanvas, QgsProcessingToolboxTreeView
    from qgis.PyQt.QtCore import Qt, QModelIndex
    from qgis.PyQt.QtGui import QColor
    from qgis.PyQt.QtWidgets import QMainWindow, QSplitter, QTextBrowser
    from qgis.PyQt.QtTest import QTest

    sys.path.insert(0, str(ROOT))
    sys.path.append(str(Path(app.prefixPath()) / "python/plugins"))
    from processing.core.Processing import Processing

    Processing.initialize()
    from processing.gui.AlgorithmDialog import AlgorithmDialog
    from qgis_plugin.compat import interpolated
    from qgis_plugin import classFactory
    from qgis_plugin.workbench import MorphoDEMDock
    from pymorphodem.catalogue import CATEGORY_OF

    es = args.locale.startswith("es")
    project = QgsProject.instance()
    window = QMainWindow()
    canvas = QgsMapCanvas()
    window.setCentralWidget(canvas)
    layers = []

    class Interface:
        def mainWindow(self):
            return window

        def activeLayer(self):
            return None

        def addRasterLayer(self, path, name):
            layer = QgsRasterLayer(str(Path(path).resolve()), name)
            if not layer.isValid():
                raise ValueError(path)
            project.addMapLayer(layer)
            layers.append(layer)
            return layer

    def save(widget, view):
        QTest.qWait(200)
        path = args.output / ("qgis_" + view + ("_es" if es else "") + ".png")
        shot = widget.grab()
        if not shot.save(str(path)):
            raise OSError(path)
        print(path.name, shot.width(), shot.height())

    iface = Interface()
    plugin = classFactory(iface)
    plugin.initProcessing()
    dock = MorphoDEMDock(iface)
    window.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, dock)
    window.resize(1780, 990)
    window.show()
    window.resizeDocks([dock], [630], Qt.Orientation.Horizontal)
    save(dock, "workbench_empty")
    source = iface.addRasterLayer(dem, "Newark · USGS 3DEP")
    project.setCrs(source.crs())
    canvas.setDestinationCrs(source.crs())
    dock.layer_combo.setLayer(source)
    dock.output_dir.setText("out")
    for method in ("multidirectional_hillshade", "slrm"):
        dock.category.setCurrentIndex(dock.category.findData(CATEGORY_OF[method]))
        dock.method.setCurrentIndex(dock.method.findData(method))
        assert dock.method.currentData() == method
        dock.window.setValue(31)
        dock.add_product()
    dock.run_products()
    deadline = time.monotonic() + 180
    while dock.task is not None and time.monotonic() < deadline:
        QTest.qWait(30)
    log = dock.log.toPlainText()
    print(log)
    assert len(layers) == 3 and dock.task is None and dock.progress.value() == 100
    assert ":\\" not in log and ":/" not in log
    _, shade, relief = layers
    for layer, stops, opacity in (
        (shade, [(155, "#181818"), (178, "#aaaaaa"), (180.4, "#ffffff")], 1),
        (
            relief,
            [
                (-0.55, "#15455c"),
                (-0.16, "#74acac"),
                (0, "#f3eed8"),
                (0.18, "#e2ad63"),
                (0.55, "#aa4721"),
            ],
            0.64,
        ),
    ):
        ramp = QgsColorRampShader()
        ramp.setColorRampType(interpolated())
        ramp.setColorRampItemList(
            [QgsColorRampShader.ColorRampItem(v, QColor(c)) for v, c in stops]
        )
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(ramp)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        renderer.setOpacity(opacity)
        layer.setRenderer(renderer)
    canvas.setLayers([relief, shade])
    center = source.extent().center()
    x, y = center.x(), center.y()
    canvas.setExtent(QgsRectangle(x - 530, y - 480, x + 445, y + 365))
    canvas.refresh()
    QTest.qWait(300)
    canvas.waitWhileRendering()
    save(window, "workbench_results")
    canvas.setLayers([])
    project.removeMapLayers([shade.id(), relief.id()])
    registry = QgsApplication.processingRegistry()
    tree = QgsProcessingToolboxTreeView(registry=registry)
    tree.setHeaderHidden(True)
    tree.resize(465, 395)
    tree.show()
    model = tree.model()

    def children(parent):
        return [model.index(i, 0, parent) for i in range(model.rowCount(parent))]

    provider = next(i for i in children(QModelIndex()) if i.data() == "MorphoDEM")
    tree.setRootIndex(provider.parent())
    for i in children(provider.parent()):
        tree.setRowHidden(i.row(), i.parent(), i != provider)
    tree.expand(provider)
    from qgis_plugin.ui_labels import ui

    expanded = {ui("Landforms"), ui("Slope and aspect")}
    for group in children(provider):
        if group.data() in expanded:
            tree.expand(group)
    assert sum(tree.isExpanded(g) for g in children(provider)) == 2
    save(tree, "processing_toolbox")
    algorithm = registry.algorithmById(
        plugin.provider.id() + ":terrain_geomorphons"
    ).create()
    dialog = AlgorithmDialog(algorithm)
    dialog.resize(1440, 635)
    # The stock Processing form leaves this heading untranslated in 3.44.12.
    if es:
        from qgis.PyQt.QtWidgets import QGroupBox

        for group in dialog.findChildren(QGroupBox):
            if group.title() == "Advanced Parameters":
                group.setTitle("Parámetros avanzados")
    dialog.show()
    for split in dialog.findChildren(QSplitter):
        if split.orientation() == Qt.Orientation.Horizontal:
            split.setSizes([620, 880])
    QTest.qWait(250)
    help_pane = next(b for b in dialog.findChildren(QTextBrowser) if b.isVisible())
    help_text = help_pane.toPlainText()
    assert help_pane.verticalScrollBar().maximum() == 0
    for token in (
        "Fórmula" if es else "Formula",
        "Parámetros" if es else "Parameters",
        "10.1016/j.geomorph.2012.11.005",
        "GRASS 8.6 Documentation",
    ):
        assert token in help_text, token
    save(dialog, "geomorphons_dialog")
    dialog.close()
    tree.close()
    window.close()
    canvas.setLayers([])
    project.clear()
    plugin.unload()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", type=Path, required=True)
    parser.add_argument("--dem", type=Path, required=True)
    parser.add_argument("--locale", choices=["en_US", "es_ES"], required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/images")
    args = parser.parse_args()
    args.session = args.session.resolve()
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    args.session.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=args.locale, dir=args.session))
    profile = work / "profile"
    profile.mkdir()
    os.environ.update(
        QT_QPA_PLATFORM="offscreen",
        QGIS_CUSTOM_CONFIG_PATH=str(profile),
        TEMP=str(work),
        TMP=str(work),
    )
    shutil.copyfile(args.dem, work / "input.tif")
    os.chdir(work)
    from osgeo import gdal
    from qgis.core import QgsApplication, QgsSettings, Qgis
    from qgis.PyQt.QtCore import QLocale, QTranslator, QT_VERSION_STR
    from qgis.PyQt.QtGui import QFont

    app = QgsApplication([], True, str(profile))
    app.initQgis()
    assert Path(app.qgisSettingsDirPath()).resolve().is_relative_to(profile)
    settings = QgsSettings()
    settings.setValue("locale/overrideFlag", True)
    settings.setValue("locale/userLocale", args.locale)
    QLocale.setDefault(QLocale(args.locale))

    translator = QTranslator()
    qt = QTranslator()
    if args.locale == "es_ES":
        if not translator.load("qgis_es", app.i18nPath()):
            raise RuntimeError("Missing QGIS Spanish translation")
        translations = Path(app.prefixPath()).parent / f"Qt{QT_VERSION_STR[0]}/translations"
        if not qt.load("qtbase_es", str(translations)):
            raise RuntimeError("Missing Qt Spanish translation")
        app.installTranslator(qt)
        app.installTranslator(translator)
    print(Qgis.QGIS_VERSION, app.locale())
    assert app.locale()[:2] == args.locale[:2]
    from qgis.PyQt.QtGui import QFontDatabase

    for name in ("segoeui.ttf", "segoeuib.ttf", "seguisym.ttf"):
        QFontDatabase.addApplicationFont(
            str(Path(os.environ["WINDIR"]) / "Fonts" / name)
        )
    app.setFont(QFont("Segoe UI", 10))
    app.setStyle("Fusion")
    gdal.UseExceptions()
    src = gdal.Open("input.tif")
    print(src.GetSpatialRef().GetName())
    if src.GetSpatialRef().GetAuthorityCode(None) != "4326":
        raise ValueError("Expected the geographic Newark 3DEP extract")
    dem = work / "Newark.tif"
    dst = gdal.Warp(
        str(dem),
        src,
        dstSRS="EPSG:32617",
        xRes=1,
        yRes=1,
        resampleAlg="bilinear",
        dstNodata=-9999,
    )
    print(dst.RasterXSize, dst.RasterYSize)
    dst = src = None
    capture(app, args, dem)
    app.processEvents()
    app.exitQgis()


if __name__ == "__main__":
    main()
