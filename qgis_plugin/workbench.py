"""Dockable DEM product workflow, inspired by TerraWorkbench's panel structure."""
from __future__ import annotations
from .compat import can_cancel, distance_meters, raster_filter
from .ui_labels import WORKBENCH_GUIDE, ui

from datetime import datetime
import json
import math
import os
from pathlib import Path
import uuid
import weakref

from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices, QIcon
from qgis.PyQt.QtWidgets import (
    QCheckBox, QComboBox, QDockWidget, QDoubleSpinBox, QFileDialog, QFormLayout,
    QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QProgressBar, QPushButton, QScrollArea, QSpinBox, QTabWidget,
    QTextBrowser, QVBoxLayout, QWidget,
)
from qgis.core import (
    QgsApplication, QgsProcessingUtils, QgsProject, QgsRasterLayer,
    QgsSettings, QgsTask,
)
from qgis.gui import QgsMapLayerComboBox

from .relief_parameters import RELIEF_FIELDS, method_fields
from .suite_imports import ensure_suite_importable

ensure_suite_importable()
from .styling import apply_perceptual_style  # noqa: E402
from .memory_dialog import MemoryBudgetDialog  # noqa: E402
from pymorphodem.core.memory import MemoryBudgetExceededError, get_system_memory_mib  # noqa: E402
from pymorphodem.methods import (  # noqa: E402
    GLOBAL_METHODS, METHODS, RELIEF_DESCRIPTIONS,
    RELIEF_METHODS, WINDOW_METHODS,
)
from pymorphodem.catalogue import CATEGORIES, method_label as catalogue_label  # noqa: E402
from pymorphodem.presets import PRESETS, build_preset_products  # noqa: E402
from pymorphodem.recipes import (  # noqa: E402
    create_recipe, execute_recipe, normalize_recipe,
    load_recipe as load_recipe_file, save_recipe as save_recipe_file,
)

PREFIX = "morphodem_rrim_suite:"


ALL_METHODS = "All methods"
PRESET_LABELS = {
    "archaeology_microrelief": "Archaeological microrelief",
    "structural_lineaments": "Structural lineaments",
    "landforms_slopes": "Landforms and slopes",
    "regional_geomorphology": "Regional geomorphology",
}


def method_label(method):
    return ui("Multi-scale topographic position RGB" if method == "mstp_rgb" else catalogue_label(method))


def validate_recipe(data):
    """Compatibility wrapper for the shared, frontend-independent validator."""
    return normalize_recipe(data)["products"]


class ProductTask(QgsTask):
    def __init__(self, source, output_root, products, receiver, recipe=None, limit_mb_override=None):
        super().__init__("MorphoDEM — DEM products", can_cancel())
        self.source, self.output_root, self.products = source, output_root, products
        self.recipe = normalize_recipe(recipe) if recipe is not None else create_recipe(products)
        self.receiver = weakref.ref(receiver)
        self.limit_mb_override = limit_mb_override
        self.outputs, self.error, self.memory_error = [], "", None
        self.run_directory = None

    def run(self):
        previous_limit = os.environ.get("MORPHODEM_MEMORY_LIMIT_MB")
        try:
            if self.limit_mb_override is not None:
                os.environ["MORPHODEM_MEMORY_LIMIT_MB"] = str(self.limit_mb_override)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
            self.run_directory = Path(self.output_root) / ("morphodem_" + stamp)
            execute_recipe(self.recipe, dem_path=self.source, out_dir=self.run_directory,
                           cancelled=self.isCanceled, progress=self.setProgress)
        except MemoryBudgetExceededError as error:
            self.memory_error = error
            self.error = str(error)
        except Exception as error:
            self.error = str(error)
        finally:
            if self.limit_mb_override is not None:
                if previous_limit is None:
                    os.environ.pop("MORPHODEM_MEMORY_LIMIT_MB", None)
                else:
                    os.environ["MORPHODEM_MEMORY_LIMIT_MB"] = previous_limit
            if self.run_directory is not None:
                manifest = dict(format="morphodem-run", schema_version="1.0", input_dem=self.source,
                                recipe=self.recipe, outputs=self.outputs,
                                status="failed" if self.error else "cancelled" if self.isCanceled() else "complete",
                                error=self.error)
                try:
                    source_manifest = self.run_directory / "recipe_run_manifest.json"
                    if source_manifest.exists():
                        manifest = json.loads(source_manifest.read_text(encoding="utf-8"))
                        self.outputs = [{"method": entry["method"], "path": entry["output"]}
                                        for entry in manifest["outputs"]]
                    self.run_directory.mkdir(parents=True, exist_ok=True)
                    (self.run_directory / "workflow.json").write_text(
                        json.dumps(manifest, indent=2, allow_nan=False), encoding="utf-8")
                except Exception as error:
                    self.error = self.error or str(error)
        return not self.error and not self.isCanceled()

    def finished(self, result):
        receiver = self.receiver()
        if receiver is not None and not sip.isdeleted(receiver):
            receiver.task_finished(self, result)


class MorphoDEMDock(QDockWidget):
    def __init__(self, iface):
        super().__init__("MorphoDEM", iface.mainWindow())
        self.iface, self.task = iface, None
        self.last_run_directory = None
        self.recipe_context = {}
        self.setObjectName("MorphoDEMTerrainWorkbench")
        self.setMinimumWidth(360)
        self.setWindowIcon(QIcon(str(Path(__file__).with_name("icon.png"))))
        body = QWidget(self)
        layout = QVBoxLayout(body)
        header = QLabel(ui("<h2>MorphoDEM</h2>Terrain products from your DEM"))
        layout.addWidget(header)
        source = QGroupBox(ui("1 · Input DEM"))
        form = QFormLayout(source)
        self.layer_combo = QgsMapLayerComboBox()
        self.layer_combo.setFilters(raster_filter())
        self.layer_combo.setAllowEmptyLayer(True)
        self.layer_combo.setLayer(iface.activeLayer() if isinstance(iface.activeLayer(), QgsRasterLayer) else None)
        form.addRow(ui("Project layer"), self.layer_combo)
        self.source_info = QLabel(ui("Choose a single-band DEM with known elevation units."))
        self.source_info.setWordWrap(True)
        form.addRow(self.source_info)
        self.layer_combo.layerChanged.connect(self.update_source_info)
        layout.addWidget(source)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        products = QWidget()
        product_layout = QVBoxLayout(products)
        selector = QGroupBox(ui("2 · Terrain products"))
        select_layout = QVBoxLayout(selector)
        self.category = QComboBox()
        for category_id, label, _methods in CATEGORIES:
            self.category.addItem(ui(label), category_id)
        self.category.addItem(ui(ALL_METHODS), "")
        self.method = QComboBox()
        select_layout.addWidget(self.category)
        select_layout.addWidget(self.method)
        self.method_info = QLabel()
        self.method_info.setWordWrap(True)
        select_layout.addWidget(self.method_info)
        self.category.currentIndexChanged.connect(self.refresh_methods)
        self.method.currentIndexChanged.connect(self.update_parameters)
        product_layout.addWidget(selector)
        parameters = QGroupBox(ui("3 · Parameters"))
        parameter_form = QFormLayout(parameters)
        self.parameter_form = parameter_form
        self.window = QSpinBox()
        self.window.setRange(3, 4095)
        self.window.setSingleStep(2)
        self.window.setValue(9)
        self.scales = QLineEdit("5,15,45")
        self.azimuth = QLineEdit("45")
        self.tile_size = QSpinBox()
        self.tile_size.setRange(0, 8192)
        self.tile_size.setSingleStep(256)
        self.tile_size.setValue(512)
        self.flatness = QDoubleSpinBox()
        self.flatness.setRange(0.000001, 89.999999)
        self.flatness.setDecimals(6)
        self.flatness.setValue(1)
        self.skip = QSpinBox()
        self.skip.setRange(0, 2046)
        for label, widget in ((ui("Window (pixels)"), self.window), ("Scales (pixels)", self.scales),
                              ("Azimuth(s), degrees", self.azimuth), (ui("Block size; 0 = whole DEM"), self.tile_size),
                              ("Geomorphon flatness (°)", self.flatness), ("Inner steps to skip", self.skip)):
            parameter_form.addRow(ui(label), widget)
        self.relief_widgets = {}
        for key, (_, label, value_type, default, minimum) in RELIEF_FIELDS.items():
            if value_type is str:
                widget = QLineEdit(default)
            elif value_type is int:
                widget = QSpinBox()
                widget.setRange(minimum, 2147483647 if key == "stream_threshold" else 4095)
                widget.setValue(default)
            else:
                widget = QDoubleSpinBox()
                widget.setDecimals(6)
                lower = -360.0 if minimum is None else minimum
                upper = 90.0 if key == "altitude_deg" else 360.0 if minimum is None else 1000000.0
                widget.setRange(lower, upper)
                widget.setValue(default)
            self.relief_widgets[key] = widget
            parameter_form.addRow(ui(label), widget)
        self.weights = {}
        for name, value in (("directional_weight", .5), ("anisotropy_weight", .35),
                            ("roughness_weight", .25), ("structural_weight", .15)):
            spin = QDoubleSpinBox()
            spin.setRange(0, 1)
            spin.setDecimals(3)
            spin.setSingleStep(.05)
            spin.setValue(value)
            self.weights[name] = spin
            parameter_form.addRow(ui(name.replace("_", " ").title()), spin)
        product_layout.addWidget(parameters)
        add = QPushButton(ui("Add product"))
        add.clicked.connect(self.add_product)
        product_layout.addWidget(add)
        note = QLabel(ui("Every product uses the original DEM. This list is not a chain of filters."))
        note.setWordWrap(True)
        product_layout.addWidget(note)
        preset_row = QHBoxLayout()
        self.preset_combo = QComboBox()
        self.preset_combo.setAccessibleName(ui("Product preset"))
        for preset_id in PRESETS:
            self.preset_combo.addItem(ui(PRESET_LABELS[preset_id]), preset_id)
        self.preset_button = QPushButton(ui("Load preset"))
        self.preset_button.setToolTip(ui("Replace the product list with the selected preset."))
        self.preset_button.clicked.connect(self.load_preset)
        preset_row.addWidget(self.preset_combo, 1)
        preset_row.addWidget(self.preset_button)
        product_layout.addLayout(preset_row)
        self.product_list = QListWidget()
        self.product_list.setMinimumHeight(100)
        self.product_list.setMaximumHeight(140)
        product_layout.addWidget(self.product_list)
        row = QHBoxLayout()
        for label, callback in ((ui("Remove selected"), self.remove_selected), (ui("Load recipe"), self.load_recipe),
                                (ui("Save recipe"), self.save_recipe)):
            button = QPushButton(label)
            button.clicked.connect(callback)
            row.addWidget(button)
        product_layout.addLayout(row)
        product_layout.addStretch()
        scroll.setWidget(products)
        self.tabs.addTab(scroll, ui("Products"))
        log_tab = QWidget()
        log_layout = QVBoxLayout(log_tab)
        log_layout.setContentsMargins(0, 0, 0, 0)
        self.log = QTextBrowser()
        log_layout.addWidget(self.log)
        self.open_folder_button = QPushButton(ui("Open last run folder"))
        self.open_folder_button.setEnabled(False)
        self.open_folder_button.clicked.connect(self.open_last_run_folder)
        log_layout.addWidget(self.open_folder_button)
        self.tabs.addTab(log_tab, ui("Run log"))
        guide = QTextBrowser()
        guide.setHtml(ui(WORKBENCH_GUIDE))
        self.tabs.addTab(guide, ui("Guide"))
        output = QGroupBox(ui("4 · Outputs"))
        output_layout = QVBoxLayout(output)
        directory_row = QHBoxLayout()
        self.output_dir = QLineEdit(QgsSettings().value("MorphoDEM/output_directory", QgsProject.instance().homePath(), type=str))
        self.output_dir.setPlaceholderText(ui("Leave blank for QGIS temporary folder"))
        self.browse_button = QPushButton(ui("Browse…"))
        self.browse_button.clicked.connect(self.browse_output)
        directory_row.addWidget(self.output_dir)
        directory_row.addWidget(self.browse_button)
        output_layout.addLayout(directory_row)
        self.use_temp_output = QCheckBox(ui("Save to temporary folder (no folder needed)"))
        self.use_temp_output.toggled.connect(self._toggle_temp_output)
        output_layout.addWidget(self.use_temp_output)
        self.apply_style = QCheckBox(ui("Apply perceptual styling"))
        self.apply_style.setChecked(True)
        output_layout.addWidget(self.apply_style)
        self.progress = QProgressBar()
        output_layout.addWidget(self.progress)
        actions = QHBoxLayout()
        self.run_button = QPushButton(ui("Run and add layers"))
        self.run_button.clicked.connect(self.run_products)
        self.cancel_button = QPushButton(ui("Cancel after current product"))
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel_run)
        actions.addWidget(self.run_button)
        actions.addWidget(self.cancel_button)
        output_layout.addLayout(actions)
        layout.addWidget(output)
        self.setWidget(body)
        self.refresh_methods()
        self.update_source_info()

    def refresh_methods(self):
        self.method.clear()
        category_id = self.category.currentData()
        if category_id:
            methods = next(methods for cid, _label, methods in CATEGORIES if cid == category_id)
        else:
            methods = sorted((*METHODS, "mstp_rgb"), key=method_label)
        if category_id == "relief_visualization":
            methods = (*methods, "mstp_rgb")
        for method in methods:
            self.method.addItem(method_label(method), method)

    def update_parameters(self, *_args):
        if not hasattr(self, "weights"):
            return
        method = self.method.currentData() or ""
        from pymorphodem.references import (
            METHODS_REFERENCE,
            method_help,
            short_citation, tool_help,
        )

        from .suite_imports import spanish_help

        if method in RELIEF_METHODS and method not in METHODS_REFERENCE:
            self.method_info.setText(RELIEF_DESCRIPTIONS[method])
            self.method_info.setToolTip("")
        elif method == "mstp_rgb":
            self.method_info.setText(method_label(method))
            self.method_info.setToolTip(tool_help(method, spanish_help()))
        elif method:
            es = spanish_help()
            entry = METHODS_REFERENCE[method]
            self.method_info.setText(f"{entry['summary'][es]} ({short_citation(entry['original'])})")
            self.method_info.setToolTip(method_help(method, es))
        else:
            self.method_info.clear()
            self.method_info.setToolTip("")
        widgets = {
            self.window: method in WINDOW_METHODS - {"local_dominance", "msrm"} and "window" not in method_fields(method),
            self.scales: method.endswith("multiscale"),
            self.azimuth: method.startswith("rrim_anisotropic") or method.startswith("rrim_structural") or method == "rrim_plus",
            self.tile_size: method not in GLOBAL_METHODS or method.startswith("rrim_"),
            **{widget: key in method_fields(method).values() for key, widget in self.relief_widgets.items()},
            self.flatness: method.startswith("geomorphon"),
            self.skip: method.startswith("geomorphon"),
            **{widget: (method.startswith("rrim_anisotropic") if key == "directional_weight" else method == "rrim_plus")
               for key, widget in self.weights.items()},
        }
        for widget, visible in widgets.items():
            widget.setVisible(visible)
            label = self.parameter_form.labelForField(widget)
            if label is not None:
                label.setVisible(visible)

    def update_source_info(self, *_args):
        layer = self.layer_combo.currentLayer()
        if layer is None:
            self.source_info.setText(ui("Choose a single-band DEM with known elevation units."))
        else:
            self.source_info.setText(f"{layer.width()} × {layer.height()} · {layer.crs().authid()} · "
                                     f"{ui('pixel')} {layer.rasterUnitsPerPixelX():g} × {layer.rasterUnitsPerPixelY():g}")

    def current_product(self):
        params = dict(window=self.window.value(), scales=[int(s.strip()) for s in self.scales.text().split(",") if s.strip()],
                      azimuth_deg=self.azimuth.text(), tile_size=self.tile_size.value(),
                      flatness_deg=self.flatness.value(), geomorphon_skip=self.skip.value(),
                      **{key: widget.value() for key, widget in self.weights.items()})
        method = self.method.currentData()
        if method == "mstp_rgb":
            params = {"tile_size": self.tile_size.value()}
        for key, field in method_fields(method).items():
            widget = self.relief_widgets[field]
            if field == "wind_azimuth":
                params[key] = widget.text().strip() or None
            elif RELIEF_FIELDS[field][2] is str:
                params[key] = [int(token) for token in widget.text().split(",") if token.strip()]
            else:
                params[key] = widget.value()
        product = dict(method=method, parameters=params)
        validate_recipe(dict(format="morphodem-workbench", version=1, products=[product]))
        return product

    def append_product(self, product):
        method = product["method"]
        label = method_label(method)
        if method in WINDOW_METHODS - {"local_dominance", "msrm", "hypsometric_integral"}:
            label += f" · {ui('Window')} {product['parameters']['window']} px"
        item = QListWidgetItem(label)
        item.setData(Qt.ItemDataRole.UserRole, product)
        item.setToolTip(json.dumps(product["parameters"], indent=2))
        self.product_list.addItem(item)

    def load_preset(self):
        layer = self.layer_combo.currentLayer()
        pixel_size = None
        if layer is not None:
            crs = layer.crs()
            if crs.mapUnits() == distance_meters() and crs.toWkt().startswith(("PROJCRS[", "PROJCS[")):
                pixel_size = math.sqrt(layer.rasterUnitsPerPixelX() * layer.rasterUnitsPerPixelY())
                if not math.isfinite(pixel_size) or pixel_size <= 0:
                    pixel_size = None
        preset_id = self.preset_combo.currentData()
        self.set_recipe(create_recipe(build_preset_products(preset_id, pixel_size),
                                      input_assumptions={"pixel_size_m": pixel_size}))

    def add_product(self):
        try:
            self.append_product(self.current_product())
        except Exception as error:
            QMessageBox.warning(self, ui("MorphoDEM parameters"), str(error))

    def remove_selected(self):
        self.product_list.takeItem(self.product_list.currentRow())

    def products(self):
        return [self.product_list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.product_list.count())]

    def save_recipe(self):
        try:
            data = self.recipe()
            path, _ = QFileDialog.getSaveFileName(self, ui("Save product recipe"), "morphodem_recipe.json", "JSON (*.json)")
            if path:
                save_recipe_file(data, path)
        except Exception as error:
            QMessageBox.warning(self, ui("MorphoDEM recipe"), str(error))

    def load_recipe(self):
        path, _ = QFileDialog.getOpenFileName(self, ui("Load product recipe"), "", "JSON (*.json)")
        if not path:
            return
        try:
            self.set_recipe(load_recipe_file(path))
        except Exception as error:
            QMessageBox.warning(self, ui("MorphoDEM recipe"), str(error))

    def browse_output(self):
        directory = QFileDialog.getExistingDirectory(self, ui("Output directory"), self.output_dir.text())
        if directory:
            self.output_dir.setText(directory)

    def recipe(self):
        """Return the portable recipe, retaining imported resolution assumptions."""
        products = self.products() or [self.current_product()]
        return create_recipe(products, input_assumptions=self.recipe_context.get("input_assumptions"),
                             metadata=self.recipe_context.get("metadata"))

    def set_recipe(self, recipe):
        """Load canonical or legacy products without dialogs or processing."""
        normalized = normalize_recipe(recipe)
        self.product_list.clear()
        for product in normalized["products"]:
            self.append_product(product)
        self.recipe_context = {key: normalized[key] for key in ("input_assumptions", "metadata")}

    def _toggle_temp_output(self, checked):
        self.output_dir.setEnabled(not checked)
        self.browse_button.setEnabled(not checked)

    def _start_task(self, source, root, products, recipe, limit_mb_override=None):
        self.task = ProductTask(
            source, root, products, self, recipe=recipe, limit_mb_override=limit_mb_override
        )
        self.task.progressChanged.connect(lambda value: self.progress.setValue(int(value)))
        self.run_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.progress.setValue(0)
        self.log.append(ui("Starting independent DEM products…"))
        self.tabs.setCurrentIndex(1)
        QgsApplication.taskManager().addTask(self.task)

    def run_products(self):
        try:
            if self.task is not None:
                return
            layer = self.layer_combo.currentLayer()
            if layer is None or not layer.isValid():
                raise ValueError(ui("Select a valid single-band DEM from the project."))
            if layer.crs().isGeographic() or not layer.crs().isValid():
                raise ValueError(ui("Reproject the DEM to a suitable projected CRS first."))
            source = layer.source()
            if layer.providerType() != "gdal":
                raise ValueError(ui("Export the selected layer to a local DEM GeoTIFF first."))
            recipe = self.recipe()
            products = recipe["products"]
            root = self.output_dir.text().strip()
            if self.use_temp_output.isChecked() or not root:
                root = str(Path(QgsProcessingUtils.tempFolder()) / "morphodem_tmp")
                Path(root).mkdir(parents=True, exist_ok=True)
                self.log.append(ui("Temporary outputs created in QGIS session temp folder."))
            else:
                QgsSettings().setValue("MorphoDEM/output_directory", root)
            self._start_task(source, root, products, recipe)
        except Exception as error:
            QMessageBox.warning(self, "MorphoDEM", str(error))

    def cancel_run(self):
        if self.task is not None:
            self.task.cancel()
            self.log.append(ui("Cancellation requested. Processing stops at the next safe checkpoint."))

    def open_last_run_folder(self):
        if self.last_run_directory is not None and Path(self.last_run_directory).exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.last_run_directory)))

    def task_finished(self, task, result):
        if task.run_directory is not None and Path(task.run_directory).exists():
            self.last_run_directory = Path(task.run_directory)
            self.open_folder_button.setEnabled(True)
        for output in task.outputs:
            layer = self.iface.addRasterLayer(output["path"], method_label(output["method"]))
            if layer and self.apply_style.isChecked():
                apply_perceptual_style(layer, output["method"])
            self.log.append(ui("Added: ") + output["path"])
        self.log.append((ui("Complete") if result else ui("Failed: ") + task.error if task.error else ui("Cancelled")) +
                        f" · {len(task.outputs)} {ui('products')} · {task.run_directory}")
        self.task = None
        self.run_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        if not result and getattr(task, "memory_error", None) is not None:
            dialog = MemoryBudgetDialog(
                task.memory_error, memory_info=get_system_memory_mib(), parent=self
            )
            exec_fn = getattr(dialog, "exec", None) or dialog.exec_()
            dialog_code = getattr(type(dialog), "DialogCode", None)
            accepted_code = dialog_code.Accepted if dialog_code is not None else 1
            if exec_fn() == accepted_code:
                new_limit = dialog.approved_limit_mb()
                if dialog.remember_for_session():
                    os.environ["MORPHODEM_MEMORY_LIMIT_MB"] = str(new_limit)
                self.log.append(f"{ui('RAM limit raised to ')}{new_limit} MiB")
                self._start_task(
                    task.source, task.output_root, task.products, task.recipe,
                    limit_mb_override=new_limit,
                )
