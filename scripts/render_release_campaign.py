"""Create exportable figures from the three public release-validation datasets."""
import argparse
import json
from pathlib import Path
import numpy as np
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--campaign",type=Path,required=True)
args=parser.parse_args()
fig,axes=plt.subplots(3,4,figsize=(16,13),constrained_layout=True)
forms_cmap=ListedColormap(["#ccc","#a50026","#d73027","#f46d43","#fdae61","#ffffbf","#abd9e9","#74add1","#4575b4","#313695"])
for row,case in enumerate(("lowland","andes","himalaya")):
    root=args.campaign/case
    report=json.loads((root/"RESULT.json").read_text())
    for col,(filename,title,cmap) in enumerate((("real_dem_with_voids.tif","Elevation / m","terrain"),
        ("slope.tif","Slope / degrees","viridis"),("geomorphons.tif","Geomorphons / 10 classes",forms_cmap))):
        with rasterio.open(root/filename) as ds:array=ds.read(1,masked=True)
        kwargs=dict(norm=BoundaryNorm(np.arange(.5,11.5),10)) if col==2 else {}
        image=axes[row,col].imshow(array,cmap=cmap,**kwargs)
        axes[row,col].set_title(f"{case.capitalize()} · {title}")
        fig.colorbar(image,ax=axes[row,col],shrink=.6)
    with rasterio.open(root/"classic_rgb.tif") as ds:
        rgb=ds.read().transpose(1,2,0);mask=ds.dataset_mask()
    axes[row,3].imshow(np.dstack([rgb,mask]));axes[row,3].set_title(f"{case.capitalize()} · classic RRIM RGB")
    for ax in axes[row]:ax.set_axis_off()
fig.suptitle("MorphoDEM · QGIS 3.44.12 Windows · public DEM release checks\nOriginal rasters preserved; intentional NoData holes added in separate copies",fontsize=15)
fig.savefig(args.campaign/"public_dem_campaign.png",dpi=150)
fig.savefig(args.campaign/"public_dem_campaign.pdf")
print(args.campaign/"public_dem_campaign.png")
