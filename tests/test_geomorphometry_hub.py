import math

import numpy as np
import pytest

from pymorphodem.core import (
    curvature_gaussian,
    curvature_tangential,
    dev,
    eastness,
    elevation_std,
    mean_curvature,
    northness,
    openness_difference,
    plan_curvature,
    positive_openness,
    profile_curvature,
    rrim_anisotropic,
    rrim_baseline,
    rrim_structural,
    sky_view_factor,
    spi_d8,
    sti_d8,
    surface_area_ratio,
    vrm,
)
from pymorphodem.core.terrain import _horizon_angles

SPACING = (2.0, 3.0)


@pytest.mark.parametrize("method", [plan_curvature, profile_curvature, mean_curvature, curvature_tangential])
def test_flat_and_near_flat_curvature(method):
    dem = np.full((9, 9), 5.0)
    np.testing.assert_array_equal(method(dem, cell_size=SPACING), 0.0)
    # Nonzero Hessian at the center, but the first-order gradient is below threshold.
    dem[4, 3:6] = [4.0, 5.0, 4.000001]
    # Mean curvature is defined even when the directional curvatures use the flat guard.
    expected = (2 - 0.000001) / (2 * SPACING[1]**2) if method is mean_curvature else 0.0
    assert method(dem, cell_size=SPACING)[4, 4] == pytest.approx(expected)
    dem[3, 3] = np.nan
    assert np.isnan(method(dem, cell_size=SPACING)[4, 4])


def test_curvatures_on_rectangular_quadratic():
    yy, xx = np.mgrid[-3:4, -3:4]
    x, y = xx * SPACING[1], yy * SPACING[0]
    dem = x + 2 * y + x*x + x*y + 2*y*y
    values = {
        profile_curvature: -22 / (5 * 6**1.5),
        plan_curvature: 8 / 5**1.5,
        mean_curvature: -14 / (2 * 6**1.5),
        curvature_tangential: -8 / (5 * math.sqrt(6)),
        curvature_gaussian: 7 / 36,
    }
    for method, expected in values.items():
        assert method(dem, cell_size=SPACING)[3, 3] == pytest.approx(expected)
        missing = dem.copy()
        missing[2, 2] = np.nan
        assert np.isnan(method(missing, cell_size=SPACING)[3, 3])
    assert curvature_gaussian(x*y, cell_size=SPACING)[3, 3] == -1.0


def test_openness_stops_each_ray_at_first_nodata():
    dem = np.zeros((11, 11))
    center = (5, 5)
    dem[5, 8] = 30
    options = dict(radius=3, directions=4, cell_size=SPACING)

    angle = math.atan(30 / (3 * SPACING[1]))
    assert positive_openness(dem, **options)[center] == pytest.approx(90 - math.degrees(angle) / 4)
    assert sky_view_factor(dem, **options)[center] == pytest.approx(1 - math.sin(angle) / 4)
    assert openness_difference(dem, **options)[center] == pytest.approx(-math.degrees(angle) / 8)

    dem[5, 7] = np.nan
    assert positive_openness(dem, **options)[center] == 90.0
    assert sky_view_factor(dem, **options)[center] == 1.0
    assert openness_difference(dem, **options)[center] == 0.0
    assert np.isnan(openness_difference(dem, **options)[5, 7])

    dem[5, 6] = np.nan
    assert np.isnan(_horizon_angles(dem, **options)[1, 5, 5])
    assert np.isnan(_horizon_angles(dem, **options)[:, 5, 6]).all()
    assert np.isnan(positive_openness(dem, **options)[center])
    assert np.isnan(sky_view_factor(dem, **options)[center])


@pytest.mark.parametrize("method", [rrim_baseline, rrim_anisotropic, rrim_structural])
def test_rrim_uses_rectangular_physical_spacing(method):
    y, x = np.mgrid[-6:7, -7:8]
    dem = (x*x + y*y + x*y + 0.3*y).astype(np.float32)
    kwargs = {"window": 3}
    if method != rrim_baseline:
        kwargs["azimuth_deg"] = 37.0
    if method == rrim_anisotropic:
        kwargs["directional_weight"] = 1.0

    unit = method(dem, **kwargs)
    np.testing.assert_array_equal(unit, method(dem, cell_size=(1.0, 1.0), **kwargs))
    rectangular = method(dem, cell_size=SPACING, **kwargs)
    assert np.max(np.abs(rectangular - unit)) > 0.01
    np.testing.assert_allclose(
        rectangular, method(dem * 2, cell_size=(4.0, 6.0), **kwargs), atol=2e-6,
    )


def test_aspect_components_and_area_ratio_on_rectangular_plane():
    y, x = np.mgrid[:7, :7]
    dem = 2.0 * x - 2.0 * y
    length = math.hypot(2 / SPACING[1], -2 / SPACING[0])
    np.testing.assert_allclose(northness(dem, cell_size=SPACING), -1 / length, atol=1e-6)
    np.testing.assert_allclose(eastness(dem, cell_size=SPACING), -(2 / 3) / length, atol=1e-6)
    np.testing.assert_allclose(surface_area_ratio(dem, cell_size=SPACING), math.hypot(1, length))
    dem[:] = 0
    assert np.isnan(eastness(dem)).all() and np.isnan(northness(dem)).all()
    np.testing.assert_array_equal(surface_area_ratio(dem), 1.0)
    dem[3, 2] = np.nan
    for method in (northness, eastness, surface_area_ratio):
        assert np.isnan(method(dem)[3, 2:4]).all()


def test_vrm_of_a_plane_and_a_symmetric_ridge():
    y, x = np.mgrid[-3:4, -3:4]
    dem = -abs(x).astype(float) * SPACING[1]
    answer = vrm(dem, window=3, cell_size=SPACING)
    assert answer[3, 3] == pytest.approx(1 - (1 + 2 / math.sqrt(2)) / 3)
    assert np.all((0 <= answer) & (answer <= 1))
    np.testing.assert_allclose(vrm(x + y, cell_size=SPACING), 0, atol=1e-15)
    dem[3, 1] = np.nan
    assert np.isnan(vrm(dem, window=3, cell_size=SPACING)[3, 1:4]).all()


def test_elevation_std_and_dev():
    dem = np.zeros((7, 7))
    assert elevation_std(dem, window=3)[3, 3] == dev(dem, window=3)[3, 3] == 0.0
    dem[3, 3] = 9
    assert elevation_std(dem, window=3)[3, 3] == pytest.approx(math.sqrt(8))
    assert dev(dem, window=3)[3, 3] == pytest.approx(math.sqrt(8))
    dem[4, 4] = np.nan
    assert np.isnan(elevation_std(dem, window=3)[3, 3])
    assert np.isnan(dev(dem, window=3)[3, 3])


def test_d8_indices_on_rectangular_plane_and_filled_sink():
    dem = np.tile([12., 9., 6., 3., 0.], (5, 1))
    area = 3 * math.sqrt(6)
    assert spi_d8(dem, cell_size=SPACING)[2, 2] == pytest.approx(math.log(area))
    assert sti_d8(dem, cell_size=SPACING)[2, 2] == pytest.approx(
        (area / 22.13)**0.6 * (1 / (math.sqrt(2) * 0.0896))**1.3)
    dem[:] = 2
    dem[2, 2] = 0
    assert spi_d8(dem, cell_size=SPACING)[2, 2] == pytest.approx(math.log(1e-6))
    assert sti_d8(dem, cell_size=SPACING)[2, 2] == 0.0
    dem[1, 1] = np.nan
    assert np.isnan(spi_d8(dem, cell_size=SPACING)[1, 1])
    assert np.isnan(sti_d8(dem, cell_size=SPACING)[1, 1])



def test_rrim_rust_directional_kernel_is_only_used_for_unit_spacing(monkeypatch):
    from types import SimpleNamespace

    import pymorphodem
    from pymorphodem.core.rrim import _directional_gradient_response

    calls = []

    def unit_kernel(dem, azimuth):
        calls.append(azimuth)
        return np.full_like(dem, 3)

    monkeypatch.setattr(
        pymorphodem, "morphodem_core_rs",
        SimpleNamespace(directional_gradient_response_rs=unit_kernel), raising=False,
    )
    dem = np.tile([0., 3., 6.], (3, 1))
    np.testing.assert_array_equal(_directional_gradient_response(dem, 0, cell_size=SPACING), 1)
    assert not calls
    np.testing.assert_array_equal(_directional_gradient_response(dem, 0), 3)
    assert calls == [0.0]
