from pathlib import Path

from qgis.core import QgsApplication
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon

try:
    from qgis.PyQt.QtGui import QAction
except ImportError:  # Qt 5
    from qgis.PyQt.QtWidgets import QAction

from .rrim_provider import RRIMProvider


class MorphoDEMRRIMPlugin:
    """QGIS-first lifecycle, including headless Processing registration."""

    def __init__(self, iface):
        self.iface = iface
        self.provider = None
        self.dock = None
        self.actions = []

    def initProcessing(self):
        if self.provider is None:
            self.provider = RRIMProvider()
            QgsApplication.processingRegistry().addProvider(self.provider)

    def initGui(self):
        self.initProcessing()
        if self.iface is None or self.actions:
            return
        action = QAction(QIcon(str(Path(__file__).with_name("icon.png"))), "MorphoDEM", self.iface.mainWindow())
        action.triggered.connect(self.show_workbench)
        self.iface.addPluginToRasterMenu("MorphoDEM", action)
        self.iface.addToolBarIcon(action)
        self.actions.append(action)
        for label, name in (("Compute / batch / Model Designer…", "mdem_suite_compute"),
                            ("Compute DEM folder…", "mdem_suite_compute_batch"),
                            ("Classic RRIM generator…", "rrim_generator"),
                            ("Classic RRIM RGB composer…", "rrim_rgb_composer")):
            shortcut = QAction(label, self.iface.mainWindow())
            shortcut.triggered.connect(lambda checked=False, algorithm=name: self.open_algorithm(algorithm))
            self.iface.addPluginToRasterMenu("MorphoDEM", shortcut)
            self.actions.append(shortcut)

    def show_workbench(self):
        if self.dock is None:
            from .workbench import MorphoDEMDock
            self.dock = MorphoDEMDock(self.iface)
            self.iface.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dock)
        self.dock.show()
        self.dock.raise_()

    def open_algorithm(self, name):
        import processing
        processing.execAlgorithmDialog(self.provider.id() + ":" + name, {})

    def unload(self):
        if self.dock is not None:
            self.dock.cancel_run()
            if self.dock.task is not None:
                # A cancelled worker can outlive the dock during plugin unload.
                self.dock.task.receiver = lambda: None
                try:
                    self.dock.task.progressChanged.disconnect()
                except TypeError:
                    pass
            self.iface.removeDockWidget(self.dock)
            self.dock.deleteLater()
            self.dock = None
        for action in self.actions:
            self.iface.removePluginRasterMenu("MorphoDEM", action)
            self.iface.removeToolBarIcon(action)
            action.deleteLater()
        self.actions.clear()
        if self.provider:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None
