"""Regression checks run inside the real QGIS runtime against the bundled plugin."""
from pathlib import Path
import json
import os
import time
import numpy as np


def run(root, provider_id, source):
    from osgeo import gdal, osr
    from qgis.core import QgsRasterLayer, QgsProcessingContext, QgsProcessingFeedback
    import processing
    from morphodem_rrim_suite.rrim_rgb_composer import export_rrim_geotiff, _compose_rgb
    from morphodem_rrim_suite.rrim_openness import compute_openness_raster, _calculate_openness

    folder = Path(root) / "classic_regressions"
    folder.mkdir()
    def create(name, data, transform=(400000,3,0,8600000,0,-2), mask=None, epsg=32718):
        path = folder / name
        ds = gdal.GetDriverByName("GTiff").Create(str(path),data.shape[1],data.shape[0],1,gdal.GDT_Float32)
        crs=osr.SpatialReference(); crs.ImportFromEPSG(epsg)
        ds.SetProjection(crs.ExportToWkt()); ds.SetGeoTransform(transform)
        band=ds.GetRasterBand(1); band.SetNoDataValue(-9999); band.WriteArray(data)
        if mask is not None:
            band.CreateMaskBand(gdal.GMF_PER_DATASET); band.GetMaskBand().WriteArray(mask)
        band=None; ds=None
        return path
    def grid(path):
        ds=gdal.Open(str(path))
        return ds.RasterXSize,ds.RasterYSize,ds.GetGeoTransform(),ds.GetProjection()
    def values(path):
        ds=gdal.Open(str(path)); band=ds.GetRasterBand(1)
        a=band.ReadAsArray().astype(float); a[band.GetMaskBand().ReadAsArray()==0]=np.nan
        return a

    context=QgsProcessingContext(); feedback=QgsProcessingFeedback()
    classic=processing.run(provider_id+":rrim_generator",dict(INPUT_RASTER=str(source),AUTO_NORMALIZE=True,
        OUT_SLOPE=str(folder/"slope.tif"),OUT_DIFF=str(folder/"diff.tif"),
        OUT_SLOPE_NORM=str(folder/"slope_norm.tif"),OUT_DIFF_NORM=str(folder/"diff_norm.tif")),context=context,feedback=feedback)
    for path in classic.values():
        assert grid(path)==grid(source), (path,grid(path),grid(source))
    # Classic native slope must not promote any source NoData to valid data.
    missing = ~np.isfinite(values(source))
    for key in ("OUT_SLOPE", "OUT_SLOPE_NORM"):
        assert not np.isfinite(values(classic[key])[missing]).any(), key
    # NoData at the source remains unknown in both openness and normalized output.
    assert np.isnan(values(classic["OUT_DIFF"])[3,3])
    assert np.isnan(values(classic["OUT_DIFF_NORM"])[3,3])
    whole=folder/"op_whole.tif"; tiled=folder/"op_tiled.tif"
    compute_openness_raster(str(source),str(whole),block_size=512)
    compute_openness_raster(str(source),str(tiled),block_size=7)
    np.testing.assert_allclose(values(whole),values(tiled),atol=2e-5,rtol=2e-5,equal_nan=True)
    src=gdal.Open(str(source)); a=values(source)
    expected=_calculate_openness(a,10,16,3,2)
    np.testing.assert_allclose(values(whole),expected,atol=2e-5,rtol=2e-5,equal_nan=True)
    src=None
    # Analytically known RGB endpoints, interior mask holes and valid black.
    slopes=np.array([[0,90,45],[0,-9999,0]],dtype=np.float32)
    openness=np.array([[-50,50,0],[50,50,50]],dtype=np.float32)
    smask=np.full(slopes.shape,255,dtype=np.uint8); smask[1,2]=0
    sp=create("rgb_slope.tif",slopes,mask=smask); dp=create("rgb_diff.tif",openness)
    sl=QgsRasterLayer(str(sp),"slope"); dl=QgsRasterLayer(str(dp),"diff")
    assert sl.isValid() and dl.isValid(), (str(sp),sl.error().summary(),str(dp),dl.error().summary())
    renderer=sl.renderer().clone(); blend=sl.blendMode()
    rgb=folder/"rgb.tif"; export_rrim_geotiff(sl,dl,str(rgb))
    ds=gdal.Open(str(rgb)); pixels=ds.ReadAsArray(); mask=ds.GetRasterBand(1).GetMaskBand().ReadAsArray()
    assert ds.RasterCount==3 and grid(rgb)==grid(sp)
    np.testing.assert_array_equal(pixels[:,0,0],[0,0,0]); assert mask[0,0]==255
    np.testing.assert_array_equal(pixels[:,0,1],[103,0,13])
    np.testing.assert_array_equal(pixels[:,1,0],[255,245,240])
    assert mask[1,1]==0 and mask[1,2]==0
    # Independently evaluate linear interpolation between the 39% and 52% stops.
    fraction=(45-35.1)/(46.8-35.1)
    color=np.rint((np.array([252,146,114])*(1-fraction)+np.array([251,106,74])*fraction)*.5).astype(np.uint8)
    np.testing.assert_array_equal(pixels[:,0,2],color)
    ds=None
    assert sl.renderer().type()==renderer.type() and sl.blendMode()==blend
    shifted=create("shifted.tif",openness,transform=(400001,3,0,8600000,0,-2))
    rejected=folder/"must_not_exist.tif"
    for kwargs in (dict(slope_max=0),dict(do_min=50,do_max=50),dict(do_max=float("nan"))):
        try: export_rrim_geotiff(sl,dl,str(rejected),**kwargs)
        except Exception: pass
        else: raise AssertionError("Invalid display range accepted")
    try: export_rrim_geotiff(sl,QgsRasterLayer(str(shifted),"shifted"),str(rejected))
    except Exception as error: assert "grid" in str(error)
    else: raise AssertionError("Mismatched grids accepted")
    assert not rejected.exists()
    before=sp.read_bytes()
    try: export_rrim_geotiff(sl,dl,str(sp))
    except Exception: pass
    else: raise AssertionError("Destructive input alias accepted")
    assert sp.read_bytes()==before
    # Cancellation must preserve an existing complete destination.
    cancel=QgsProcessingFeedback(); cancel.cancel()
    prior=rgb.read_bytes()
    try: export_rrim_geotiff(sl,dl,str(rgb),feedback=cancel)
    except InterruptedError: pass
    else: raise AssertionError("Cancellation ignored")
    assert rgb.read_bytes()==prior
    masked=folder/"masked_openness.tif"
    compute_openness_raster(str(sp),str(masked),radius=2,block_size=2)
    assert np.isnan(values(masked)[1,2])
    return dict(classic_grid_and_normalization="pass",rgb_reference_colors_and_mask="pass",
                classic_window_equivalence="pass",classic_input_conservation="pass",
                invalid_grid_and_ranges="pass",classic_cancel_conservation="pass")


def public_dem(root, provider_id, source_path):
    """Real elevation data, full methods, external GDAL slope and timings."""
    from osgeo import gdal
    import processing
    from pymorphodem.methods import METHODS
    from pymorphodem.api import compute_rrim
    from pymorphodem.validation import sha256_file
    from core_py.morphodem_core.io import read_dem
    folder=Path(root)/"public_dem"; folder.mkdir()
    source=folder/"projected_dem.tif"
    warped=gdal.Warp(str(source),str(source_path),dstSRS="EPSG:32614",xRes=90,yRes=90,
                     resampleAlg="bilinear",dstNodata=-9999,outputType=gdal.GDT_Float32)
    assert warped is not None; warped=None
    ds=gdal.Open(str(source)); reference_grid=(ds.RasterXSize,ds.RasterYSize,ds.GetGeoTransform(),ds.GetProjection()); ds=None
    timings={}
    for method in METHODS:
        start=time.perf_counter()
        output=folder/(method+".tif")
        compute_rrim(source,output,method=method,tile_size=128,window=9,scales=None if method == "mstp" else [3,5])
        timings[method]=time.perf_counter()-start
        ds=gdal.Open(str(output))
        assert (ds.RasterXSize,ds.RasterYSize,ds.GetGeoTransform(),ds.GetProjection())==reference_grid
        a=ds.ReadAsArray(); assert np.isfinite(a).any(), method
        ds=None
        print("PASS public DEM:",method,round(timings[method],3),flush=True)
    # GDAL's independent central-difference slope (Zevenbergen-Thorne).
    gdalslope=folder/"gdal_slope.tif"
    reference=gdal.DEMProcessing(str(gdalslope),str(source),"slope",alg="ZevenbergenThorne",computeEdges=False)
    assert reference is not None; reference=None
    expected,_=read_dem(gdalslope); actual,_=read_dem(folder/"slope.tif")
    valid=np.isfinite(actual)&np.isfinite(expected)
    error=float(np.max(np.abs(expected[valid]-actual[valid])))
    assert error<2e-4, error
    # Run the actual classic generator and composer on the same real DEM.
    classic=processing.run(provider_id+":rrim_generator",dict(INPUT_RASTER=str(source),AUTO_NORMALIZE=True,
        OUT_SLOPE=str(folder/"classic_slope.tif"),OUT_DIFF=str(folder/"classic_diff.tif"),
        OUT_SLOPE_NORM=str(folder/"classic_slope_norm.tif"),OUT_DIFF_NORM=str(folder/"classic_diff_norm.tif")))
    processing.run(provider_id+":rrim_rgb_composer",dict(INPUT_SLOPE=classic["OUT_SLOPE"],INPUT_DO=classic["OUT_DIFF"],OUTPUT=str(folder/"classic_rgb.tif")))
    for name in ("classic_slope","classic_diff","classic_slope_norm","classic_diff_norm","classic_rgb"):
        ds=gdal.Open(str(folder/(name+".tif")))
        assert (ds.RasterXSize,ds.RasterYSize,ds.GetGeoTransform(),ds.GetProjection())==reference_grid
        ds=None
    report=dict(source_url="https://raw.githubusercontent.com/pysheds/pysheds/f55659b64394240b5dd640c07c089e748821a93f/data/dem.tif",
                source_sha256=sha256_file(source_path),source_path=str(source_path),projected_dem=str(source),
                reprojection="EPSG:32614; 90 m; bilinear; elevation values retained in metres",
                methods=len(timings),timings_seconds=timings,gdal_slope_max_abs_error_degrees=error,
                valid_slope_comparison_cells=int(valid.sum()),classic_grid="pass")
    (folder/"RESULT.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report
