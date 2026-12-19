"""Bounded-tile synthetic workload: independent of private project datasets."""
from pathlib import Path
import ctypes
import json
import os
import sys
import time
import zipfile
import argparse
import numpy as np
from osgeo import gdal, osr

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_qgis_plugin import build_plugin

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--width",type=int,default=1536)
parser.add_argument("--height",type=int,default=1024)
parser.add_argument("--tile-size",type=int,default=256)
parser.add_argument("--memory-gate-mib",type=float,default=512)
args=parser.parse_args()
if min(args.width,args.height,args.tile_size)<32:raise ValueError("Benchmark dimensions must be >=32")
width,height=args.width,args.height
root=Path(os.environ["DEVRESOURCES_SESSION"])/"port_benchmark";root.mkdir()
bundle=build_plugin(Path(__file__).resolve().parents[1],root)
with zipfile.ZipFile(bundle) as archive: archive.extractall(root/"plugins")
sys.path.insert(0,str(root/"plugins"))
from morphodem_rrim_suite.suite_imports import ensure_suite_importable
ensure_suite_importable()
from pymorphodem.api import compute_rrim
from morphodem_rrim_suite.rrim_openness import compute_openness_raster
from morphodem_rrim_suite.rrim_raster import raster_math

source=root/f"synthetic_{width}x{height}.tif"
y=np.arange(height,dtype=np.float32)[:,None]
x=np.arange(width,dtype=np.float32)[None,:]
dem=(1000+50*np.sin(x/39)+70*np.cos(y/51)+.05*x+.03*y).astype(np.float32)
hole_y,hole_x=height//2,width//2
dem[hole_y:hole_y+10,hole_x:hole_x+10]=-9999
ds=gdal.GetDriverByName("GTiff").Create(str(source),width,height,1,gdal.GDT_Float32,options=["TILED=YES","COMPRESS=LZW"])
srs=osr.SpatialReference();srs.ImportFromEPSG(32614)
ds.SetProjection(srs.ExportToWkt());ds.SetGeoTransform((500000,3,0,4500000,0,-2))
ds.GetRasterBand(1).SetNoDataValue(-9999);ds.GetRasterBand(1).WriteArray(dem);ds=None
del dem,x,y
hydrology_rejected=None
if width*height*512>1024**3:
    try:
        compute_rrim(source,root/"must_not_allocate_global.tif",method="flow_accumulation_d8",tile_size=args.tile_size)
    except MemoryError:
        hydrology_rejected=True
    else:
        raise AssertionError("Large global hydrology bypassed the memory preflight")
    assert not (root/"must_not_allocate_global.tif").exists()
timings={}
for method in ("slope","geomorphons","rrim_plus"):
    start=time.perf_counter()
    compute_rrim(source,root/(method+".tif"),method=method,window=9,tile_size=args.tile_size)
    timings[method]=time.perf_counter()-start
    print(method,timings[method],flush=True)
start=time.perf_counter()
for invert,name in ((False,"positive"),(True,"negative")):
    compute_openness_raster(str(source),str(root/(name+".tif")),invert=invert,block_size=args.tile_size)
    print("classic openness",name,"complete",flush=True)
raster_math(str(root/"positive.tif"),str(root/"classic_diff.tif"),second_path=str(root/"negative.tif"))
timings["classic_openness_pair_and_difference"]=time.perf_counter()-start
ds=gdal.Open(str(root/"classic_diff.tif"))
assert (ds.RasterXSize,ds.RasterYSize)==(width,height)
assert ds.GetGeoTransform()==(500000,3,0,4500000,0,-2)
assert np.isnan(ds.GetRasterBand(1).ReadAsArray(hole_x+5,hole_y+5,1,1)[0,0]);ds=None
class Memory(ctypes.Structure):
    _fields_=[("cb",ctypes.c_ulong),("faults",ctypes.c_ulong),
              ("peak",ctypes.c_size_t),("working",ctypes.c_size_t),
              ("quota_peak_paged",ctypes.c_size_t),("quota_paged",ctypes.c_size_t),
              ("quota_peak_nonpaged",ctypes.c_size_t),("quota_nonpaged",ctypes.c_size_t),
              ("pagefile",ctypes.c_size_t),("peak_pagefile",ctypes.c_size_t)]
peak=None
if os.name=="nt":
    memory=Memory(); memory.cb=ctypes.sizeof(memory)
    ctypes.windll.kernel32.GetCurrentProcess.restype=ctypes.c_void_p
    handle=ctypes.windll.kernel32.GetCurrentProcess()
    ctypes.windll.psapi.GetProcessMemoryInfo.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_ulong]
    if ctypes.windll.psapi.GetProcessMemoryInfo(handle,ctypes.byref(memory),memory.cb):peak=memory.peak/1024**2
report=dict(shape=[height,width],pixels=height*width,cell_size_xy=[3,2],tile_size=args.tile_size,
            timings_seconds=timings,peak_working_set_mib=peak,classic_grid_and_nodata="pass",
            memory_gate_mib=args.memory_gate_mib,memory_gate_passed=peak is not None and peak<=args.memory_gate_mib,
            oversized_global_hydrology_rejected=hydrology_rejected,
            scope="synthetic bounded-tile Windows workload; not a regional production guarantee")
(root/"RESULT.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2)); print(root)
if peak is not None and peak>args.memory_gate_mib:raise RuntimeError("Benchmark memory gate exceeded")
