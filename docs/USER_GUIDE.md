# MorphoDEM user guide

See [Español: guía del complemento](../qgis_plugin/README.es.md) for the Spanish
installation and workbench guide.

## Installation

Use the local 1.0.0 candidate plugin ZIP. If working from source, run the packaging
command in the project README; generated archives live in dist/qgis and are
excluded from Git. In QGIS, select Plugins → Manage and Install Plugins → Install
from ZIP, choose the archive and enable MorphoDEM. This follows QGIS's
[documented plugin installation workflow](https://docs.qgis.org/3.44/en/docs/user_manual/plugins/plugins.html).

The package includes its Python core. It uses NumPy and either Rasterio or the
native GDAL bindings supplied by QGIS. It does not install Python packages or
require a Rust toolchain. Restart QGIS if an older MorphoDEM core was loaded.
The declared range is QGIS 3.28–3.x; the tested installation is QGIS 3.44.12 on
Windows, Python 3.12. QGIS 4 is outside the declared range.

## Prepare the DEM

Use a local single-band elevation raster, preferably GeoTIFF. Check:

- valid projected CRS and a north-up, unrotated grid;
- horizontal/elevation units that match, such as metres/metres;
- a resolution appropriate to the landform you want to examine;
- an explicit NoData value or mask and sensible raster bounds.

Assigning a CRS label does not reproject coordinates. Reproject a geographic
longitude/latitude DEM to an appropriate projected CRS before calculation.
MorphoDEM does not infer a vertical datum or convert vertical units, and it does
not distinguish intended units from plausible-looking numeric values.

## Prepare products

Open Raster → MorphoDEM → MorphoDEM. Select the project layer
under Input DEM. Choose a category and method. Geomorphometry, RRIM and Terrain
forms are the main categories; Hydrology is an additional toolset.

Only parameters relevant to the selected method are shown. Window and scale
sizes are pixels, not metres. The geomorphon window is a diameter; its search
radius is approximately half that window, with the documented physical-distance
rule. Use block size to control local processing windows, not as a guarantee of
total process memory. Hydrology still requires a complete grid.

Click Add product to snapshot the current parameters. Change the method or
parameters and add another product if needed. To replace a queued product,
remove it and add a new one. Each product uses the source DEM; products are not
a sequential filter stack. If the list is empty, Run uses the current selection.

Save recipe exports a reusable JSON document. Load recipe accepts current and
legacy formats. Imported resolution assumptions are retained; an incompatible
DEM causes execution to fail rather than silently changing the recipe.

## Run and inspect

Choose an output directory and click Run and add layers. The panel creates a
uniquely named run folder and processes the products in a background QGIS task.
Completed products are loaded into the project. Ten-class geomorphon layers
receive a categorized renderer; other products use their default raster display.

| File | Purpose |
| --- | --- |
| Numbered method GeoTIFFs | Core numerical products |
| Matching .tif.meta.json files | Method, effective parameters, grid shape and processing mode |
| recipe_run_manifest.json | Recipe, input validation, hashes, completed products and status |
| workflow.json | Panel compatibility view of the run manifest |
| recipe_run.reservation.json | Exclusive reservation of that recipe output folder |

The classic RRIM tools are separate legacy workflows and may produce different
intermediate/display artifacts. Experimental RRIM stages may occupy several
times the DEM's storage; inspect the recorded scratch directory and pipeline.json.
They are retained for review.

Run log shows paths and errors. Cancellation waits for the current product and
stops before the next. Completed products are retained. A cancelled or failed
manifest does not mean the full requested workflow completed.

## Troubleshooting

| Symptom | Check or action |
| --- | --- |
| No layer in the selector | Add a raster to the project and select a valid one-band DEM |
| Geographic/rotated grid rejected | Reproject to a suitable north-up projected grid |
| Recipe pixel-size mismatch | Review both raster axes and the recipe's pixel_size_m assumption |
| NoData fringe or empty geomorphon edges | Each of the eight search rays needs valid samples; inspect holes and radius |
| Memory remains high with hydrology | Those methods still use full-grid memory; block size does not change routing requirements |
| High disk use with RRIM | The globally normalized pipeline retains intermediate rasters |
| Existing recipe output rejected | Use a new folder; do not share one recipe output folder between jobs |
| Cancellation appears delayed | Cancellation is cooperative at tile, direction and hydrology checkpoints; a native operation may finish first |
| Old behavior after replacing the plugin | Restart QGIS to unload the previous bundled modules |
| Full-grid memory estimate exceeds the limit | Use tiles for local products, a smaller DEM for hydrology, or review available RAM before changing MORPHODEM_MEMORY_LIMIT_MB |

See [automation](AUTOMATION.md), [method details](GEOMORPHONS.md),
[memory and tiling](SCALABILITY.md) and [known issues](STATUS.md).



## Array conventions for the 1.0.0 additions

Use the method identifiers below with compute_rrim_array(dem, method=..., window=...,
cell_size=(dy, dx)). Array spacing defaults to (1, 1). Raster inputs take spacing
from a north-up projected grid for physical derivatives. The same identifiers
work in the CLI compute and compute-batch commands, the workbench and Processing.
The seven experimental RRIM methods use spacing for gradients and pixels for windows.

| Methods | Parameters and interpretation |
| --- | --- |
| curvature_tangential, curvature_gaussian | 3×3 derivatives. Tangential curvature has inverse-length units and is positive on divergent slopes. Gaussian curvature has inverse-square-length units and is negative on saddles. |
| northness, eastness | Cosine and sine of downslope compass aspect. Flat cells are undefined. |
| vrm | Local window of unit surface normals. The index runs from zero to one. |
| dev, elevation_std | Local window in pixels. DEV standardizes elevation relative to the local mean. Elevation standard deviation uses the DEM elevation units. |
| surface_area_ratio | Local surface area divided by horizontal area. A flat surface has a ratio of one. |
| openness_difference | Half the difference of positive and negative openness, in degrees. Search radius is half the pixel window, rounded down. NoData stops rays. |
| spi_d8, sti_d8 | Whole-grid D8 accumulation and slope on the filled DEM. STI uses metre units for spacing and elevation. |
| local_dominance | Mean signed angle atan2(neighbour − centre, physical distance), along distinct rounded offsets inside the pixel ring. Inner/outer radii default to 10/20 pixels. NoData and raster edges stop rays. |
| anisotropic_svf | Mean of 1 − sin(max(horizon, 0)), weighted by 0.5 × (1 + cos(2 × (direction − azimuth))) and normalized over finite horizons. |
| hillshade_pca | Thin SVD on centred hillshades at evenly spaced azimuths. PC1 is oriented towards the mean hillshade and scaled over the full grid. Constant inputs yield NoData. |
| msrm | Mean of DEM minus focal means at odd windows (5, 11 and 21 pixels by default). Any contributing NoData invalidates the result. |
| vat | Equal-weight grayscale sum of hillshade/255, 1 − slope/90, positive openness/180 and SVF. The fixed ranges permit tiled processing. |
| slrm | DEM minus a circular Gaussian with valid-sample renormalization. Radius is half the odd window in units of the shorter cell dimension, rounded down in pixels. Sigma is half the radius. |
| lrm_hesse | DEM minus a trend through subcell zero crossings of the Gaussian residual. Local inverse squared distance uses the same physical radius. The Gaussian trend fills locations without crossing anchors. |
| mstp | Signed DEV of greatest magnitude across three odd pixel windows, default 5, 11 and 21. Ties use the first scale. Invalid scales are ignored per cell. |
| hand | Filled elevation minus elevation of the first stream cell reached downstream. Heights are nonnegative and use elevation units. Unconnected cells are NoData. |
| stream_order_strahler | Strahler order on the same D8 network. Valid cells outside the network are zero. Source NoData stays NaN. |

Local Dominance, ASVF, Hillshade PCA and VAT default to 16 directions.
ASVF and VAT default to 315° azimuth and use window // 2 as radius. PCA and
VAT default to 45° altitude and z_factor=1 for the hillshade. The NumPy formulas
are inspired by RVT. [RVT by ZRC SAZU](https://iaps.zrc-sazu.si/en/rvt).

HAND and Strahler both use Priority-Flood and default to 50 contributing cells
including the stream cell itself. Set stream_threshold in compute_rrim_array,
compute_rrim, compute_rrim_batch or a recipe product's parameters. Use
--stream-threshold with CLI compute and compute-batch, or STREAM_THRESHOLD in
Processing. Both methods require whole-grid hydrology.

The local trend and signed scale selection follow [Hesse (2010)](https://doi.org/10.1002/arp.374)
and [Lindsay et al. (2015)](https://doi.org/10.1016/j.geomorph.2015.05.025).
