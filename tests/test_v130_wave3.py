"""Numerical identities, file contracts and discoverable entry points for 1.3.0."""

import csv
import json
from pathlib import Path

import numpy as np
import pytest

from pymorphodem import (
    METHODS, compute_array, compute_raster, compute_relief_blend_rgb, compute_relief_blend_rgb_array,
    compute_swath_profile, compute_swath_profile_raster, create_recipe, inspect_dem, load_recipe,
)
from pymorphodem.cli.commands import main
from pymorphodem.swath import CSV_FIELDS, compute_swath_polyline

NEW_METHODS = ("dem_smoothing_pm", "maximal_curvature", "minimal_curvature", "surface_convexity", "wind_exposition")


def array(method, dem, **options):
    return compute_array(dem, method=method, **options)[0]


def write_dem(path, dem, *, crs="EPSG:32617", dx=2, dy=3):
    rio = pytest.importorskip("rasterio")
    with rio.open(path, "w", driver="GTiff", height=dem.shape[0], width=dem.shape[1], count=1,
                  dtype="float32", transform=rio.transform.from_origin(500000, 4000000, dx, dy),
                  crs=crs, nodata=-9999) as dst:
        dst.write(np.where(np.isfinite(dem), dem, -9999).astype(np.float32), 1)
    return path


def test_diffusion_removes_noise_and_retains_scarp():
    rng = np.random.default_rng(42)
    dem = rng.normal(0, 0.025, (47, 55)).astype(np.float32)
    dem[:, 27:] += 4
    dem[11, 15] = np.nan
    smooth = array("dem_smoothing_pm", dem, window=12)
    np.testing.assert_array_equal(np.isnan(smooth), np.isnan(dem))
    assert smooth[:, :25].var(where=np.isfinite(smooth[:, :25])) < np.nanvar(dem[:, :25]) * .18
    assert np.median(smooth[:, 27] - smooth[:, 26]) > 3.9
    assert smooth.dtype == np.float32


def test_principal_curvatures_at_stationary_points():
    y, x = np.mgrid[-9:10, -11:12]
    for dem in (0.12 * x**2 + 0.17 * y**2, -0.12 * x**2 - 0.17 * y**2, x**2 - y**2,
                0.12 * x**2 + 0.17 * y**2 + 0.06 * x * y + 0.1 * x, x + 2 * y):
        dem = dem.astype(np.float32)
        dem[2, 3] = np.nan
        opts = {"cell_size": (3, 2)}
        lo, hi = (array(method, dem, **opts) for method in ("minimal_curvature", "maximal_curvature"))
        np.testing.assert_array_equal(np.isnan(hi), np.isnan(lo))
        assert np.all(hi[np.isfinite(hi)] >= lo[np.isfinite(lo)])
        assert np.isnan(hi[3, 4])
        np.testing.assert_allclose((hi + lo) / 2, array("curvature_mean", dem, **opts), atol=1e-7, rtol=1e-6)
        np.testing.assert_allclose(hi * lo, array("curvature_gaussian", dem, **opts), atol=1e-7, rtol=1e-6)
    assert abs(hi[9, 11]) == abs(lo[9, 11]) == 0


def test_convexity_and_nodata_support():
    y, x = np.mgrid[-12:13, -12:13]
    basin = (x**2 + y**2).astype(np.float32)
    summit = -basin
    summit[4, 4] = np.nan
    high = array("surface_convexity", summit, window=7)
    low = array("surface_convexity", basin, window=7)
    assert high[12, 12] == 100 and low[12, 12] == 0
    assert np.nanmin(high) >= 0 and np.nanmax(high) <= 100
    assert np.isnan(high[8, 8]) and np.isfinite(high[9, 9])
    assert high.dtype == np.float32


def test_wind_flat_ridge_basin_direction_and_nodata():
    _, x = np.mgrid[-10:11, -14:15]
    ridge = -np.abs(x).astype(np.float32)
    flat = np.zeros_like(ridge)
    np.testing.assert_array_equal(array("wind_exposition", flat), 1)
    assert array("wind_exposition", ridge)[10, 14] > 1
    assert array("wind_exposition", -ridge)[10, 14] < 1
    east = array("wind_exposition", ridge, azimuth_deg=90)
    west = array("wind_exposition", ridge, azimuth_deg=270)
    assert west[10, 11] > east[10, 11]
    flat[10, 17] = np.nan
    flat[10, 18] = 100
    assert np.isnan(array("wind_exposition", flat, window=9, azimuth_deg=270)[10, 14])
    assert array("wind_exposition", flat, window=5)[10, 14] == 1


@pytest.mark.parametrize(("method", "options", "halo"), [
    ("dem_smoothing_pm", {"window": 12}, 12), ("dem_smoothing_pm", {"window": 29, "z_factor": 1.8}, 25),
    ("maximal_curvature", {}, 1), ("minimal_curvature", {}, 1),
    ("surface_convexity", {}, 6), ("wind_exposition", {}, 4),
    ("wind_exposition", {"window": 11, "azimuth_deg": 120, "directions": 8}, 5),
])
def test_raster_full_equals_tiled(tmp_path, method, options, halo):
    rio = pytest.importorskip("rasterio")
    y, x = np.mgrid[0:31, 0:42]
    dem = np.cos(x / 5) * np.sin(y / 9)
    dem[11, 12] = np.nan
    raster = write_dem(tmp_path / "dem.tif", dem)
    full = compute_raster(raster, tmp_path / "full.tif", method=method, **options)
    tiled = compute_raster(raster, tmp_path / "tiles.tif", method=method, tile_size=7, **options)
    with rio.open(full) as a, rio.open(tiled) as b:
        np.testing.assert_array_equal(a.read(1), b.read(1))
    metadata = json.loads(Path(str(tiled) + ".meta.json").read_text())
    assert metadata["parameters"]["halo_px"] == halo
    if method == "wind_exposition":
        assert metadata["parameters"]["azimuth_deg"] == options.get("azimuth_deg")


def test_swath_ramp_polyline_and_csv(tmp_path):
    values = np.tile(2 * (np.arange(8) + 0.5), (6, 1))
    profile = compute_swath_profile(values, start_xy=(0, 3), end_xy=(8, 3), swath_width=2, step_size=2)
    for i, entry in enumerate(profile):
        assert tuple(entry) == CSV_FIELDS
        assert entry == dict(bin_index=i, distance_m=2 * i + 1, count=4, min=4 * i + 1,
                             q25=4 * i + 1, median=4 * i + 2, mean=4 * i + 2, q75=4 * i + 3,
                             max=4 * i + 3, std=1, relief=2)
    polyline = compute_swath_polyline(values, vertices=[(0, .5), (4.5, .5), (4.5, .5), (4.5, 5.5)],
                                      swath_width=1.1, step_size=1)
    assert polyline[-1]["distance_m"] == 9.25
    assert sum(entry["count"] for entry in polyline) == 10
    assert polyline[-1]["median"] == 9
    source = write_dem(tmp_path / "dem.tif", values, dx=1, dy=1)
    csv_path = tmp_path / "profile.csv"
    raster_rows = compute_swath_profile_raster(source, (500000, 3999997), (500008, 3999997), 2, 2, csv_path)
    assert raster_rows == profile
    with csv_path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        assert tuple(reader.fieldnames) == CSV_FIELDS
        assert len(list(reader)) == 4


def test_rgb_composite_and_internal_mask(tmp_path):
    rio = pytest.importorskip("rasterio")
    y, x = np.mgrid[0:31, 0:34]
    dem = np.sin(x / 3) * np.cos(y / 5)
    dem[12, 14] = np.nan
    source = write_dem(tmp_path / "dem.tif", dem)
    rgb, mask = compute_relief_blend_rgb_array(dem, cell_size=(3, 2), window=9)
    assert rgb.shape == (3, *dem.shape) and rgb.dtype == np.uint8 and mask.dtype == bool
    assert not mask[12, 14] and np.all(rgb[:, ~mask] == 0)
    for tile in (0, 7):
        out = compute_relief_blend_rgb(source, tmp_path / f"blend-{tile}.tif", window=9, tile_size=tile)
        assert not Path(str(out) + ".msk").exists()
        with rio.open(out) as ds:
            np.testing.assert_array_equal(ds.read(), rgb)
            np.testing.assert_array_equal(ds.dataset_mask() > 0, mask)
            assert [item.name for item in ds.colorinterp] == ["red", "green", "blue"]
    auto, _ = compute_relief_blend_rgb_array(dem, window=9, slrm_clip=0)
    assert np.count_nonzero(auto) > 0
    with pytest.raises(ValueError, match="tile_size=0"):
        compute_relief_blend_rgb(source, tmp_path / "invalid.tif", slrm_clip=0, tile_size=8)


def test_cli_and_inspector(tmp_path, capsys):
    dem = np.arange(25, dtype=np.float32).reshape(5, 5)
    dem[0, 0] = np.nan
    source = str(write_dem(tmp_path / "dem.tif", dem))
    report = inspect_dem(source)
    assert report["valid_count"] == 24 and report["nodata_fraction"] == pytest.approx(1 / 25)
    assert report["min"] == 1 and report["median"] == 12.5 and report["max"] == 24
    assert report["nodata"] == -9999 and report["crs"] == "EPSG:32617"
    assert report["cell_size"] == [3, 2] and not report["is_square_pixels"]
    assert set(report["suggested_windows_px"]) == {"10", "30", "100", "300"}
    with pytest.raises(SystemExit) as version:
        main(["-V"])
    from pymorphodem import __version__
    assert version.value.code == 0 and capsys.readouterr().out.strip() == f"morphodem {__version__}"
    assert main(["methods", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert tuple(row["id"] for row in rows) == METHODS
    assert METHODS[-5:] == NEW_METHODS
    assert main(["methods", "--category", "curvature", "--json"]) == 0
    assert {row["category"] for row in json.loads(capsys.readouterr().out)} == {"curvature"}
    assert main(["presets", "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 4
    recipe = tmp_path / "recipe.json"
    assert main(["presets", "--preset", "archaeology_microrelief", "--pixel-size-m", "2",
                 "--out", str(recipe), "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == load_recipe(recipe)
    assert main(["inspect", "--dem", source, "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == report
    assert main(["swath", "--dem", source, "--start", "500000,3999995", "--end", "500010,3999995",
                 "--width", "5", "--step", "2", "--out", str(tmp_path / "cli.csv"), "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 5
    assert main(["relief-blend-rgb", "--dem", source, "--out", str(tmp_path / "cli.tif"),
                 "--window", "5", "--tile-size", "2"]) == 0
    assert (tmp_path / "cli.tif").is_file()


def test_inspector_empty_and_nonmetric_dem(tmp_path, monkeypatch):
    dem = np.full((10, 10), np.nan)
    source = write_dem(tmp_path / "empty.tif", dem, crs="EPSG:4326")
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "0.01")
    info = inspect_dem(source)
    assert info["min"] is None and info["nodata_fraction"] == 1
    assert not info["is_projected"] and info["suggested_windows_px"] == {}
    assert not info["hydrology_within_limit"]


def test_recipe_schema_supports_new_products():
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((Path(__file__).parents[1] / "docs" / "recipe.schema.json").read_text())
    recipe = create_recipe([{"method": method} for method in (*NEW_METHODS, "relief_blend_rgb")])
    jsonschema.validate(recipe, schema)
    wind = recipe["products"][-2]
    assert wind["parameters"]["azimuth_deg"] is None
    assert create_recipe(recipe["products"]) == recipe
