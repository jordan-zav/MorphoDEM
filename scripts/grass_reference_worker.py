"""Worker executed by GRASS --exec, with an isolated temporary mapset."""
import json
from pathlib import Path
import sys
import numpy as np
from osgeo import gdal
import grass.script as gs

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core_py.morphodem_core.geomorphons import geomorphons

source,root=Path(sys.argv[1]),Path(sys.argv[2])
gs.run_command("r.in.gdal",input=str(source),output="dem",quiet=True)
gs.run_command("g.region",raster="dem")
ds=gdal.Open(str(source)); band=ds.GetRasterBand(1)
dem=band.ReadAsArray().astype(np.float32); dem[band.GetMaskBand().ReadAsArray()==0]=np.nan
gt=ds.GetGeoTransform(); ds=None
matrix="--matrix" in sys.argv
reports=[]
for number,(radius,skip,flat) in enumerate(((4,0,1),(8,0,1),(8,1,3)) if matrix else ((4,0,1),)):
    forms=f"forms{number}"
    gs.run_command("r.geomorphon",elevation="dem",forms=forms,search=radius,skip=skip,flat=flat,
                   dist=0,comparison="anglev1",quiet=True)
    reference=root/f"grass_geomorphons_{number}.tif"
    gs.run_command("r.out.gdal",input=forms,output=str(reference),type="Float32",format="GTiff",quiet=True)
    actual=geomorphons(dem,radius=radius,flatness_deg=flat,skip=skip,cell_size=(abs(gt[5]),abs(gt[1])))
    ds=gdal.Open(str(reference)); band=ds.GetRasterBand(1)
    expected=band.ReadAsArray(); valid=(band.GetMaskBand().ReadAsArray()!=0)&np.isfinite(actual)
    edge=radius+1
    valid[:edge,:]=False;valid[-edge:,:]=False;valid[:,:edge]=False;valid[:,-edge:]=False
    if matrix:
        # Compare complete horizons, rather than conflating the separate NoData policies.
        padded=np.pad(~np.isfinite(dem),radius,constant_values=True)
        nearby_void=np.lib.stride_tricks.sliding_window_view(padded,(2*radius+1,2*radius+1)).any(axis=(-2,-1))
        valid &= ~nearby_void
    match=actual[valid]==expected[valid]
    report=dict(reference="GRASS r.geomorphon",version=gs.version(),search_cells=radius,skip=skip,flat_degrees=flat,
                comparison="anglev1",extended_correction=False,cells=int(valid.sum()),
                agreement=float(match.mean()),disagreements=int((~match).sum()),
                source=str(source),scope="basic mode, square metric pixels, complete interior horizons")
    reports.append(report)
    np.savez_compressed(root/f"comparison_arrays_{number}.npz",actual=actual,expected=expected,valid=valid)
report=dict(status="pass" if all(r["disagreements"]==0 and r["cells"]>0 for r in reports) else "fail",configurations=reports) if matrix else reports[0]
(root/"comparison.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
if matrix and report["status"]!="pass":raise RuntimeError("GRASS release matrix disagrees; see comparison.json")
