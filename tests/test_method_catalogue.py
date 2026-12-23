from pymorphodem.cli.commands import build_parser
from pymorphodem.methods import METHODS
from pymorphodem.app.main import build_parser as standalone_parser


def test_original_qgis_method_indices_remain_compatible_with_saved_models():
    assert len(METHODS) == len(set(METHODS)) == 75
    assert METHODS[:43] == (
        "rrim_baseline", "rrim_multiscale", "rrim_anisotropic", "rrim_anisotropic_multiscale",
        "rrim_structural", "rrim_plus", "rrim_structural_multiscale", "slope",
        "aspect", "hillshade", "multidirectional_hillshade", "positive_openness",
        "negative_openness", "sky_view_factor", "curvature_profile", "curvature_plan",
        "curvature_mean", "tpi", "tri", "wetness_proxy",
        "local_relief", "tri_riley", "fill_depressions", "flow_accumulation_d8",
        "twi_d8", "geomorphons", "geomorphon_ternary", "flow_direction_d8",
        "drainage_basins_d8", "flow_length_d8", "flow_accumulation_mfd", "twi_mfd",
        "curvature_tangential", "curvature_gaussian", "northness", "eastness", "vrm",
        "dev", "elevation_std", "surface_area_ratio", "openness_difference", "spi_d8", "sti_d8",
    )
    assert METHODS[43:48] == ("local_dominance", "anisotropic_svf", "hillshade_pca", "msrm", "vat")
    assert METHODS[48:53] == ("slrm", "lrm_hesse", "mstp", "hand", "stream_order_strahler")
    assert METHODS[53:58] == (
        "convergence_index", "hypsometric_integral", "diurnal_anisotropic_heat",
        "tpi_landforms", "sky_illumination",
    )


def test_every_catalogue_method_is_available_in_both_command_interfaces():
    for method in METHODS:
        args = build_parser().parse_args([
            "compute", "--dem", "dem.tif", "--out", "out.tif", "--method", method,
        ])
        assert args.method == method
        args = standalone_parser().parse_args([
            "compute-batch", "--dem-dir", "dems", "--out-dir", "out", "--method", method,
        ])
        assert args.method == method
