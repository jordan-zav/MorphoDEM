"""Unified MorphoDEM API."""

from pymorphodem._version import __version__
from pymorphodem.api import (
    compute_array, compute_batch, compute_mstp_rgb, compute_mstp_rgb_array, compute_raster,
    compute_rrim, compute_rrim_array, compute_rrim_batch, inspect_dem, write_qml_style,
)
from pymorphodem.methods import METHODS
from pymorphodem.relief_blend_rgb import compute_relief_blend_rgb, compute_relief_blend_rgb_array
from pymorphodem.swath import compute_swath_profile, compute_swath_profile_raster
from pymorphodem.presets import PRESETS, build_preset_products
from pymorphodem.benchmark import run_benchmark_batch, run_benchmark_suite
from pymorphodem.recommendations import available_objectives, recommend
from pymorphodem.recipes import create_recipe, execute_recipe, load_recipe, normalize_recipe, save_recipe

__all__ = [
    "__version__",
    "compute_array",
    "compute_raster",
    "compute_batch",
    "write_qml_style",
    "compute_mstp_rgb_array",
    "compute_mstp_rgb",
    "compute_relief_blend_rgb",
    "compute_relief_blend_rgb_array",
    "compute_swath_profile",
    "compute_swath_profile_raster",
    "inspect_dem",
    "compute_rrim",
    "METHODS",
    "PRESETS",
    "build_preset_products",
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
