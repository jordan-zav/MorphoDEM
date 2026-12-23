# MorphoDEM user guide

[Methods and references](METHODS.md) · [Métodos y referencias](METHODS.es.md)

English | [Español](USER_GUIDE.es.md)

## Installation and input

The [plugin ZIP](https://github.com/jordan-zav/MorphoDEM/releases/latest) installs through Plugins → Manage and Install Plugins → Install from ZIP. The [build guide](DEVELOPMENT.md) covers installation from source. QGIS supplies NumPy and GDAL. Restarting QGIS after an upgrade reloads the bundled core. The declared range is 3.28–4.99. Testing covered QGIS 3.44.12 and 4.4.1 on Windows.

The input is a local single-band DEM, preferably a GeoTIFF with a NoData mask. Physical derivatives require a north-up, unrotated projected grid with matching horizontal and elevation units. A geographic DEM requires reprojection. Assigning a CRS alone leaves coordinates unchanged. Vertical units and datum require independent verification.

## Terrain Workbench

**Raster → MorphoDEM → MorphoDEM** opens the dock. **Project layer** lists project rasters. The panel opens at **Relief visualization → Hillshade**. Hovering over the summary displays the formula and full references.

![Empty panel before selection of a DEM](images/qgis_workbench_empty.png)

1. The DEM is selected under **Input DEM**. The dimensions, CRS and pixel spacing appear below it.
2. In **Products**, **Multidirectional hillshade** and **Simple local relief model (SLRM)** (window 31) under **Relief visualization** are added separately with **Add product**. Each entry preserves its parameters and uses the original DEM. Removing and adding an entry updates its settings. An empty list runs the current selection.
3. **Save recipe** writes portable JSON. **Load recipe** also accepts earlier formats. A resolution assumption applies to both axes. Pixel windows represent different physical distances at different resolutions.
4. With an output folder selected, **Run and add layers** starts a background task. **Run log** shows completed paths and errors. Cancellation takes effect at safe checkpoints and preserves finished products.

![Local relief of the Newark Octagon over multidirectional hillshade](images/qgis_workbench_results.png)

Octagon earthworks in Newark, Ohio. The simple local relief model (SLRM, 31-pixel window) overlays multidirectional hillshade. The public-domain [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) lidar DEM was reprojected from WGS 84 (EPSG:4326) to WGS 84 / UTM zone 17N (EPSG:32617) at 1 m spacing.

## Processing

**Processing → Toolbox → MorphoDEM → Landforms → Geomorphons** opens the single-product dialog. Processing lists 75 individual methods and 14 fixed tools (89 total), including MSTP RGB, Relief Blend RGB and Swath Profile.

In Relief visualization, **Multi-scale topographic position RGB** creates a masked 8-bit RGB image. Red shows broad position, green meso position and blue local position. The Workbench also categorizes TPI landforms when adding the output layer.

![Landforms and Slope and aspect groups expanded](images/qgis_processing_toolbox.png)

![Geomorphons input and output settings](images/qgis_geomorphons_dialog.png)

The example uses a 9-pixel window, 1° flatness and zero skipped inner steps. Tile size 0 selects the full grid. The [geomorphons guide](GEOMORPHONS.md) explains the physical search distance and NoData. The two-output tool **Geomorphons, line of sight (10 forms)** also writes the ternary pattern.

## Output folder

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
[memory and tiling](SCALABILITY.md) and [known limitations](LIMITATIONS.md).



## Array conventions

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

## Presets and output styling

Choose one of the four Workbench presets and click **Load preset** to replace the product list. Archaeological microrelief combines MDOW, SLRM, Local Dominance, VAT and sky-view factor. Structural lineaments combines MDOW, strike, coherence, anisotropic sky-view factor and unsphericity. Landforms and slopes combines slope, TPI landforms, geomorphons, convergence and RSP. Regional geomorphology combines MDOW, MSTP, VRM, local hypsometry, HAND and MFD wetness.

A metric projected DEM scales target windows with its pixel size (geometric mean of both dimensions). Presets use odd windows of 3–101 pixels, with pixel defaults when the physical resolution is unavailable. **Apply perceptual styling** is on by default for finished QGIS layers. It uses discrete classes, zero-centred diverging colours, cyclic angles, grayscale for illumination or sequential colours. Continuous ranges use sampled P2–P98 where appropriate. Style changes affect display only.

To open an externally generated result with the same symbology in QGIS, use --write-qml with compute, compute-batch or run-recipe, or call write_qml_style in Python. Keep the .qml beside the single-band GeoTIFF with the same base name. You can also load it from Layer Properties → Symbology → Style → Load Style.

## Swath profiles and cartographic RGB

Open **Swath topographic profile** under **Topographic position and roughness**. Supply a projected metre DEM, a vector line, a total swath width and an optional bin step. Processing reprojects the first valid connected line to the DEM and accumulates distance along its segments. The CSV includes occupied bins with count, quartiles, mean, extremes, population standard deviation and relief.

Under **Relief visualization**, **Multi-layer relief blend RGB** modulates cool and warm SLRM colours by SVF and MDOW illumination. Use fixed SLRM contrast to process blocks. The GeoTIFF has three byte channels and an internal mask. **Multi-scale topographic position RGB** shows signed broad, meso and local scales separately. [CLI and Python examples](AUTOMATION.md)
