"""Cartographic blend of SLRM, sky visibility and MDOW illumination."""

from functools import partial

import numpy as np

from .core.io import raster_cell_size
from .core.local_models import slrm
from .core.solar_relief import mdow_hillshade
from .core.terrain import sky_view_factor
from .mstp_rgb import _write_rgb
from .output import atomic_product

DEFAULT_WINDOW = 31
DEFAULT_SLRM_CLIP = 2.0
DEFAULT_SVF_MIN = 0.65
DEFAULT_SHADE_WEIGHT = 0.35


def _parameters(window, slrm_clip, svf_min, shade_weight, directions):
    if not isinstance(window, (int, np.integer)) or window < 3 or window % 2 == 0:
        raise ValueError("Relief blend window must be an odd integer >= 3")
    if not isinstance(directions, (int, np.integer)) or directions < 4:
        raise ValueError("Relief blend directions must be an integer >= 4")
    if not np.isfinite(slrm_clip) or not 0 <= svf_min < 1 or not 0 <= shade_weight <= 1:
        raise ValueError("Use finite slrm_clip, 0 <= svf_min < 1 and 0 <= shade_weight <= 1")
    return dict(window=int(window), slrm_clip=float(slrm_clip), svf_min=float(svf_min),
                shade_weight=float(shade_weight), directions=int(directions))


def _compose(dem, *, cell_size, window, slrm_clip, svf_min, shade_weight, directions):
    residual = slrm(dem, window=window, cell_size=cell_size)
    sky = sky_view_factor(dem, radius=window // 2, directions=directions, cell_size=cell_size)
    shade = mdow_hillshade(dem, cell_size=cell_size)
    valid = np.isfinite(dem) & np.isfinite(residual) & np.isfinite(sky) & np.isfinite(shade)
    if slrm_clip <= 0:
        limits = np.percentile(residual[valid], (2, 98)) if valid.any() else [0, 0]
        slrm_clip = max(abs(limits[0]), abs(limits[1])) or 1.0
    signed = np.clip(np.where(valid, residual, 0).astype(np.float64) / slrm_clip, -1, 1)
    neutral = np.array([237, 232, 216])
    cool = np.array([80, 126, 151])
    warm = np.array([194, 116, 72])
    palette_delta = np.where(signed[None] < 0, (cool - neutral)[:, None, None], (warm - neutral)[:, None, None])
    color = neutral[:, None, None] + np.abs(signed)[None] * palette_delta
    sky_light = 0.70 + 0.30 * np.clip((sky - svf_min) / (1 - svf_min), 0, 1)
    shade_light = 1 - shade_weight + shade_weight * np.clip(shade / 255, 0, 1)
    rgb = np.rint(np.where(valid, color * sky_light * shade_light, 0)).astype(np.uint8)
    return rgb, valid


def compute_relief_blend_rgb_array(
    dem, *, cell_size=(1.0, 1.0), window=DEFAULT_WINDOW, slrm_clip=DEFAULT_SLRM_CLIP,
    svf_min=DEFAULT_SVF_MIN, shade_weight=DEFAULT_SHADE_WEIGHT, directions=16,
):
    """Return (uint8 RGB of shape 3×H×W, boolean validity mask).

    SLRM controls a cool–neutral–warm ramp. SVF and MDOW control brightness.
    A nonpositive clip uses the maximum absolute P2/P98 residual of valid pixels.
    """
    parameters = _parameters(window, slrm_clip, svf_min, shade_weight, directions)
    values = np.asarray(dem, dtype=np.float32)
    return _compose(values, cell_size=cell_size, **parameters)


@atomic_product
def compute_relief_blend_rgb(
    dem_path, out_path, *, window=DEFAULT_WINDOW, slrm_clip=DEFAULT_SLRM_CLIP,
    svf_min=DEFAULT_SVF_MIN, shade_weight=DEFAULT_SHADE_WEIGHT, directions=16, tile_size=0,
):
    """Write masked RGB GeoTIFF; fixed contrast supports tiled processing."""
    parameters = _parameters(window, slrm_clip, svf_min, shade_weight, directions)
    if slrm_clip <= 0 and tile_size:
        raise ValueError("Automatic SLRM contrast requires tile_size=0")
    return _write_rgb(
        dem_path, out_path, tile_size=tile_size, halo=window // 2, method="relief_blend_rgb",
        parameters=parameters, band_order=["red", "green", "blue"],
        compositor=lambda profile: partial(
            _compose, cell_size=raster_cell_size(profile, method="relief_blend_rgb"), **parameters),
    )
