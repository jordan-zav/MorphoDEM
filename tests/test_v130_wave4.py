"""Headless QGIS style export and its automation entry points."""

import json
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pytest

from pymorphodem import compute_batch, compute_raster, create_recipe, execute_recipe, save_recipe, write_qml_style
from pymorphodem.cli.commands import main
from pymorphodem.qml import render_qml_xml


def renderer(method, **options):
    root = ET.fromstring(render_qml_xml(method, **options))
    assert root.tag == "qgis"
    assert root.attrib["version"] == "3.28.0"
    assert root.attrib["styleCategories"] == "Symbology"
    return root.find("./pipe/rasterrenderer")


def limits(style):
    return float(style.attrib["classificationMin"]), float(style.attrib["classificationMax"])


@pytest.mark.parametrize(("method", "count", "first", "label"), [
    ("tpi_landforms", 10, 1, "Canyons / deeply incised streams"),
    ("iwahashi_pike", 12, 1, "1"),
    ("geomorphons", 10, 1, "Flat"),
    ("geomorphon_los", 10, 1, "Flat"),
    ("geomorphon_legacy", 9, 0, "Flat"),
    ("stream_order", 12, 1, "1"),
    ("flow_direction_d8", 9, 0, "Outlet or sink"),
])
def test_category_palette(method, count, first, label):
    style = renderer(method)
    assert style.attrib["type"] == "paletted"
    entries = style.findall("./colorPalette/paletteEntry")
    assert [int(entry.attrib["value"]) for entry in entries] == list(range(first, first + count))
    assert entries[0].attrib["label"] == label
    assert all(entry.attrib["alpha"] == "255" for entry in entries)


def test_dynamic_palette_keeps_sparse_basin_ids():
    style = renderer("drainage_basins", data=np.array([[143, 2, np.nan], [2, -9999, 32]]), nodata=-9999)
    entries = style.findall("./colorPalette/paletteEntry")
    assert [entry.attrib["value"] for entry in entries] == ["2", "32", "143"]
    assert len({entry.attrib["color"] for entry in entries}) == len(entries)
    assert renderer("stream_order", data=[0, 14]).find("./colorPalette/paletteEntry[@value='14']") is not None


@pytest.mark.parametrize("method", [
    "slrm", "lrm_hesse", "tpi", "dev", "diurnal_anisotropic_heat", "maximal_curvature", "minimal_curvature",
])
def test_zero_centered_diverging_palettes(method):
    style = renderer(method, data=np.arange(-3, 10))
    assert style.attrib["type"] == "singlebandpseudocolor"
    low, high = limits(style)
    assert -low == high and high == pytest.approx(8.76)
    central = style.findall("./rastershader/colorrampshader/item")[1]
    assert float(central.attrib["value"]) == 0


@pytest.mark.parametrize(("method", "period"), [("aspect", 360), ("structural_orientation", 180)])
def test_cyclic_angles_wrap(method, period):
    style = renderer(method, data=[1, 2])
    assert limits(style) == (0, period)
    items = style.findall("./rastershader/colorrampshader/item")
    assert items[0].attrib["color"] == items[-1].attrib["color"]
    assert float(items[-1].attrib["value"]) == period


def test_range_samples_finite_unmasked_values():
    values = np.ma.array(np.r_[np.arange(100), -9999, np.nan, np.inf, 50000],
                         mask=[False] * 103 + [True])
    assert limits(renderer("slope", data=values, nodata=-9999)) == pytest.approx((1.98, 97.02))
    gray = renderer("hillshade", data=[np.nan, 10, 10, np.inf])
    assert gray.attrib["type"] == "singlebandgray"
    contrast = gray.find("contrastEnhancement")
    assert float(contrast.findtext("minValue")) < 10 < float(contrast.findtext("maxValue"))
    assert contrast.findtext("algorithm") == "StretchToMinimumMaximum"
    assert limits(renderer("slrm", data=[np.nan, np.inf])) == (-1, 1)
    assert limits(renderer("slope", data=np.ma.masked_all((3, 3)))) == (0, 1)
    assert limits(renderer("wind_exposition", data=[1, 1])) == (0, 2)


@pytest.fixture
def dem(tmp_path):
    rasterio = pytest.importorskip("rasterio")
    source = tmp_path / "source" / "dem.tif"
    source.parent.mkdir()
    y, x = np.mgrid[:21, :25]
    data = (y + x**2 / 10).astype("float32")
    data[2, 2] = -9999
    with rasterio.open(source, "w", driver="GTiff", width=25, height=21, count=1,
                       dtype="float32", nodata=-9999, crs="EPSG:32617",
                       transform=rasterio.transform.from_origin(500000, 4000000, 1, 1)) as dst:
        dst.write(data, 1)
    return source


def test_manual_export_reads_raster_and_escapes_title(dem, tmp_path):
    rasterio = pytest.importorskip("rasterio")
    output = write_qml_style("slope", tmp_path / "styled.qml", raster_path=dem, title="A & B < DEM")
    root = ET.parse(output).getroot()
    assert root.get("title") == "A & B < DEM"
    with rasterio.open(dem) as src:
        expected = np.percentile(src.read(1, masked=True).compressed(), (2, 98))
    assert limits(root.find("pipe/rasterrenderer")) == pytest.approx(expected)


@pytest.mark.parametrize("tile_size", [0, 8])
def test_raster_api_writes_optional_style(dem, tmp_path, tile_size):
    output = compute_raster(dem, tmp_path / "slope.tiff", write_qml=True, tile_size=tile_size)
    default = compute_raster(dem, tmp_path / "default.tif")
    assert output.exists() and output.with_suffix(".qml").exists()
    assert not default.with_suffix(".qml").exists()
    style = ET.parse(output.with_suffix(".qml")).find("pipe/rasterrenderer")
    assert style.attrib["type"] == "singlebandpseudocolor"


def test_batch_api_records_style(dem, tmp_path):
    (output,), manifest = compute_batch(dem.parent, tmp_path / "batch", method="aspect", write_qml=True)
    style = Path(json.loads(manifest.read_text())["items"][0]["style"])
    assert style == output.with_suffix(".qml") and style.exists()


def test_cli_compute_and_run_recipe(dem, tmp_path):
    output = tmp_path / "hillshade.tif"
    assert main(["compute", "--dem", str(dem), "--out", str(output), "--method", "hillshade", "--write-qml"]) == 0
    assert ET.parse(output.with_suffix(".qml")).find("pipe/rasterrenderer").get("type") == "singlebandgray"
    recipe = create_recipe([{"method": "tpi_landforms"}, {"method": "mstp_rgb"}])
    saved = save_recipe(recipe, tmp_path / "recipe.json")
    run = tmp_path / "run"
    assert main(["run-recipe", "--recipe", str(saved), "--dem", str(dem), "--out-dir", str(run), "--write-qml"]) == 0
    records = json.loads((run / "recipe_run_manifest.json").read_text())["outputs"]
    assert Path(records[0]["style"]).is_file()
    assert "style" not in records[1]
    assert not (run / "02_mstp_rgb.qml").exists()


def test_recipe_preserves_existing_sidecar(dem, tmp_path):
    target = tmp_path / "01_slope.qml"
    target.write_text("existing")
    recipe = create_recipe([{"method": "slope"}])
    with pytest.raises(FileExistsError):
        execute_recipe(recipe, dem_path=dem, out_dir=tmp_path, write_qml=True)
    assert target.read_text() == "existing"
    assert not (tmp_path / "01_slope.tif").exists()

