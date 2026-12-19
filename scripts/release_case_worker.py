"""Fresh QGIS process: install/reopen the actual ZIP and exercise a real DEM."""
import argparse
import gc
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import zipfile
os.environ["QT_QPA_PLATFORM"]="offscreen"
os.environ["MORPHODEM_RASTER_BACKEND"]="gdal"

import numpy as np
from osgeo import gdal
from qgis.core import QgsApplication, QgsProject, QgsRasterLayer, Qgis
from qgis.PyQt.QtWidgets import QMainWindow
from qgis.PyQt.QtCore import QEvent
from qgis.PyQt.QtGui import QFont, QFontDatabase
from qgis.gui import QgsMapCanvas


def run(args, app):
    root=args.root
    output=root/args.case; output.mkdir()
    plugins=Path(app.qgisSettingsDirPath())/"python/plugins"
    assert plugins.resolve().is_relative_to(root.resolve()), str(plugins)
    plugins.mkdir(parents=True,exist_ok=True)
    if args.install:
        with zipfile.ZipFile(args.bundle) as archive:archive.extractall(plugins)
    else:
        assert (plugins/"morphodem_rrim_suite/metadata.txt").is_file()
    sys.path.insert(0,str(plugins))
    sys.path.append(str(Path(QgsApplication.prefixPath())/"python/plugins"))
    from processing.core.Processing import Processing
    import processing
    Processing.initialize()
    import qgis.utils as utils
    class Interface:
        def __init__(self):
            self.window=QMainWindow(); self.window.resize(1300,900)
            self.canvas=QgsMapCanvas(self.window);self.window.setCentralWidget(self.canvas)
            self.menu=self.window.menuBar().addMenu("Raster");self.toolbar=self.window.addToolBar("MorphoDEM")
            self.layer=None
        def mainWindow(self):return self.window
        def activeLayer(self):return self.layer
        def mapCanvas(self):return self.canvas
        def addPluginToRasterMenu(self,name,action):self.menu.addAction(action)
        def removePluginRasterMenu(self,name,action):self.menu.removeAction(action)
        def addToolBarIcon(self,action):self.toolbar.addAction(action)
        def removeToolBarIcon(self,action):self.toolbar.removeAction(action)
        def addDockWidget(self,area,dock):self.window.addDockWidget(area,dock)
        def removeDockWidget(self,dock):self.window.removeDockWidget(dock)
        def addRasterLayer(self,path,name):
            layer=QgsRasterLayer(path,name);assert layer.isValid()
            QgsProject.instance().addMapLayer(layer)
            self.canvas.setLayers(list(QgsProject.instance().mapLayers().values()))
            return layer
    iface=Interface();utils.iface=iface
    utils.plugin_paths=[str(plugins)]
    utils.updateAvailablePlugins()
    assert utils.loadPlugin("morphodem_rrim_suite")
    assert utils.startPlugin("morphodem_rrim_suite")
    plugin=utils.plugins["morphodem_rrim_suite"]
    provider_id=plugin.provider.id();assert len(plugin.provider.algorithms())==43
    from pymorphodem.methods import METHODS
    from pymorphodem.api import compute_rrim
    from pymorphodem import create_recipe, save_recipe
    from core_py.morphodem_core.io import read_dem
    def grid(path):
        ds=gdal.Open(str(path));return ds.RasterXSize,ds.RasterYSize,ds.GetGeoTransform(),ds.GetProjection()
    if args.case=="lowland":
        original=Path(os.environ["DEVRESOURCES_ROOT"])/"Shared/benchmarks/MorphoDEM/pysheds/dem.tif"
        bounds=None;crs="EPSG:32614";resolution=90
    else:
        name="S14W072" if args.case=="andes" else "N27E086"
        original=Path(os.environ["DEVRESOURCES_ROOT"])/f"Shared/benchmarks/MorphoDEM/terrain_tiles/{name}.hgt"
        bounds=(-71.99,-13.65,-71.84,-13.50) if args.case=="andes" else (86.80,27.85,86.98,27.99)
        crs="EPSG:32719" if args.case=="andes" else "EPSG:32645";resolution=30
    source=output/"real_dem.tif"
    options=dict(dstSRS=crs,xRes=resolution,yRes=resolution,resampleAlg="bilinear",dstNodata=-9999,outputType=gdal.GDT_Float32)
    if bounds:options.update(outputBounds=bounds,outputBoundsSRS="EPSG:4326")
    ds=gdal.Warp(str(source),str(original),**options);assert ds is not None;ds=None
    # Deliberate voids are a separate derived input; original public data are preserved.
    masked=output/"real_dem_with_voids.tif"
    ds=gdal.Translate(str(masked),str(source));height,width=ds.RasterYSize,ds.RasterXSize
    band=ds.GetRasterBand(1);array=band.ReadAsArray()
    row,col=height//2,width//2
    array[row-7:row+7,col-9:col+9]=-9999
    array[height//3:height//3+3,width//4:width//4+20]=-9999
    band.WriteArray(array);band.FlushCache();band=None;ds=None
    input_values,_=read_dem(masked);invalid=~np.isfinite(input_values)
    reference_grid=grid(masked)
    valid_source=input_values[np.isfinite(input_values)]
    timings={}
    for method in METHODS:
        target=output/(method+".tif");start=time.perf_counter()
        processing.run(provider_id+":terrain_"+method,dict(INPUT_DEM=str(masked),OUTPUT=str(target),
            WINDOW=9,TILE_SIZE=128,SCALES="3,5",AZIMUTH=45,FLATNESS=1,GEOMORPHON_SKIP=0))
        timings[method]=time.perf_counter()-start
        assert grid(target)==reference_grid,(args.case,method,"grid")
        values,_=read_dem(target)
        assert np.isfinite(values).any(),(args.case,method,"empty")
        assert not np.isfinite(values[invalid]).any(),(args.case,method,"NoData")
        print("PASS",args.case,method,round(timings[method],2),flush=True)
    # Compare a separately implemented derivative and full/tiled numerical routes.
    slope_reference=output/"gdal_slope.tif"
    ds=gdal.DEMProcessing(str(slope_reference),str(masked),"slope",alg="ZevenbergenThorne",computeEdges=False);assert ds is not None;ds=None
    expected,_=read_dem(slope_reference);actual,_=read_dem(output/"slope.tif")
    common=np.isfinite(expected)&np.isfinite(actual)
    slope_error=float(np.max(np.abs(actual[common]-expected[common])))
    assert slope_error<2e-4,slope_error
    for method in ("slope","tri_riley","geomorphons","rrim_plus"):
        target=output/(method+"_whole.tif")
        compute_rrim(masked,target,method=method,window=9,scales=[3,5],azimuth_deg=45,
                     directional_weight=.6,anisotropy_weight=.3,roughness_weight=.25,structural_weight=.2)
        expected,_=read_dem(target);actual,_=read_dem(output/(method+".tif"))
        np.testing.assert_allclose(actual,expected,equal_nan=True,rtol=3e-5,atol=3e-5)
    classic=processing.run(provider_id+":rrim_generator",dict(INPUT_RASTER=str(masked),AUTO_NORMALIZE=True,
        OUT_SLOPE=str(output/"classic_slope.tif"),OUT_DIFF=str(output/"classic_diff.tif"),
        OUT_SLOPE_NORM=str(output/"classic_slope_norm.tif"),OUT_DIFF_NORM=str(output/"classic_diff_norm.tif")))
    rgb=output/"classic_rgb.tif"
    processing.run(provider_id+":rrim_rgb_composer",dict(INPUT_SLOPE=classic["OUT_SLOPE"],INPUT_DO=classic["OUT_DIFF"],OUTPUT=str(rgb)))
    for path in [*classic.values(),rgb]:assert grid(path)==reference_grid
    ds=gdal.Open(str(rgb));mask=ds.GetRasterBand(1).GetMaskBand().ReadAsArray()
    assert not (mask[invalid]!=0).any();assert ds.RasterCount==3;ds=None
    # Drive the dock with real Qt and an actual QGIS task, then inspect the loaded layers.
    iface.layer=iface.addRasterLayer(str(masked),"Validation DEM")
    iface.canvas.setExtent(iface.layer.extent())
    plugin.show_workbench();dock=plugin.dock
    dock.layer_combo.setLayer(iface.layer)
    recipe=create_recipe([dict(method=m,parameters=dict(window=9,tile_size=128)) for m in ("slope","geomorphons","rrim_plus")])
    recipe_path=save_recipe(recipe,output/"saved_recipe.json")
    dock.set_recipe(recipe);dock.output_dir.setText(str(output/"panel_outputs"))
    iface.window.show();dock.run_products();assert dock.task is not None
    deadline=time.monotonic()+180
    while dock.task is not None and time.monotonic()<deadline:app.processEvents();time.sleep(.01)
    assert dock.task is None,"Panel timeout"
    manifests=list((output/"panel_outputs").glob("*/workflow.json"));assert len(manifests)==1
    manifest=json.loads(manifests[0].read_text());assert manifest["status"]=="complete",manifest
    assert len(manifest["outputs"])==3
    forms=[layer for layer in QgsProject.instance().mapLayers().values() if layer.name()=="geomorphons"]
    assert forms and forms[0].renderer().type()=="paletted"
    iface.canvas.refresh();app.processEvents()
    iface.window.grab().save(str(output/"qgis_workflow.png"))
    iface.canvas.saveAsImage(str(output/"qgis_map.png"))
    # Reuse the exported recipe through Processing with an independent run directory.
    processing.run(provider_id+":run_recipe",dict(INPUT_DEM=str(masked),RECIPE=str(recipe_path),OUT_DIR=str(output/"recipe_replay")))
    for entry in manifest["outputs"]:
        first=Path(entry["output"]);second=output/"recipe_replay"/first.name
        np.testing.assert_equal(read_dem(first)[0],read_dem(second)[0])
    assert utils.unloadPlugin("morphodem_rrim_suite")
    assert QgsApplication.processingRegistry().providerById(provider_id) is None
    iface.canvas.stopRendering();iface.canvas.setLayers([])
    QgsProject.instance().clear();iface.window.close()
    report=dict(status="pass",case=args.case,qgis_version=Qgis.QGIS_VERSION,
        installation="fresh ZIP installation" if args.install else "reopened installed plugin in fresh QGIS process",
        bundle_sha256=hashlib.sha256(args.bundle.read_bytes()).hexdigest(),profile=str(plugins.parent.parent),
        public_source=str(original),input_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
        projected_dem=str(source),masked_dem=str(masked),shape=[height,width],pixel_size_m=resolution,
        elevation_range_m=[float(valid_source.min()),float(valid_source.max())],intentional_void_cells=int(invalid.sum()),
        named_processing_algorithms=len(timings),timings_seconds=timings,slope_gdal_max_error_deg=slope_error,
        whole_vs_tiled="pass",classic_grid_mask="pass",panel_task_loaded_layers="pass",recipe_replay="pass",plugin_unload="pass")
    (output/"RESULT.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--bundle",type=Path,required=True)
    parser.add_argument("--case",choices=["lowland","andes","himalaya"],required=True)
    parser.add_argument("--install",action="store_true")
    args=parser.parse_args()
    os.environ["QGIS_CUSTOM_CONFIG_PATH"]=str(args.root/"profile")
    app=QgsApplication([],True,str(args.root/"profile"));app.initQgis()
    font=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts/segoeui.ttf"
    if font.is_file():
        QFontDatabase.addApplicationFont(str(font));app.setFont(QFont("Segoe UI",9))
    report=run(args,app)
    app.processEvents();app.sendPostedEvents(None,QEvent.DeferredDelete);gc.collect()
    app.exitQgis();del app;gc.collect()
    print(json.dumps(report,indent=2),flush=True)


if __name__=="__main__":main()
