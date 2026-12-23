import json
from pathlib import Path
import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from pymorphodem.core.execution import checkpoint, execution_scope, guard_full_grid
from pymorphodem import create_recipe, execute_recipe


def test_memory_guard_rejects_before_allocating_and_checks_configuration(monkeypatch):
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "1")
    with pytest.raises(MemoryError, match="Full-grid"):
        guard_full_grid((10000, 10000))
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "nan")
    with pytest.raises(ValueError, match="positive and finite"):
        guard_full_grid((1, 1))


def test_hydrology_advice_is_specific_to_hydrological_products(monkeypatch):
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "1")
    for hydro in (True, False):
        with pytest.raises(MemoryError) as error:
            guard_full_grid((100, 100), hydrology=hydro)
        for tool in ("WhiteboxTools", "GRASS GIS", "SAGA GIS", "TauDEM"):
            assert (tool in str(error.value)) == hydro


def test_cancellation_does_not_leak_to_following_runs():
    with pytest.raises(InterruptedError):
        with execution_scope(lambda: True):
            pass
    checkpoint()


def test_recipe_can_cancel_during_windowed_product_and_records_cancelled(tmp_path):
    source = tmp_path / "input.tif"
    with rasterio.open(source, "w", driver="GTiff", height=48, width=48, count=1,
                       dtype="float32", crs="EPSG:32614", transform=from_origin(0,1000,2,3)) as ds:
        ds.write(np.arange(48*48, dtype=np.float32).reshape(48,48),1)
    calls = []
    def cancelled():
        calls.append(1)
        return len(calls) >= 5
    recipe = create_recipe([dict(method="slope", parameters=dict(tile_size=8))])
    outputs, manifest = execute_recipe(recipe, dem_path=source, out_dir=tmp_path / "run", cancelled=cancelled)
    report = json.loads(manifest.read_text())
    assert not outputs and report["status"] == "cancelled"
    assert not report["outputs"]


def test_full_grid_guard_applies_to_hydrology_with_tiles(tmp_path, monkeypatch):
    from pymorphodem.api import compute_rrim
    source = tmp_path / "input.tif"
    with rasterio.open(source, "w", driver="GTiff", height=20, width=20, count=1,
                       dtype="float32", crs="EPSG:32614", transform=from_origin(0,1000,2,3)) as ds:
        ds.write(np.ones((20,20),dtype=np.float32),1)
    monkeypatch.setenv("MORPHODEM_MEMORY_LIMIT_MB", "0.01")
    for tile_size in (0, 8):
        with pytest.raises(MemoryError, match=r'WhiteboxTools.*GRASS GIS.*SAGA GIS.*TauDEM'):
            compute_rrim(source, tmp_path / f"out{tile_size}.tif", method="fill_depressions", tile_size=tile_size)


def test_cancelled_direct_compute_preserves_prior_destination(tmp_path):
    from pymorphodem.api import compute_rrim
    source = tmp_path / "source.tif"
    target = tmp_path / "existing.tif"
    with rasterio.open(source,"w",driver="GTiff",height=32,width=32,count=1,
                       dtype="float32",crs="EPSG:32614",transform=from_origin(0,100,1,1)) as ds:
        ds.write(np.ones((32,32),dtype=np.float32),1)
    target.write_bytes(b"prior complete product")
    calls=[]
    def cancelled():
        calls.append(1)
        return len(calls)>3
    with pytest.raises(InterruptedError):
        with execution_scope(cancelled):
            compute_rrim(source,target,method="slope",tile_size=4)
    assert target.read_bytes()==b"prior complete product"
    assert not Path(str(target)+".meta.json").exists()
