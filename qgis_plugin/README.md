# MorphoDEM for QGIS

<img src="icon.png" alt="MorphoDEM icon" width="64">

English | [Español](README.es.md)

MorphoDEM 1.0.0, formerly MorphoDEM, is a local release candidate. QGIS is the primary desktop interface. The ZIP
includes the Python core and uses QGIS's NumPy/GDAL stack; Rasterio and Rust
are optional. No dependency installer modifies the host interpreter.

## Install and open

Install the plugin ZIP through Plugins → Manage and Install Plugins → Install
from ZIP. Enable MorphoDEM, then open Raster → MorphoDEM → MorphoDEM. Restart QGIS when replacing an already loaded MorphoDEM version.

From a source checkout, build a ZIP with:

    python scripts/build_qgis_plugin.py --out-dir dist/qgis

Install the generated archive, not an archive of the whole repository.
The declared version range is QGIS 3.28–3.99. Testing used QGIS 3.44.12 on
Windows with Python 3.12. The candidate awaits manual review and publication.

## Workbench

Select a local single-band DEM with a projected CRS and matching horizontal
and elevation units. Choose a method, edit its parameters and click Add product.
Products preserve their parameter values when added; remove and add one again
to replace it. Each product uses the original DEM, not the preceding result.

Choose an output directory and click Run and add layers. A background task
creates a new run folder and loads completed products into the project.
Geomorphon classes receive a categorized legend. Run log lists results and
errors; Guide explains the workflow. Cancellation uses safe computation checkpoints.

Save recipe writes portable morphodem-recipe 1.0 JSON for the panel, API,
Processing or CLI. Load recipe also reads the two legacy formats. Imported
resolution assumptions and interpretation context are retained. Review pixel
scales before using the recipe with a different DEM resolution.

## Processing and automation

The catalogue includes Gaussian SLRM, Hesse LRM with local interpolation at zero
crossings, signed three-scale MSTP, HAND and D8 Strahler stream order.

The provider ID remains morphodem_rrim_suite. Its 64 tools comprise:

- 53 named methods with terrain_ followed by the method identifier;
- suite compute and folder compute;
- single/folder benchmarks;
- curvature, TPI/wetness and two geomorphon blocks;
- classic RRIM generation and RGB composition;
- run_recipe, shown as Run portable recipe in the Automation group.

The original ten tool IDs and indices of all 43 previous methods are retained
for existing models. Use Processing batches or Model Designer for repeatable
jobs. For recipes, choose a new output folder for each run. The manifest records
input/output hashes and completion, cancellation or failure.

The ZIP contains AUTOMATION.md in English, AUTOMATIZACION.md in Spanish,
recipe.schema.json and runnable examples. In a source checkout the guides are
in docs. Input/output paths and arbitrary Python code cannot be injected through
recipe parameters; the executor accepts explicit method and parameter names.

## Methods, memory and known limits

Relief visualization groups Local Dominance, Anisotropic Sky-View Factor,
Hillshade PCA, Multi-Scale Relief Model and VAT. All five use NumPy alone.
Hillshade PCA uses the whole DEM and a direction-dependent memory check. The
other four use pixel halos. Generic and batch Processing forms use
RELIEF_AZIMUTH for ASVF/VAT and MSRM_SCALES for MSRM.

Geomorphometry includes tangential and Gaussian curvature, northness, eastness,
VRM, DEV, elevation standard deviation, surface area ratio and openness difference.
Hydrology includes D8 SPI and STI on the filled DEM. STI requires metre units.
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
