# MorphoDEM for QGIS

[Methods and references](../docs/METHODS.md) · [Métodos y referencias](../docs/METHODS.es.md)

<img src="icon.png" alt="MorphoDEM icon" width="64">

English | [Español](README.es.md)

The MorphoDEM Workbench plugin uses the NumPy and GDAL libraries supplied by QGIS. The ZIP includes the Python core. QGIS 3.44.12 on Windows is the tested host within the declared 3.28–3.99 range.

## Installation and workbench

Plugins → Manage and Install Plugins → Install from ZIP accepts the plugin archive. A source checkout produces the archive with the following command.

    python scripts/build_qgis_plugin.py --out-dir dist/qgis

Raster → MorphoDEM → MorphoDEM opens the panel. Project layer selects a single-band DEM with a projected CRS and matching horizontal and elevation units. Add product stores a snapshot of the parameters. Removing and adding a product replaces its settings. Each product uses the original DEM.

Run and add layers creates a separate run folder and loads completed layers. Run log records paths and errors. Save recipe exports portable JSON. Load recipe preserves resolution assumptions, which are checked against both pixel dimensions.

[Empty workbench](../docs/images/qgis_workbench_empty.png) · [Completed run](../docs/images/qgis_workbench_results.png) · [Processing toolbox](../docs/images/qgis_processing_toolbox.png) · [Geomorphons parameters](../docs/images/qgis_geomorphons_dialog.png)

Octagon earthworks in Newark, Ohio. The simple local relief model (SLRM, 31-pixel window) overlays multidirectional hillshade. The public-domain [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) lidar DEM was reprojected from WGS 84 (EPSG:4326) to WGS 84 / UTM zone 17N (EPSG:32617) at 1 m spacing.

## Processing and automation

The catalogue includes Gaussian SLRM, Hesse LRM with local interpolation at zero
crossings, signed three-scale MSTP, HAND and D8 Strahler stream order.

The provider ID is morphodem_rrim_suite. Its 64 tools comprise:

- 53 named methods with terrain_ followed by the method identifier;
- suite compute and folder compute;
- single/folder benchmarks;
- curvature, TPI/wetness and two geomorphon blocks;
- classic RRIM generation and RGB composition;
- run_recipe, shown as Run portable recipe in the **Batch, recipes and benchmarks** group.

The original ten tool IDs and indices of all 43 previous methods are retained
for existing models. Processing batches and Model Designer support repeatable jobs. Each recipe run requires a fresh output folder. The manifest records
input/output hashes and completion, cancellation or failure.

The ZIP contains AUTOMATION.md in English, AUTOMATION.es.md in Spanish,
recipe.schema.json and runnable examples. In a source checkout the guides are
in docs. Input/output paths and arbitrary Python code cannot be injected through
recipe parameters; the executor accepts explicit method and parameter names.

## Methods, memory and known limits

Relief visualization groups Local Dominance, Anisotropic Sky-View Factor,
Hillshade PCA, Multi-Scale Relief Model and VAT. All five use NumPy alone.
Hillshade PCA uses the whole DEM and a direction-dependent memory check. The
other four use pixel halos. Generic and batch Processing forms use
RELIEF_AZIMUTH for ASVF/VAT and MSRM_SCALES for MSRM.

**Slope and aspect** includes the two aspect components. **Curvature** covers five curvature measures. **Topographic position and roughness** groups local statistics. **Relief visualization** includes openness difference. **Landforms** groups the geomorphon models. Hydrology includes D8 SPI and STI on the filled DEM. STI requires metre units.
RRIM gradients use rectangular DEM spacing.

The seven core RRIM variants are experimental compositions and are separate from the
classic generator/composer. The legacy wetness proxy is distinct from TWI
computed using flow accumulation. Hydrology is an additional toolset and still
loads the entire DEM; block size does not limit its memory use.

Local products use block halos. Streamed RRIM uses global normalization and
retains disk stages. The GDAL fallback preserves the host's cache configuration.
No automatic vertical-unit conversion is performed.

The ZIP has been executed with real QGIS Processing and offscreen Qt widgets
using an isolated profile. Checks cover all 64 tools, synthetic numerical
comparisons, shared recipes, background tasks, categorized styles and unload.
The 0.5.2 checks also cover a public DEM, GDAL slope agreement, GRASS basic
geomorphon agreement, active-task unload and an extended synthetic tile workload.
Classic RRIM preserves rectangular grids and composes three RGB bands with an
internal validity mask directly, without a PNG/layout render. Full-grid work
uses a conservative memory preflight configured by MORPHODEM_MEMORY_LIMIT_MB
(1024 MiB by default). This is an estimate, not a hard process RAM ceiling.
Manual sessions, other platforms and broader independent scientific validation remain pending.
