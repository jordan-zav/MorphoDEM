"""Analytic, halo, RGB and entry-point checks for MorphoDEM 1.3.0."""

import json

import numpy as np
import pytest

from pymorphodem import (
    compute_array, compute_batch, compute_mstp_rgb, compute_mstp_rgb_array,
    compute_raster, compute_rrim, compute_rrim_array, compute_rrim_batch,
)
from pymorphodem.core import morphology
from pymorphodem.core.execution import execution_scope
from pymorphodem.core.terrain import dev
from pymorphodem.recipes import create_recipe, execute_recipe

CELL_SIZE = (2.0, 3.0)


def result(dem, method, **options):
    return compute_array(dem, method=method, cell_size=CELL_SIZE, **options)[0]


def test_convergence_of_circular_surfaces_and_planar_slope():
    y, x = np.mgrid[-12:13, -13:14]
    radius = np.hypot(2 * y, 3 * x)
    # A symmetric cone on square pixels and a quadratic bowl on rectangular pixels
    # give exact radial directions at the eight neighbours of the centre.
    for surface, spacing in ((np.hypot(y, x), (1, 1)), (radius**2, CELL_SIZE)):
        for sign, expected in ((1, -100), (-1, 100)):
            values, _, _ = compute_array(sign * surface, method="convergence_index", cell_size=spacing)
            assert values[12, 13] == pytest.approx(expected, abs=1e-4)
    np.testing.assert_allclose(result(2 * y + 3 * x, "convergence_index"), 0, atol=1e-6)
    np.testing.assert_array_equal(result(np.ones_like(x), "convergence_index"), 0)
    dem = radius.copy()
    dem[12, 15] = np.nan
    assert np.isnan(result(dem, "convergence_index")[12, 13])


def test_hypsometric_integral_range_flat_plane_and_missing_samples():
    y, x = np.mgrid[-12:13, -13:14]
    method = "hypsometric_integral"
    np.testing.assert_array_equal(result(np.ones_like(x), method), 0.5)
    assert result(2 * y + x, method)[12, 13] == 0.5
    assert result(x**2 + y**2, method, window=3)[12, 13] == pytest.approx(2 / 3)
    out, scales, _ = compute_array(x**2 + y**2, method=method)
    assert out.dtype == np.float32 and scales == [11]
    assert 0 <= out.min() <= out.max() <= 1
    dem = x.astype(float)
    dem[12, 18] = np.nan
    assert np.isnan(result(dem, method)[12, 13])
    with pytest.raises(InterruptedError), execution_scope(lambda: True):
        result(dem, method)


def test_dah_flats_compass_maximum_and_missing_gradient():
    y, x = np.mgrid[-3:4, -5:6]
    method = "diurnal_anisotropic_heat"
    alpha = np.deg2rad(202.5)
    dem = 2 * y * np.cos(alpha) - 3 * x * np.sin(alpha)
    np.testing.assert_allclose(result(dem, method), np.pi / 4, atol=3e-7)
    np.testing.assert_allclose(result(dem, method, azimuth_deg=22.5), -np.pi / 4, atol=3e-7)
    np.testing.assert_array_equal(result(np.zeros_like(dem), method), 0)
    dem[3, 6] = np.nan
    assert np.isnan(result(dem, method)[3, 5])
    with pytest.raises(ValueError, match="single azimuth"):
        result(dem, method, azimuth_deg=[0, 90])


def test_tpi_landforms_end_to_end():
    _, x = np.mgrid[-14:15, -15:16]
    method = "tpi_landforms"
    for dem, expected in (
        (np.zeros_like(x), 5), (x, 6), (-np.abs(x), 10),
        (np.abs(x), 1), (np.maximum(np.abs(x) - 3, 0), 4),
    ):
        assert result(dem, method)[14, 15] == expected
    _, scales, _ = compute_array(x, method=method, scales=[5, 15, 45])
    assert scales == [5, 45]
    for invalid in ([5], [5, 4, 21], [21, 5], [5, 5]):
        with pytest.raises(ValueError, match="odd windows"):
            result(x, method, scales=invalid)


def test_tpi_thresholds_and_all_classes(monkeypatch):
    local = np.array([[-1, -1, -1, 0, 0, 0, 0, 1, 1, 1, np.nan, 0, 0]])
    broad = np.array([[-1, 0, 1, -1, 0, 0, 1, -1, 0, 1, 0, np.nan, 0]])
    slopes = np.array([[0, 0, 0, 0, 5, 5.0001, 0, 0, 0, 0, 0, 0, np.nan]])
    monkeypatch.setattr(morphology, "dev", lambda dem, window: local if window == 5 else broad)
    monkeypatch.setattr(morphology, "slope_deg", lambda dem, cell_size: slopes)
    expected = np.array([[*range(1, 11), np.nan, np.nan, np.nan]])
    np.testing.assert_array_equal(morphology.tpi_landforms(local), expected)


def test_sky_illumination_flat_foso_and_stopped_rays():
    method = "sky_illumination"
    dem = np.zeros((21, 25), dtype=np.float32)
    np.testing.assert_array_equal(result(dem, method, window=13), 1)
    dem[10, 16] = 10
    assert 0 < result(dem, method, window=13)[10, 12] < 1
    dem[10, 15] = np.nan
    assert result(dem, method, window=13)[10, 12] == 1
    dem[10, 13] = np.nan
    assert np.isnan(result(dem, method, window=13)[10, 12])
    y, x = np.mgrid[-10:11, -12:13]
    pit = result(x*x + y*y, method, window=13)
    assert 0 < pit[10, 12] < 1


@pytest.fixture
def raster(tmp_path):
    rasterio = pytest.importorskip("rasterio")
    src = tmp_path / "input" / "dem.tif"
    src.parent.mkdir()
    y, x = np.mgrid[-18:19, -21:22]
    values = (0.05 * x*x - 0.07 * y*y + np.sin(x*y / 11) * 3).astype(np.float32)
    values[7:9, 8:11] = np.nan
    values[27, 21] = np.nan
    transform = rasterio.transform.from_origin(300000, 8700000, 3, 2)
    with rasterio.open(src, "w", driver="GTiff", width=values.shape[1], height=values.shape[0],
                       count=1, dtype="float32", nodata=-9999, transform=transform, crs="EPSG:32718") as dst:
        dst.write(np.where(np.isfinite(values), values, -9999), 1)
    return rasterio, src, values


@pytest.mark.parametrize(("method", "options", "halo"), [
    ("convergence_index", {}, 2),
    ("hypsometric_integral", {}, 5),
    ("diurnal_anisotropic_heat", {}, 1),
    ("tpi_landforms", {"scales": (3, 7, 13)}, 7),
    ("sky_illumination", {"window": 13, "directions": 12}, 6),
])
def test_rectangular_tiles_and_nodata(raster, tmp_path, method, options, halo):
    rasterio, src, dem = raster
    for size in (0, 8):
        path = compute_raster(src, tmp_path / f"{size}.tif", method=method, tile_size=size, **options)
        with rasterio.open(path) as dataset:
            np.testing.assert_allclose(dataset.read(1), result(dem, method, **options), atol=1e-6)
        if size:
            metadata = json.loads(path.with_suffix(".tif.meta.json").read_text())
            assert metadata["parameters"]["halo_px"] == halo


def test_mstp_rgb_channels_mask_and_file_parity(raster, tmp_path):
    rasterio, src, dem = raster
    groups = {"local_scales": (3, 5), "meso_scales": (7,), "broad_scales": (11,)}
    rgb, valid = compute_mstp_rgb_array(dem, **groups)
    assert rgb.dtype == "uint8" and rgb.shape == (3, *dem.shape)
    assert valid.dtype == bool and valid.any() and not valid[7, 8]
    assert not np.any(rgb[:, ~valid])
    for channel, window in enumerate((11, 7)):
        expected = np.rint(128 + 127 * np.clip(dev(dem, window=window)[valid] / 2.5, -1, 1))
        np.testing.assert_array_equal(rgb[channel, valid], expected)
    neutral, neutral_valid = compute_mstp_rgb_array(np.zeros((3, 5)))
    np.testing.assert_array_equal(neutral, 128)
    assert neutral_valid.all()
    for size in (0, 8):
        path = compute_mstp_rgb(src, tmp_path / f"rgb_{size}.tif", tile_size=size, **groups)
        with rasterio.open(path) as dataset:
            assert [entry.name for entry in dataset.colorinterp] == ["red", "green", "blue"]
            assert dataset.nodata is None and dataset.crs.to_epsg() == 32718
            np.testing.assert_array_equal(dataset.dataset_mask() != 0, valid)
            np.testing.assert_array_equal(dataset.read(), rgb)
        assert not path.with_suffix(".tif.msk").exists()
    with pytest.raises(ValueError, match="cutoff"):
        compute_mstp_rgb_array(dem, cutoff=0)


def test_new_api_defaults_preserve_legacy_defaults(raster, tmp_path):
    rasterio, source, dem = raster
    np.testing.assert_array_equal(compute_array(dem)[0], compute_rrim_array(dem, method="slope")[0])
    np.testing.assert_array_equal(compute_rrim_array(dem)[0], compute_rrim_array(dem, method="rrim_baseline")[0])
    options = ((compute_raster(source, tmp_path / "slope.tif"), "slope"),
               (compute_rrim(source, tmp_path / "rrim.tif"), "rrim_baseline"))
    for path, method in options:
        with rasterio.open(path) as dataset:
            np.testing.assert_array_equal(dataset.read(1), result(dem, method))
    for function, method in ((compute_batch, "slope"), (compute_rrim_batch, "rrim_baseline")):
        paths, manifest = function(source.parent, tmp_path / method)
        assert len(paths) == 1 and manifest.is_file()
        assert json.loads(paths[0].with_suffix(".tif.meta.json").read_text())["method"] == method


def test_portable_recipe_with_rgb_and_method_defaults(raster, tmp_path):
    _, source, _ = raster
    recipe = create_recipe([
        {"method": "hypsometric_integral"}, {"method": "diurnal_anisotropic_heat"},
        {"method": "tpi_landforms"}, {"method": "sky_illumination"},
        {"method": "mstp_rgb", "parameters": {"broad_scales": [13], "tile_size": 9}},
    ])
    products = recipe["products"]
    assert products[0]["parameters"]["window"] == 11
    assert products[1]["parameters"]["azimuth_deg"] == 202.5
    assert products[2]["parameters"]["scales"] == [5, 21]
    assert products[3]["parameters"]["directions"] == 16
    paths, manifest = execute_recipe(recipe, dem_path=source, out_dir=tmp_path / "recipe")
    assert len(paths) == 5 and json.loads(manifest.read_text())["status"] == "complete"
