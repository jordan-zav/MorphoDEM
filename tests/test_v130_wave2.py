"""Analytic and raster checks for the twelve appended terrain methods."""

import json
import math

import numpy as np
import pytest

from pymorphodem import build_preset_products, compute_array, compute_raster
from pymorphodem.core import (
    cast_shadow, difference_curvature, hand, iwahashi_pike, jenness_surface_area, mdow_hillshade,
    relative_slope_position, ridge_height, rotor, structural_coherence, structural_orientation,
    terrain_texture, unsphericity_curvature,
)
from pymorphodem.core.terrain import curvature_gaussian, hillshade, mean_curvature, profile_curvature
from pymorphodem.methods import GLOBAL_METHODS, METHODS
from pymorphodem.presets import PRESETS
from pymorphodem.recipes import create_recipe

SPACING = (2., 3.)
ROW, EAST = np.mgrid[-13:14, -15:16].astype(float) * np.array(SPACING)[:, None, None]


@pytest.mark.parametrize(("surface", "strike"), [
    (EAST, 0), (ROW, 90), ((EAST + ROW)**2, 45), ((EAST - ROW)**2, 135),
])
def test_strike_in_physical_north_up_coordinates(surface, strike):
    out = structural_orientation(surface, window=5, cell_size=SPACING)
    np.testing.assert_allclose(out[3:-3, 3:-3], strike, atol=1e-5)
    coherence = structural_coherence(surface, window=5, cell_size=SPACING)
    np.testing.assert_allclose(coherence[3:-3, 3:-3], 1, atol=1e-6)
    assert np.nanmin(out) >= 0 and np.nanmax(out) < 180


def test_tensor_flat_isotropic_and_missing():
    flat = np.zeros_like(EAST)
    np.testing.assert_equal(structural_coherence(flat), 0)
    assert np.isnan(structural_orientation(flat)).all()
    # Radially symmetric physical gradient on equal spacing.
    y, x = np.mgrid[-10:11, -10:11]
    dem = (x*x + y*y).astype(float)
    assert structural_coherence(dem, window=5)[10, 10] == 0
    assert np.isnan(structural_orientation(dem, window=5)[10, 10])
    dem[10, 10] = np.nan
    for calculate in (structural_orientation, structural_coherence):
        out = calculate(dem, window=5)
        assert np.isnan(out[10, 7:14]).all()
        assert np.isfinite(out[10, 6])


def test_dual_hand_and_rsp_end_members():
    dem = np.tile(np.arange(16.), (11, 1))
    dem[4, 5] = np.nan
    options = dict(cell_size=SPACING, stream_threshold=14)
    up = hand(dem, **options)
    down = ridge_height(dem, **options)
    rsp = relative_slope_position(dem, **options)
    np.testing.assert_equal(down, hand(-dem, **options))
    np.testing.assert_equal(down[7, -1], 0)
    np.testing.assert_equal(rsp[7, [0, -1]], [0, 1])
    np.testing.assert_allclose(rsp[7, 3:13], up[7, 3:13] / (up + down)[7, 3:13])
    assert np.isnan(rsp[4, 5])
    assert np.isnan(relative_slope_position(dem, stream_threshold=999)).all()
    assert relative_slope_position(np.array([[7.]]), stream_threshold=1)[0, 0] == .5


def test_texture_binary_density_and_strict_support():
    dem = np.zeros((17, 17))
    dem[8, 8] = 1
    out = terrain_texture(dem, window=5)
    np.testing.assert_allclose(out[6:11, 6:11], 1 / 25)
    assert out.sum() == pytest.approx(1)
    dem[8, 8] = 1e-10
    np.testing.assert_equal(terrain_texture(dem), 0)
    dem[8, 8] = np.nan
    out = terrain_texture(dem, window=5)
    assert np.isnan(out[5:12, 5:12]).all()
    assert np.count_nonzero(~np.isfinite(out)) == 49
    np.testing.assert_equal(iwahashi_pike(np.zeros((17, 17))), 12)


def test_iwahashi_pike_all_codes_and_partition():
    y, x = np.mgrid[:71, :81]
    noise = np.random.default_rng(735).normal(size=x.shape)
    dem = 15 * np.sin(x / 4) + 12 * np.cos(y / 7) + (x / 40) * noise
    out = iwahashi_pike(dem, window=5, cell_size=SPACING)
    assert set(np.unique(out)) == set(range(1, 13))
    assert out.dtype == np.float32
    assert np.all(out[10:20, 10:20] >= 1)
    dem[20, 20] = np.nan
    masked = iwahashi_pike(dem, window=5, cell_size=SPACING)
    assert np.isnan(masked[17:24, 17:24]).all()


def test_mdow_matches_independent_weighted_lights():
    flat = np.zeros_like(EAST)
    np.testing.assert_allclose(mdow_hillshade(flat), 255 * np.sin(np.pi / 4))
    dem = EAST + ROW / 2
    altitude, z_factor = 30, 1.5
    aspect = math.atan2(-1., .5)
    azimuths = [225, 270, 315, 0]
    weights = np.sin(aspect - np.deg2rad(azimuths))**2
    expected = np.average([hillshade(dem, altitude_deg=altitude, azimuth_deg=azimuth,
                                     z_factor=z_factor, cell_size=SPACING) for azimuth in azimuths],
                          axis=0, weights=weights)
    out = mdow_hillshade(dem, altitude_deg=altitude, z_factor=z_factor, cell_size=SPACING)
    assert out.dtype == np.float32
    assert np.all((0 <= out) & (out <= 255))
    np.testing.assert_allclose(out, expected, rtol=1e-6)
    dem[4, 4] = np.nan
    assert np.isnan(mdow_hillshade(dem)[4, 4])


def test_cast_shadow_wall_range_nodata_and_azimuth():
    dem = np.zeros((15, 17))
    dem[:, 8] = 10
    opts = dict(window=9, altitude_deg=30, azimuth_deg=90, cell_size=SPACING)
    out = cast_shadow(dem, **opts)
    assert out[7, 5] == 0
    assert out[7, 3] == pytest.approx(.5)  # The wall lies beyond the ray radius.
    assert out[7, 11] == pytest.approx(.5)
    assert cast_shadow(dem, **(opts | {"azimuth_deg": 270}))[7, 11] == 0
    dem[7, 9] = np.nan
    assert np.isnan(cast_shadow(dem, **opts)[7, 5])  # NoData after an occluder.
    no_sun_sample = compute_array(dem, method="cast_shadow", cell_size=SPACING)[0]
    np.testing.assert_equal(no_sun_sample, cast_shadow(dem, cell_size=SPACING))


def test_jenness_real_triangles_on_plane_ramp_and_peak():
    dem = np.zeros_like(EAST)
    out = jenness_surface_area(dem, cell_size=SPACING)
    np.testing.assert_equal(out[1:-1, 1:-1], 1)
    assert np.isnan(out[[0, -1], :]).all() and np.isnan(out[:, [0, -1]]).all()
    out = jenness_surface_area(2 * EAST + ROW, cell_size=SPACING)
    np.testing.assert_allclose(out[1:-1, 1:-1], np.sqrt(6), atol=1e-12, rtol=0)
    dem[13, 15] = 5
    assert jenness_surface_area(dem, cell_size=SPACING)[13, 15] > 1
    dem[12, 14] = np.nan
    assert np.isnan(jenness_surface_area(dem, cell_size=SPACING)[13, 15])


def test_curvatures_flat_spherical_saddle_and_rotor():
    sphere = np.sqrt(100**2 - EAST**2 - ROW**2)
    square = np.arange(-5., 6.)
    isotropic = square[:, None]**2 + square[None, :]**2
    assert unsphericity_curvature(isotropic)[5, 5] == 0
    # Rectangular spacing samples unequal chords on a sphere.
    assert unsphericity_curvature(sphere, cell_size=SPACING)[13, 15] == pytest.approx(0, abs=1e-6)
    saddle = EAST**2 - ROW**2
    assert unsphericity_curvature(saddle, cell_size=SPACING)[13, 15] == 2
    dem = .04 * EAST**2 + .02 * ROW**2 + .01 * EAST * ROW + EAST
    opts = {"cell_size": SPACING}
    expected = profile_curvature(dem, **opts) - mean_curvature(dem, **opts)
    np.testing.assert_allclose(difference_curvature(dem, **opts), expected, atol=1e-8)
    assert rotor(dem, **opts)[13, 15] == pytest.approx(0.01)
    np.testing.assert_equal(rotor(np.zeros_like(EAST), **opts), 0)
    assert rotor(0.0005 * EAST + .01 * EAST * ROW, **opts)[13, 15] == 0
    expected_m = np.sqrt(np.maximum(mean_curvature(dem, **opts)**2 - curvature_gaussian(dem, **opts), 0))
    np.testing.assert_allclose(unsphericity_curvature(dem, **opts), expected_m, atol=3e-8)
    dem[14, 16] = np.nan
    for method in (unsphericity_curvature, difference_curvature, rotor):
        assert np.isnan(method(dem, **opts)[13, 15])


@pytest.mark.parametrize(("method", "options", "halo"), [
    ("structural_coherence", {"window": 13}, 7), ("structural_orientation", {"window": 13}, 7),
    ("terrain_texture", {}, 6), ("mdow_hillshade", {"altitude_deg": 30, "z_factor": 1.2}, 1),
    ("cast_shadow", {"window": 13, "azimuth_deg": 64, "altitude_deg": 26}, 6),
    ("jenness_surface_area", {}, 1), ("unsphericity_curvature", {}, 1),
    ("difference_curvature", {}, 1), ("rotor", {}, 1),
    ("iwahashi_pike", {}, None), ("ridge_height", {"stream_threshold": 3}, None),
    ("relative_slope_position", {"stream_threshold": 3}, None),
])
def test_raster_full_and_tile_match_with_rectangular_pixels(tmp_path, method, options, halo):
    rasterio = pytest.importorskip("rasterio")
    source = tmp_path / "dem.tif"
    dem = (10 * np.sin(EAST / 10) * np.cos(ROW / 11) + .01 * (EAST**2 + ROW**2)).astype(np.float32)
    dem[7:9, 10:12] = np.nan
    with rasterio.open(source, "w", driver="GTiff", count=1, dtype="float32", crs="EPSG:32718",
                       transform=rasterio.transform.from_origin(300000, 8700000, 3, 2),
                       width=dem.shape[1], height=dem.shape[0], nodata=-9999) as dataset:
        dataset.write(np.where(np.isfinite(dem), dem, -9999), 1)
    full = compute_raster(source, tmp_path / "full.tif", method=method, **options)
    if halo is None:
        assert method in GLOBAL_METHODS
        with pytest.warns(RuntimeWarning, match="requires global context"):
            tiled = compute_raster(source, tmp_path / "tiled.tif", method=method, tile_size=8, **options)
    else:
        tiled = compute_raster(source, tmp_path / "tiled.tif", method=method, tile_size=8, **options)
    meta = json.loads(tiled.with_suffix(".tif.meta.json").read_text())
    assert meta["parameters"].get("halo_px") == halo
    with rasterio.open(tiled) as windowed, rasterio.open(full) as whole:
        result = whole.read(1)
        assert np.isfinite(result).any()
        assert np.isnan(result[7:9, 10:12]).all()
        np.testing.assert_allclose(result, windowed.read(1), atol=1e-6)


@pytest.mark.parametrize("pixel", [None, 0.001, 1., 10., 1000.])
def test_four_presets_have_valid_windows_and_fresh_products(pixel):
    for preset, entries in PRESETS.items():
        products = build_preset_products(preset, pixel)
        assert [p["method"] for p in products] == [method for method, _ in entries]
        assert all(p["method"] in METHODS for p in products)
        assert len(create_recipe(products)["products"]) == len(entries)
        for entry in products:
            params = entry["parameters"]
            for scale in [params["window"]] if "window" in params else params.get("scales", []):
                assert 3 <= scale <= 101 and scale % 2 == 1
        products[0]["parameters"]["altitude_deg"] = 22
        assert "altitude_deg" not in build_preset_products(preset, pixel)[0]["parameters"]
    if pixel == 1:
        assert build_preset_products("archaeology_microrelief", pixel)[1]["parameters"]["window"] == 31
    if pixel == 10:
        assert build_preset_products("structural_lineaments", pixel)[1]["parameters"]["window"] == 17


def test_invalid_preset_requests():
    with pytest.raises(ValueError, match="Unknown"):
        build_preset_products("missing")
    for size in (0, -1, np.nan, np.inf):
        with pytest.raises(ValueError, match="positive"):
            build_preset_products("archaeology_microrelief", size)

