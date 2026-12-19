import numpy as np
import pytest

from core_py.morphodem_core import hand, lrm_hesse, mstp, plan_curvature, slrm, stream_order_strahler
from core_py.morphodem_core.terrain import dev
from pymorphodem.api import compute_rrim, compute_rrim_array
from pymorphodem.recipes import create_recipe


def test_plan_curvature_uses_squared_physical_gradient_and_preserves_stencil_mask():
    y, x = np.mgrid[-2:3, -2:3]
    dem = 0.0015 * x - 0.01 * y**2
    assert plan_curvature(dem, cell_size=(1, 2))[2, 2] == 0
    assert plan_curvature(dem)[2, 2] == pytest.approx(-0.02 / 0.0015)
    for row in range(1, 4):
        for col in range(1, 4):
            masked = dem.copy()
            masked[row, col] = np.nan
            assert np.isnan(plan_curvature(masked, cell_size=(1, 2))[2, 2])


def test_slrm_circular_gaussian_spacing_and_mask():
    dem = np.zeros((9, 9))
    dem[4, 4] = 10
    # Radius one on the short axis, with orthogonal samples only.
    w = np.exp(-2)
    assert slrm(dem, window=3)[4, 4] == pytest.approx(10 * (1 - 1 / (1 + 4 * w)))
    dem[3, 4] = np.nan
    actual = slrm(dem, window=3, cell_size=(1, 2))
    assert actual[4, 4] == pytest.approx(10 * (1 - 1 / (1 + w)))
    assert np.isnan(actual[3, 4])
    assert actual[4, 5] == 0


def test_hesse_interpolates_subcell_crossing_elevation():
    dem = np.array([[0., 8., 0.]])
    result = lrm_hesse(dem, window=3, cell_size=(2, 1))
    # Gaussian residual changes sign between the peak and each flank.
    # Both symmetric crossings have the same linearly interpolated height.
    residual = slrm(dem, window=3, cell_size=(2, 1))[0]
    crossing = 8 * (-residual[0]) / (residual[1] - residual[0])
    np.testing.assert_allclose(result, dem - crossing, atol=1e-6)
    dem[0, 0] = np.nan
    assert np.isnan(lrm_hesse(dem, window=3)[0, 0])
    np.testing.assert_equal(lrm_hesse(np.full((4, 4), 1800.)), np.zeros((4, 4)))


def test_mstp_signed_maximum_and_invalid_scales():
    rng = np.random.default_rng(17)
    dem = rng.normal(size=(19, 20))
    dem[6, 7] = np.nan
    scales = [3, 7, 5]
    maps = np.stack([dev(dem, window=scale) for scale in scales])
    magnitude = np.where(np.isfinite(maps), np.abs(maps), -np.inf)
    expected = np.take_along_axis(maps, magnitude.argmax(axis=0)[None], axis=0)[0]
    np.testing.assert_equal(mstp(dem, scales=scales), expected)
    with pytest.raises(ValueError, match="three"):
        mstp(dem, scales=[3, 5])


def test_d8_stream_products_on_known_confluence():
    dem = np.full((5, 5), np.nan)
    dem[0, 0] = dem[0, 2] = 8
    dem[1:4, 1] = [4, 2, 0]
    dem[0, 4] = 12
    spacing = (2., 3.)
    orders = stream_order_strahler(dem, cell_size=spacing, stream_threshold=1)
    np.testing.assert_equal(orders[[0, 0, 1, 2, 3], [0, 2, 1, 1, 1]], [1, 1, 2, 2, 2])
    heights = hand(dem, cell_size=spacing, stream_threshold=3)
    np.testing.assert_equal(heights[[0, 0, 1, 2, 3], [0, 2, 1, 1, 1]], [4, 4, 0, 0, 0])
    assert np.isnan(heights[0, 4]) and np.isnan(heights[1, 3])
    orders = stream_order_strahler(dem, cell_size=spacing, stream_threshold=3)
    np.testing.assert_equal(orders[[0, 0, 1, 2, 3], [0, 2, 1, 1, 1]], [0, 0, 1, 1, 1])
    assert np.isnan(orders[1, 3])
    assert np.isnan(hand(dem, stream_threshold=50)).all()
    with pytest.raises(ValueError, match="stream_threshold"):
        hand(dem, stream_threshold=True)


def test_hand_uses_filled_elevation_in_a_depression():
    dem = np.full((5, 5), 10.)
    dem[2, 2] = -20
    dem[2, 0] = 0
    heights = hand(dem, stream_threshold=5)
    assert heights[2, 2] == 10


@pytest.mark.parametrize("method, options", [
    ("slrm", {"window": 7}), ("lrm_hesse", {"window": 5}),
    ("mstp", {"scales": [3, 9, 5]}), ("hand", {"stream_threshold": 4}),
    ("stream_order_strahler", {"stream_threshold": 4}),
])
def test_new_products_agree_through_recipe_array_and_raster_routes(tmp_path, method, options):
    import rasterio
    from rasterio.transform import from_origin

    dem = np.random.default_rng(8).normal(size=(25, 28)).astype("float32")
    dem[11:13, 11:13] = np.nan
    source = tmp_path / "dem.tif"
    with rasterio.open(source, "w", driver="GTiff", height=25, width=28, count=1,
                       dtype="float32", nodata=np.nan, crs="EPSG:32719",
                       transform=from_origin(400000, 8000000, 3, 2)) as dataset:
        dataset.write(dem, 1)
    recipe = create_recipe([{"method": method, "parameters": options}])
    parameters = recipe["products"][0]["parameters"]
    expected, _, _ = compute_rrim_array(dem, method=method, cell_size=(2, 3), **{
        name: parameters[name] for name in options
    })
    target = tmp_path / "output.tif"
    if method in {"hand", "stream_order_strahler"}:
        with pytest.warns(RuntimeWarning, match="global context"):
            compute_rrim(source, target, method=method, tile_size=6, **options)
    else:
        compute_rrim(source, target, method=method, tile_size=6, **options)
    with rasterio.open(target) as dataset:
        np.testing.assert_allclose(dataset.read(1), expected, rtol=2e-5, atol=2e-5, equal_nan=True)
