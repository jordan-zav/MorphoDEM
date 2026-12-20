"""Exercise the distributable ZIP in a real QGIS Python runtime, offscreen.

Run with QGIS's python-qgis launcher through DEVRESOURCES_RUN.cmd. This uses
an isolated profile and does not install a plugin in the user's QGIS profile.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import zipfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["MORPHODEM_RASTER_BACKEND"] = "gdal"
os.environ.setdefault("MPLBACKEND", "Agg")


def exercise(app):
    from osgeo import gdal, osr
    import numpy as np
    import configparser
    from qgis.core import QgsApplication, QgsProject, QgsRasterLayer, QgsProcessingContext, QgsProcessingFeedback, Qgis
    from qgis.PyQt.QtGui import QIcon, QPixmap
    from qgis.PyQt.QtWidgets import QMainWindow, QWidget
    from qgis.PyQt.QtCore import Qt

    repo = Path(__file__).resolve().parents[1]
    root = Path(os.environ["DEVRESOURCES_SESSION"]) / "qgis_runtime"
    root.mkdir(exist_ok=True)
    spec = importlib.util.spec_from_file_location("mdem_builder", repo / "scripts/build_qgis_plugin.py")
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    supplied_bundle = os.environ.get("MORPHODEM_VALIDATION_BUNDLE")
    bundle = Path(supplied_bundle).resolve() if supplied_bundle else builder.build_plugin(repo, root)
    with zipfile.ZipFile(bundle) as archive:
        archive.extractall(root / "plugins")
    metadata = configparser.ConfigParser()
    metadata.read(root / "plugins/morphodem/metadata.txt", encoding="utf-8")
    assert metadata["general"]["name"] == "MorphoDEM Workbench"
    sys.path.insert(0, str(root / "plugins"))
    # Processing ships with QGIS but is outside the default Python module path.
    sys.path.append(str(Path(QgsApplication.prefixPath()) / "python/plugins"))
    from processing.core.Processing import Processing
    import processing
    Processing.initialize()
    from morphodem import classFactory
    plugin = classFactory(None)
    plugin.initProcessing()
    provider = plugin.provider
    provider_id = provider.id()
    assert provider_id == "morphodem_rrim_suite"
    assert provider.name() == provider.longName() == "MorphoDEM"
    assert not provider.icon().pixmap(32, 32).isNull()
    algorithm_ids = [a.id() for a in provider.algorithms()]
    assert len(algorithm_ids) == len(set(algorithm_ids)) == 64, algorithm_ids

    from pymorphodem.api import compute_rrim_array
    from pymorphodem.methods import METHODS
    assert len(METHODS) == 53
    assert {a for a in algorithm_ids if a.startswith(provider_id + ":terrain_")} == {
        provider_id + ":terrain_" + method for method in METHODS
    }
    icon_path = str(root / "plugins" / "morphodem" / "icon.png")
    bundle_icon = QIcon(icon_path)
    assert not bundle_icon.isNull() and not bundle_icon.pixmap(32, 32).isNull()
    icon_pixels = QPixmap(icon_path)
    assert (icon_pixels.width(), icon_pixels.height()) == (256, 256)
    from pymorphodem import __version__
    from pymorphodem.core.io import read_dem
    assert metadata["general"]["version"] == __version__
    from pymorphodem.validation import inspect_dem
    from morphodem.workbench import validate_recipe, ProductTask
    y, x = np.mgrid[:25, :27]
    dem = (100 + .1 * x * x + 4 * np.cos(y / 4) + .3 * y).astype(np.float32)
    dem[3, 3] = np.nan
    inputs = root / "inputs"; inputs.mkdir(exist_ok=True)
    source = inputs / "synthetic_dem.tif"
    crs = osr.SpatialReference(); crs.ImportFromEPSG(32718)
    ds = gdal.GetDriverByName("GTiff").Create(str(source), 27, 25, 1, gdal.GDT_Float32)
    ds.SetProjection(crs.ExportToWkt()); ds.SetGeoTransform((400000, 3, 0, 8600000, 0, -2))
    ds.GetRasterBand(1).SetNoDataValue(-9999)
    ds.GetRasterBand(1).WriteArray(np.where(np.isnan(dem), -9999, dem))
    ds = None
    info = inspect_dem(source)
    assert info["cell_size_m"] == [2, 3]
    parameters = dict(window=5, scales=[3, 5], azimuth_deg="0,45", tile_size=7,
                      flatness_deg=1., geomorphon_skip=0, directional_weight=.5,
                      anisotropy_weight=.35, roughness_weight=.25, structural_weight=.15)
    relief_args = {
        "local_dominance": (dict(MIN_RADIUS=2, MAX_RADIUS=8, DIRECTIONS=8),
                            dict(min_radius=2, max_radius=8, directions=8)),
        "anisotropic_svf": (dict(RELIEF_AZIMUTH=30, DIRECTIONS=8),
                            dict(azimuth_deg=30, directions=8)),
        "hillshade_pca": (dict(DIRECTIONS=8, ALTITUDE=35, Z_FACTOR=1.5),
                         dict(directions=8, altitude_deg=35, z_factor=1.5)),
        "msrm": (dict(MSRM_SCALES="3,7,11"), dict(scales=[3, 7, 11])),
        "mstp": (dict(MSRM_SCALES="3,7,11"), dict(scales=[3, 7, 11])),
        "hand": (dict(STREAM_THRESHOLD=12), dict(stream_threshold=12)),
        "stream_order_strahler": (dict(STREAM_THRESHOLD=12), dict(stream_threshold=12)),
        "vat": (dict(RELIEF_AZIMUTH=30, DIRECTIONS=8, ALTITUDE=35, Z_FACTOR=1.5),
                dict(azimuth_deg=30, directions=8, altitude_deg=35, z_factor=1.5)),
    }
    comparisons = []
    for method in METHODS:
        output = root / (method + ".tif")
        context, feedback = QgsProcessingContext(), QgsProcessingFeedback()
        args = dict(INPUT_DEM=str(source), OUTPUT=str(output), WINDOW=5, SCALES="3,5", AZIMUTH=45.,
                    TILE_SIZE=7, FLATNESS=1., GEOMORPHON_SKIP=0,
                    DIRECTIONAL_WEIGHT=.5, ANISOTROPY_WEIGHT=.35, ROUGHNESS_WEIGHT=.25, STRUCTURAL_WEIGHT=.15)
        processing_options, array_options = relief_args.get(method, ({}, {}))
        args.update(processing_options)
        processing.run(provider.id() + ":terrain_" + method, args, context=context, feedback=feedback)
        actual, profile = read_dem(output)
        expected_options = {k: v for k, v in parameters.items() if k != "tile_size"}
        expected_options.update(azimuth_deg=45.)
        expected_options.update(array_options)
        expected, _, _ = compute_rrim_array(dem, method=method, cell_size=(2, 3), **expected_options)
        assert np.isfinite(actual).any(), method
        np.testing.assert_allclose(actual, expected, atol=2e-5, rtol=2e-5, equal_nan=True)
        assert profile["crs"].to_epsg() == 32718
        assert np.isnan(actual[3, 3])
        comparisons.append(method)
        print("PASS Processing:", method, flush=True)

    # Batch formerly discarded these GUI parameters; verify the actual sidecar.
    processing.run(provider.id() + ":mdem_suite_compute_batch", dict(
        DEM_DIR=str(inputs), OUT_DIR=str(root / "batch"), METHOD=METHODS.index("geomorphons"),
        WINDOW=7, SCALES="3,5", TILE_SIZE=7, FLATNESS=2.5, GEOMORPHON_SKIP=1,
    ))
    batch_meta = json.loads((root / "batch/synthetic_dem.tif.meta.json").read_text())
    assert batch_meta["parameters"]["tile_size"] == 7, batch_meta
    assert batch_meta["parameters"]["flatness_deg"] == 2.5, batch_meta

    suite_vat = root / "suite_vat.tif"
    processing.run(provider.id() + ":mdem_suite_compute", dict(
        INPUT_DEM=str(source), OUTPUT=str(suite_vat), METHOD=METHODS.index("vat"),
        WINDOW=5, TILE_SIZE=7, **relief_args["vat"][0],
    ))
    processing.run(provider.id() + ":mdem_suite_compute_batch", dict(
        DEM_DIR=str(inputs), OUT_DIR=str(root / "batch_msrm"), METHOD=METHODS.index("msrm"),
        TILE_SIZE=7, **relief_args["msrm"][0],
    ))
    np.testing.assert_array_equal(read_dem(suite_vat)[0], read_dem(root / "vat.tif")[0])
    np.testing.assert_array_equal(read_dem(root / "batch_msrm/synthetic_dem.tif")[0],
                                  read_dem(root / "msrm.tif")[0])

    for name, outputs in (
        ("mdem_curvature", ["OUT_PROFILE", "OUT_PLAN", "OUT_MEAN"]),
        ("mdem_tpi_twi", ["OUT_TPI_SMALL", "OUT_TPI_LARGE", "OUT_WETNESS"]),
        ("mdem_geomorphons", ["OUTPUT_CLASS", "OUTPUT_CONF"]),
        ("mdem_geomorphons_los", ["OUTPUT_CLASS", "OUTPUT_TERNARY"]),
    ):
        algorithm = next((a for a in provider.algorithms() if a.name() == name), None)
        if algorithm is None:
            raise AssertionError(f"Missing block {name}")
        args = dict(INPUT_DEM=str(source), **{key: str(root / f"{name}_{key}.tif") for key in outputs})
        processing.run(algorithm.id(), args)

    processing.run(provider.id() + ":mdem_suite_compute", dict(
        INPUT_DEM=str(source), METHOD=METHODS.index("tri_riley"),
        OUTPUT=str(root / "suite_tri.tif"), WINDOW=3, TILE_SIZE=7,
    ))
    classic = processing.run(provider.id() + ":rrim_generator", dict(
        INPUT_RASTER=str(source), AUTO_NORMALIZE=False,
        OUT_SLOPE=str(root / "classic_slope.tif"), OUT_DIFF=str(root / "classic_openness.tif"),
    ))
    rgb = root / "classic_rgb.tif"
    processing.run(provider.id() + ":rrim_rgb_composer", dict(
        INPUT_SLOPE=classic["OUT_SLOPE"], INPUT_DO=classic["OUT_DIFF"], OUTPUT=str(rgb),
    ))
    ds = gdal.Open(str(rgb)); assert ds.RasterCount >= 3; ds = None
    from qgis_classic_checks import run as check_classic
    classic_checks = check_classic(root, provider_id, source)
    real_dem_checks = None
    public_dem_path = os.environ.get("MORPHODEM_VALIDATION_DEM")
    if public_dem_path:
        from qgis_classic_checks import public_dem
        real_dem_checks = public_dem(root, provider_id, public_dem_path)
    processing.run(provider.id() + ":mdem_suite_benchmark", dict(
        OUT_DIR=str(root / "benchmark"), SIZE=32, REPEATS=1, WINDOW=3, SCALES="3,5",
    ))
    processing.run(provider.id() + ":mdem_suite_benchmark_batch", dict(
        DEM_DIR=str(inputs), OUT_DIR=str(root / "benchmark_batch"), REPEATS=1, WINDOW=3, SCALES="3,5",
    ))

    # Invalid recipes fail before any files are created.
    product = dict(method="slope", parameters=parameters)
    assert validate_recipe(dict(format="morphodem-workbench", version=1, products=[product]))
    try:
        validate_recipe(dict(format="morphodem-workbench", version=1, products=[dict(method="not-a-method")]))
    except ValueError:
        pass
    else:
        raise AssertionError("Unknown recipe accepted")

    # Native Qt widgets + QGIS task manager in an isolated offscreen window.
    class Interface:
        def __init__(self):
            self.window = QMainWindow()
            self.window.resize(1300, 950)
            self.window.setCentralWidget(QWidget())
            self.layer = QgsRasterLayer(str(source), "Synthetic DEM")
            QgsProject.instance().addMapLayer(self.layer)
            self.menu = self.window.menuBar().addMenu("Raster")
            self.toolbar = self.window.addToolBar("MorphoDEM")
            self.menu_names = []

        def mainWindow(self): return self.window
        def activeLayer(self): return self.layer
        def addPluginToRasterMenu(self, name, action):
            self.menu_names.append(name)
            self.menu.addAction(action)
        def removePluginRasterMenu(self, _name, action): self.menu.removeAction(action)
        def addToolBarIcon(self, action): self.toolbar.addAction(action)
        def removeToolBarIcon(self, action): self.toolbar.removeAction(action)
        def addDockWidget(self, area, dock): self.window.addDockWidget(area, dock)
        def removeDockWidget(self, dock): self.window.removeDockWidget(dock)
        def addRasterLayer(self, path, name):
            layer = QgsRasterLayer(path, name)
            assert layer.isValid()
            QgsProject.instance().addMapLayer(layer)
            return layer

    plugin.unload()
    iface = Interface()
    plugin = classFactory(iface)
    plugin.initGui()
    icon = plugin.actions[0].icon()
    assert not icon.isNull() and not icon.pixmap(32, 32).isNull()
    plugin.show_workbench()
    dock = plugin.dock
    assert dock.windowTitle() == plugin.actions[0].text() == "MorphoDEM"
    assert iface.menu_names and set(iface.menu_names) == {"MorphoDEM"}
    dock.category.setCurrentIndex(dock.category.findData("relief_visualization"))
    from pymorphodem.recipes import RELIEF_PARAMETERS
    for method, defaults in RELIEF_PARAMETERS.items():
        if method in {"mstp", "hand", "stream_order_strahler"}:
            continue
        index = dock.method.findData(method)
        assert index >= 0
        dock.method.setCurrentIndex(index)
        assert dock.current_product()["parameters"] | defaults == dock.current_product()["parameters"]
        for key, widget in dock.relief_widgets.items():
            assert widget.isHidden() == (key not in defaults), (method, key)
    dock.layer_combo.setLayer(iface.layer)
    from pymorphodem.catalogue import CATEGORY_OF
    dock.category.setCurrentIndex(dock.category.findData("hydrology"))
    for method in ("spi_d8", "sti_d8", "hand", "stream_order_strahler"):
        index = dock.method.findData(method)
        assert index >= 0
        dock.method.setCurrentIndex(index)
        assert dock.window.isHidden() and dock.tile_size.isHidden()
        if method in {"hand", "stream_order_strahler"}:
            assert dock.current_product()["parameters"]["stream_threshold"] == 50
        algorithm = QgsApplication.processingRegistry().algorithmById(provider_id + ":terrain_" + method)
        assert algorithm.groupId() == "hydrology"
    for method in ("vrm", "dev", "elevation_std", "openness_difference", "northness", "mstp"):
        dock.category.setCurrentIndex(dock.category.findData(CATEGORY_OF[method]))
        index = dock.method.findData(method)
        assert index >= 0
        dock.method.setCurrentIndex(index)
        assert dock.window.isHidden() == (method in {"northness", "mstp"})
        if method == "mstp":
            assert dock.current_product()["parameters"]["scales"] == [5, 11, 21]
        algorithm = QgsApplication.processingRegistry().algorithmById(provider_id + ":terrain_" + method)
        assert algorithm.groupId() == CATEGORY_OF[method]
    dock.output_dir.setText(str(root / "workbench_outputs"))
    dock.category.setCurrentIndex(dock.category.findData("landforms"))  # Verify categorized renderer too.
    dock.window.setValue(5)
    dock.tile_size.setValue(7)
    dock.add_product()
    dock.category.setCurrentIndex(dock.category.findData("relief_visualization"))
    dock.method.setCurrentIndex(dock.method.findData("vat"))
    dock.relief_widgets["azimuth_deg"].setValue(30)
    dock.add_product()
    # The panel exports exactly the file consumed by the public API and Processing.
    from pymorphodem import save_recipe, load_recipe, execute_recipe, normalize_recipe
    portable_path = save_recipe(dock.recipe(), root / "portable_recipe.json")
    assert json.loads(portable_path.read_text())["format"] == "morphodem-recipe"
    dock.set_recipe(load_recipe(portable_path))
    api_outputs, _ = execute_recipe(portable_path, dem_path=source, out_dir=root / "recipe_api")
    recipe_result = processing.run(provider_id + ":run_recipe", dict(
        INPUT_DEM=str(source), RECIPE=str(portable_path), OUT_DIR=str(root / "recipe_processing"),
    ))
    assert Path(recipe_result["MANIFEST"]).is_file()
    for output in api_outputs:
        a, _ = read_dem(output)
        b, _ = read_dem(root / "recipe_processing" / output.name)
        np.testing.assert_equal(a, b)
    # Legacy recommendation resolution assumptions survive panel import/export.
    legacy = {"schema_version": "1.0", "input_assumptions": {"pixel_size_m": 2},
              "recommendations": [{"method": "slope"}], "objective": "general_relief"}
    previous = dock.recipe()
    dock.set_recipe(legacy)
    assert dock.recipe() == normalize_recipe(legacy)
    dock.set_recipe(previous)
    dock.category.setCurrentIndex(dock.category.findData("slope_aspect"))
    dock.method.setCurrentIndex(dock.method.findData("slope"))
    dock.add_product()
    iface.window.show()
    iface.window.resizeDocks([dock], [450], Qt.Horizontal)
    app.processEvents()
    dock.grab().save(str(root / "workbench.png"))
    dock.run_products()
    assert dock.task is not None
    deadline = time.monotonic() + 120
    while dock.task is not None and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.01)
    assert dock.task is None, "Background task did not finish"
    manifests = list((root / "workbench_outputs").glob("*/workflow.json"))
    assert len(manifests) == 1
    workflow = json.loads(manifests[0].read_text())
    assert workflow["status"] == "complete", workflow
    assert len(workflow["outputs"]) == 3
    from morphodem.workbench import method_label
    classes = [l for l in QgsProject.instance().mapLayers().values() if l.name() == method_label("geomorphons")]
    assert classes and classes[0].renderer().type() == "paletted"
    cancelled = ProductTask(str(source), root / "cancelled", [product], dock)
    cancelled.cancel()
    assert not cancelled.run()
    cancelled_manifest = json.loads((cancelled.run_directory / "workflow.json").read_text())
    assert cancelled_manifest["status"] == "cancelled" and not cancelled_manifest["outputs"]
    failed = ProductTask(str(root / "missing_dem.tif"), root / "failed", [product], dock)
    assert not failed.run()
    failed_manifest = json.loads((failed.run_directory / "workflow.json").read_text())
    assert failed_manifest["status"] == "failed" and failed_manifest["error"]
    dock.category.setCurrentIndex(dock.category.findData("relief_visualization"))
    dock.method.setCurrentIndex(dock.method.findData("vat"))
    dock.tabs.setCurrentIndex(0)
    app.processEvents()
    assert dock.grab().save(str(root / "workbench_completed.png"))
    plugin.unload()
    assert QgsApplication.processingRegistry().providerById(provider_id) is None
    # Unload while a worker still owns the receiver: no callbacks into deleted Qt objects.
    import threading
    started = threading.Event()
    class WaitingTask(ProductTask):
        def run(self):
            started.set()
            while not self.isCanceled():
                time.sleep(.005)
            return False
    plugin.initGui()
    plugin.show_workbench()
    waiting = WaitingTask(str(source), root / "unload_pending", [product], plugin.dock)
    plugin.dock.task = waiting
    waiting.progressChanged.connect(lambda value: plugin.dock.progress.setValue(int(value)))
    QgsApplication.taskManager().addTask(waiting)
    deadline = time.monotonic() + 5
    while not started.is_set() and time.monotonic() < deadline:
        app.processEvents(); time.sleep(.005)
    assert started.is_set()
    plugin.unload()
    assert waiting.isCanceled() and waiting.receiver() is None
    assert waiting.waitForFinished(5000)
    app.processEvents()
    assert QgsApplication.processingRegistry().providerById(provider_id) is None
    result = dict(status="pass", qgis_version=Qgis.QGIS_VERSION, zip=str(bundle),
                  backend="gdal", named_algorithms_compared=comparisons,
                  registered_algorithms=len(algorithm_ids), visible_brand="MorphoDEM", batch_parameters="pass", relief_generic_and_batch="pass",
                  classic_rrim_rgb="pass", suite_and_benchmarks="pass", toolbar_icon="pass", bundle_icon="pass (256 × 256)",
                  native_dock_background_task="pass", landform_style="pass", unload="pass",
                  cancelled_and_failed_run_manifests="pass",
                  portable_recipe_api_processing_panel="pass",
                  screenshot=str(root / "workbench_completed.png"))
    result["classic_regressions"] = classic_checks
    result["public_dem"] = real_dem_checks
    result["unload_during_active_task"] = "pass"
    QgsProject.instance().clear()
    iface.window.close()
    return root, result


def main():
    import gc
    from qgis.core import QgsApplication
    from qgis.PyQt.QtCore import QEvent
    from qgis.PyQt.QtGui import QFontDatabase, QFont
    session = Path(os.environ["DEVRESOURCES_SESSION"]).resolve()
    default_profile = session / "qgis_runtime" / "profile"
    profile = Path(os.environ.get("QGIS_CUSTOM_CONFIG_PATH", default_profile)).resolve()
    if session not in profile.parents:
        raise ValueError(f"QGIS profile must be inside the validation session: {profile}")
    profile.mkdir(parents=True, exist_ok=True)
    os.environ["QGIS_CUSTOM_CONFIG_PATH"] = str(profile)
    app = QgsApplication([], True, str(profile))
    app.initQgis()
    assert Path(app.qgisSettingsDirPath()).resolve().is_relative_to(profile)
    print(f"QGIS settings directory: {app.qgisSettingsDirPath()}", flush=True)
    font = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/segoeui.ttf"
    if font.is_file():
        QFontDatabase.addApplicationFont(str(font))
        app.setFont(QFont("Segoe UI", 9))
    root, result = exercise(app)
    app.processEvents()
    app.sendPostedEvents(None, QEvent.DeferredDelete)
    gc.collect()
    app.exitQgis()
    del app
    gc.collect()
    (root / "RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
