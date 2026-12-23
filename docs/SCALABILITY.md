# Memory, block processing and hydrology

English | [Español](SCALABILITY.es.md)

Most MorphoDEM methods work on blocks of the DEM, so a block size bounds the working memory of a single product. Hillshade PCA and the hydrology tools need the whole grid. A block size is never a limit on the total memory of the process.

## Local terrain products

Block processing reads each window with a method-specific halo. Derivatives, focal statistics, relief visualizations and geomorphon searches read enough surrounding cells to reproduce the full-grid result. Raster edges stay real edges; internal block boundaries are not treated as DEM boundaries.

Working memory depends on the block size, the halo and the number of arrays held at once. Large windows can still need substantial memory. Python, GDAL, the optional Rust kernels, open datasets and host caches add to the total.

Local dominance, anisotropic sky-view factor, MSRM and VAT use block halos. Hillshade PCA loads the whole grid, and its memory estimate grows with the number of directions.

## Globally normalized RRIM

The seven experimental RRIM variants run several windowed passes. Intermediate components are written to disk, their ranges are collected over the whole DEM, and one normalization range is applied everywhere. This avoids stretching each block independently.

    morphodem compute --dem dem.tif --out outputs/rrim.tif --method rrim_plus --window 15 --tile-size 512 --scratch-dir scratch/rrim

A tile size of zero requests full-array processing. The Processing tools Compute any method and Compute any method on a folder of DEMs accept a scratch directory. Otherwise MorphoDEM uses the folder in the MORPHODEM_SESSION_DIR environment variable, if set, or the system temporary folder.

Scratch storage can grow to several times the input size. Each run creates a unique stage folder whose stages and pipeline.json are kept for review. The pipeline manifest records the inputs and outputs of each operation, halos, global ranges, the largest window read and whether the run completed or failed.

With Rasterio, streamed evaluation requests a 32 MiB GDAL cache. The native GDAL backend keeps the cache settings of the host, such as QGIS. Neither backend sets an exact limit on process memory. Setting MORPHODEM_RASTER_BACKEND to gdal forces the native GDAL backend.

## Hydrology

MorphoDEM hydrology supports morphological interpretation on moderate grids. For large catchments or full hydrological analysis, use [WhiteboxTools](https://github.com/jblindsay/whitebox-tools), [GRASS GIS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html) (r.watershed, r.fill.dir, r.stream.*), [SAGA GIS](https://saga-gis.sourceforge.io/en/index.html) or [TauDEM](https://hydrology.usu.edu/taudem/taudem5/).

Hydrology tools and Hillshade PCA load the whole grid. Before computing, a conservative working-set estimate (512 bytes per cell for hydrology) is compared with a budget of 1024 MiB by default, configurable through MORPHODEM_MEMORY_LIMIT_MB. A rejected run is not converted to block processing. Available RAM should be checked before raising the budget; the estimate is not an exact limit on resident memory.

In the **QGIS Workbench**, exceeding this budget opens an interactive RAM dialog showing a stacked bar chart of currently used system RAM, the estimated working-set and remaining free RAM, with an option to raise the limit for the run or current QGIS session and retry immediately.

To raise the limit manually from **QGIS → Plugins → Python Console** (current session only):

    import os; os.environ["MORPHODEM_MEMORY_LIMIT_MB"] = "4096"

To set it permanently in QGIS, open **Settings → Options → System → Environment**, add `MORPHODEM_MEMORY_LIMIT_MB` with value `4096` and restart QGIS. For low-RAM computers, prefer windowed products such as Multidirectional hillshade or MDOW hillshade.

Cancellation checkpoints run during depression filling and routing, and interrupted products never replace a completed output.

| Method | Convention |
| --- | --- |
| fill_depressions | Priority-Flood filling of closed depressions |
| flow_direction_d8 | 0 outlet; 1 N, 2 NE, 3 E, 4 SE, 5 S, 6 SW, 7 W, 8 NW |
| flow_accumulation_d8 | Contributing cells, including the cell itself |
| flow_accumulation_mfd | Fractional contributing cells, including the cell itself |
| flow_length_d8 | Downstream distance to the outlet, in horizontal CRS units |
| drainage_basins_d8 | D8 outlet labels starting at 1, in row-major outlet order |
| stream_order_strahler | Strahler order of cells whose accumulation reaches the stream threshold (default 50); other cells are 0 |
| hand | Height above the first downstream stream cell, in elevation units; streams are 0 |
| twi_d8, twi_mfd | Topographic wetness index from D8 or MFD contributing area and filled-DEM slope |
| spi_d8 | Logarithm of the stream power index from D8 specific area and slope |
| sti_d8 | Dimensionless sediment transport index from the same area and slope, in metres |

Routing fills depressions with Priority-Flood. D8 chooses the steepest descending neighbour; MFD weights descending neighbours by slope to the power 1.1 and normalizes their contributions. Flats drain along the flood parent tree. Raster edges and NoData holes act as open outlets. This deterministic treatment does not locate real channels.

Both wetness indices use a contour width of the square root of the pixel area and a minimum slope tangent of 1e-6. The implementations are not claimed to match every option of SAGA GIS or RichDEM; their [flow metrics](https://richdem.readthedocs.io/en/latest/flow_metrics.html) and [flow accumulation](https://saga-gis.sourceforge.io/saga_tool_doc/9.9.1/ta_hydrology_1.html) documentation give context.

Float32 outputs lose exact integer counts above 2^24, and runs that would produce too many basin labels are rejected to avoid label collisions. Vector stream networks and basin delineation from external pour points are not implemented.

## Recipes

Recipes validate methods, parameters and the actual raster resolution before computing. Manifests record input and output hashes and check the source again at the end. [Automation](AUTOMATION.md) describes cancellation, failures and reserved folders.

The automated tests compare block and full-grid results, including NoData and raster edges. These are numerical checks, not regional performance measurements or field validation. [Tested scope and limitations](LIMITATIONS.md) lists the tested platform.
