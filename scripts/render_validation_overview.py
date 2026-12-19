"""Export a scientific overview of the real public DEM integration outputs."""
import argparse
from pathlib import Path
import numpy as np
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--run",type=Path,required=True)
args=parser.parse_args()
root=args.run/"public_dem"
def read(name):
    with rasterio.open(root/name) as ds: return ds.read(1,masked=True)
fig,axes=plt.subplots(2,2,figsize=(12,10),constrained_layout=True)
for ax,name,title,cmap in zip(axes.flat[:3],("projected_dem.tif","slope.tif","geomorphons.tif"),
    ("Public elevation example · EPSG:32614 · 90 m","Slope (degrees)","Geomorphons · basic mode"),
    ("terrain","viridis","tab10")):
    art=ax.imshow(read(name),cmap=cmap);ax.set_title(title);fig.colorbar(art,ax=ax,shrink=.7)
with rasterio.open(root/"classic_rgb.tif") as ds:
    rgb=ds.read().transpose(1,2,0)
    alpha=ds.dataset_mask()
axes.flat[3].imshow(np.dstack([rgb,alpha]));axes.flat[3].set_title("Classic RRIM · direct RGB with validity mask")
for ax in axes.flat:ax.set_axis_off()
fig.suptitle("MorphoDEM 0.5.2 — public DEM integration outputs",fontsize=16)
fig.savefig(args.run/"public_dem_overview.png",dpi=150)
fig.savefig(args.run/"public_dem_overview.pdf")
print(args.run/"public_dem_overview.png")
