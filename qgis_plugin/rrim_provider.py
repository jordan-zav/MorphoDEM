from qgis.core import QgsProcessingProvider
from qgis.PyQt.QtGui import QIcon
import os

from .mdem_curvature_algorithm import MDEMCurvatureAlgorithm
from .mdem_geomorphons_algorithm import MDEMGeomorphonsAlgorithm
from .mdem_suite_benchmark_algorithm import MDEMSuiteBenchmarkAlgorithm
from .mdem_suite_benchmark_batch_algorithm import MDEMSuiteBenchmarkBatchAlgorithm
from .mdem_suite_compute_algorithm import MDEMSuiteComputeAlgorithm
from .mdem_suite_compute_batch_algorithm import MDEMSuiteComputeBatchAlgorithm
from .mdem_tpi_twi_algorithm import MDEMTPITWIAlgorithm
from .rrim_algorithm import RRIMGenerator
from .rrim_rgb_composer import RRIMRGBComposer


class RRIMProvider(QgsProcessingProvider):

    def loadAlgorithms(self):
        # Classic template algorithms from released plugin.
        self.addAlgorithm(RRIMGenerator())
        self.addAlgorithm(RRIMRGBComposer())

        # MorphoDEM suite algorithms.
        self.addAlgorithm(MDEMSuiteComputeAlgorithm())
        self.addAlgorithm(MDEMSuiteComputeBatchAlgorithm())
        self.addAlgorithm(MDEMSuiteBenchmarkAlgorithm())
        self.addAlgorithm(MDEMSuiteBenchmarkBatchAlgorithm())

        # Paper-backed geomorphometry blocks requested.
        self.addAlgorithm(MDEMGeomorphonsAlgorithm())
        self.addAlgorithm(MDEMCurvatureAlgorithm())
        self.addAlgorithm(MDEMTPITWIAlgorithm())

    def id(self):
        return "morphodem_rrim_suite"

    def name(self):
        return "MorphoDEM RRIM Suite"

    def longName(self):
        return "MorphoDEM RRIM Suite"

    def icon(self):
        return QIcon(
            os.path.join(
                os.path.dirname(__file__),
                "icon.png"
            )
        )