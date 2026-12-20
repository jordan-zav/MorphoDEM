"""Unified MorphoDEM API."""

from pymorphodem._version import __version__
from pymorphodem.api import compute_rrim, compute_rrim_array, compute_rrim_batch
from pymorphodem.methods import METHODS
from pymorphodem.benchmark import run_benchmark_batch, run_benchmark_suite
from pymorphodem.recommendations import available_objectives, recommend
from pymorphodem.recipes import create_recipe, execute_recipe, load_recipe, normalize_recipe, save_recipe

__all__ = [
    "__version__",
    "compute_rrim",
    "METHODS",
    "compute_rrim_array",
    "compute_rrim_batch",
    "run_benchmark_suite",
    "run_benchmark_batch",
    "available_objectives",
    "execute_recipe",
    "create_recipe",
    "load_recipe",
    "normalize_recipe",
    "save_recipe",
    "recommend",
]
