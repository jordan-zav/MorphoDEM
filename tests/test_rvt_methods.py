import json

import numpy as np
import pytest

from core_py.morphodem_core import anisotropic_svf, hillshade_pca, local_dominance, msrm, vat
from core_py.morphodem_core.terrain import hillshade, positive_openness, sky_view_factor, slope_deg
from pymorphodem.api import compute_rrim, compute_rrim_array
from pymorphodem.recipes import create_recipe


def test_local_dominance_signed_angles_rectangular_and_stopped_rays():
    dem = np.full((5, 7), np.nan, dtype=np.float32)
    dem[2, 2:5] = [10, 11, 14]
    dem[1, 2] = 12
    result = local_dominance(dem, min_radius=1, max_radius=2, directions=4, cell_size=(1, 2))
    expected = np.mean(np.degrees(np.arctan([1 / 2, 4 / 4, 2 / 1])))
    assert result.dtype == np.float32
    assert result[2, 2] == pytest.approx(expected)
    assert np.isnan(result[0, 0])
    assert result[2, 4] < 0
    dem[2, 3] = np.nan
    blocked = local_dominance(dem, min_radius=2, max_radius=2, directions=4, cell_size=(1, 2))
    assert np.isnan(blocked[2, 2])
    assert np.all(local_dominance(np.ones((7, 7)), min_radius=1, max_radius=2) == 0)


def test_anisotropic_svf_azimuth_weights_and_nodata():
    dem = np.zeros((9, 9), dtype=np.float32)
    dem[4, 5] = 3
    kwargs = dict(radius=2, directions=4, cell_size=(2, 3))
    east = anisotropic_svf(dem, azimuth_deg=90, **kwargs)
    north = anisotropic_svf(dem, azimuth_deg=0, **kwargs)
    assert east.dtype == np.float32
    assert east[4, 4] == pytest.approx(1 - np.sin(np.pi / 4) / 2)
    assert north[4, 4] == pytest.approx(1)
    np.testing.assert_array_equal(east, anisotropic_svf(dem, azimuth_deg=270, **kwargs))
    assert np.nanmin(east) >= 0 and np.nanmax(east) <= 1
    dem[4, 5] = np.nan
    dem[4, 6] = 500
    stopped = anisotropic_svf(dem, azimuth_deg=90, **kwargs)
    assert stopped[4, 4] == 1
    assert np.isnan(stopped[4, 5])


def test_hillshade_pca_normalizes_and_orients_pc1():
    y, x = np.mgrid[:15, :19]
    dem = (x**2 / 13 + np.cos(y / 2)).astype(np.float32)
    dem[4, 4] = np.nan
    options = dict(directions=8, altitude_deg=35, z_factor=1.4, cell_size=(2, 3))
    actual = hillshade_pca(dem, **options)
    assert actual.dtype == np.float32
    assert np.nanmin(actual) == 0 and np.nanmax(actual) == 1
    assert np.isnan(actual[4, 4])
    assert np.isnan(actual[4, 5])
    shades = np.stack([hillshade(dem, azimuth_deg=45 * i, altitude_deg=35, z_factor=1.4,
                                 cell_size=(2, 3)) for i in range(8)], axis=-1)
    valid = np.isfinite(actual)
    bands = shades[valid].astype(np.float64)
    bands -= bands.mean(axis=0)
    eigenvalues, loadings = np.linalg.eigh(bands.T @ bands)
    assert eigenvalues[-1] > eigenvalues[-2]
    scores = bands @ loadings[:, -1]
    if np.dot(scores, bands.mean(axis=1)) < 0:
        scores = -scores
    np.testing.assert_allclose(actual[valid], (scores - scores.min()) / np.ptp(scores), atol=1e-7)
    assert np.corrcoef(actual[valid], bands.mean(axis=1))[0, 1] > 0
    np.testing.assert_array_equal(actual, hillshade_pca(dem, **options))
    assert not np.allclose(actual, hillshade_pca(dem, directions=8), equal_nan=True)
    assert np.isnan(hillshade_pca(np.ones((7, 9), dtype=np.float32))).all()


def test_msrm_impulse_and_focal_nodata():
    dem = np.full((11, 11), 100, dtype=np.float32)
    dem[5, 5] += 25
    actual = msrm(dem, scales=(3, 5))
    assert actual.dtype == np.float32
    assert actual[5, 5] == pytest.approx(25 - (25 / 9 + 25 / 25) / 2)
    assert actual[5, 6] == pytest.approx(-(25 / 9 + 25 / 25) / 2)
    assert actual[0, 0] == 0
    dem[3, 3] = np.inf
    assert np.isnan(msrm(dem, scales=(3, 5))[5, 5])
    with pytest.raises(ValueError, match="odd"):
        msrm(dem, scales=(4,))


def test_vat_matches_documented_blend():
    y, x = np.mgrid[:11, :13]
    dem = (x**2 / 8 + np.cos(y)).astype(np.float32)
    dem[4, 4] = np.nan
    cell_size = (2, 3)
    ray = dict(radius=3, directions=8, cell_size=cell_size)
    actual = vat(dem, **ray)
    expected = 0.25 * (hillshade(dem, cell_size=cell_size) / 255
                       + 1 - slope_deg(dem, cell_size=cell_size) / 90
                       + positive_openness(dem, **ray) / 180
                       + sky_view_factor(dem, **ray))
    np.testing.assert_allclose(actual, expected, atol=1e-7, equal_nan=True)
    assert actual.dtype == np.float32
    assert np.nanmin(actual) >= 0 and np.nanmax(actual) <= 1
    assert np.isnan(actual[4, 4])
    assert not np.allclose(actual, vat(dem, radius=3, directions=8), equal_nan=True)


@pytest.mark.parametrize(("method", "params", "halo"), [
    ("local_dominance", {"min_radius": 2, "max_radius": 6, "directions": 8}, 6),
    ("anisotropic_svf", {"window": 7, "directions": 8, "azimuth_deg": 25}, 3),
    ("hillshade_pca", {"directions": 8, "altitude_deg": 35, "z_factor": 1.5}, None),
    ("msrm", {"scales": [3, 7, 11]}, 5),
    ("vat", {"window": 5, "directions": 8, "altitude_deg": 35}, 2),
])
def test_relief_recipe_and_tiling_parity(tmp_path, method, params, halo):
    rasterio = pytest.importorskip("rasterio")
    y, x = np.mgrid[:17, :23]
    dem = (x * x / 10 + 3 * np.sin(y)).astype(np.float32)
    dem[5, 6] = np.nan
    source = tmp_path / "dem.tif"
    target = tmp_path / "out.tif"
    profile = dict(driver="GTiff", count=1, width=23, height=17, dtype="float32", nodata=np.nan,
                   transform=rasterio.transform.from_origin(100, 200, 3, 2), crs="EPSG:32718")
    with rasterio.open(source, "w", **profile) as dataset:
        dataset.write(dem, 1)
    recipe = create_recipe([dict(method=method, parameters=params)])
    options = recipe["products"][0]["parameters"]
    expected, _, _ = compute_rrim_array(dem, method=method, cell_size=(2, 3),
                                       **{k: v for k, v in options.items() if k != "tile_size"})
    options = options | {"tile_size": 5}
    if halo is None:
        with pytest.warns(RuntimeWarning, match="global context"):
            compute_rrim(source, target, method=method, **options)
    else:
        compute_rrim(source, target, method=method, **options)
    with rasterio.open(target) as result:
        np.testing.assert_allclose(result.read(1), expected, rtol=1e-6, atol=1e-7, equal_nan=True)
    metadata = json.loads(target.with_suffix(".tif.meta.json").read_text())["parameters"]
    assert metadata.get("halo_px") == halo


def test_recipe_relief_defaults_and_invalid_parameters():
    recipe = create_recipe([{"method": "msrm"}, {"method": "anisotropic_svf"}, {"method": "local_dominance"}])
    params = [product["parameters"] for product in recipe["products"]]
    assert params[0]["scales"] == [5, 11, 21]
    assert params[1]["azimuth_deg"] == 315
    assert (params[2]["min_radius"], params[2]["max_radius"]) == (10, 20)
    for method, invalid in (("local_dominance", {"min_radius": 20, "max_radius": 10}),
                            ("vat", {"azimuth_deg": [0, 90]}),
                            ("hillshade_pca", {"directions": 1}),
                            ("msrm", {"scales": [4]})):
        with pytest.raises(ValueError):
            create_recipe([{"method": method, "parameters": invalid}])
