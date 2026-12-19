# MorphoDEM

<img src="docs/images/morphodem_logo.png" alt="MorphoDEM logo" width="96">

**Terrain analysis and multiscale relief visualization in QGIS.**

English | [Español](README.es.md)

MorphoDEM, formerly MorphoDEM, is a QGIS plugin for exploring digital elevation models
(DEMs). Select a project layer, prepare terrain products, save a reusable recipe
and add the results to your map. The same Python core powers the dock, Processing,
the Python API and command-line automation.

**QGIS plugin 1.0.0 local release candidate · Core 0.1.0 · GPL-3.0-or-later**

![Historical MorphoDEM 0.5.0 workbench with a synthetic DEM](docs/images/qgis_workbench_0.5.0.png)

## Install

Install a MorphoDEM plugin ZIP using **Plugins → Manage and Install Plugins →
Install from ZIP** in QGIS. Enable MorphoDEM, then open **Raster → MorphoDEM →
MorphoDEM** or its toolbar button.

If you have a source checkout rather than a ZIP, build one from the repository
root with Python 3.10 or newer:

    python scripts/build_qgis_plugin.py --out-dir dist/qgis

Install the generated ZIP, not an archive of the entire repository. The ZIP
contains the Python core, both language guides, recipe schema and examples.
Building this ZIP uses the Python standard library; it does not compile Rust.
Generated archives are local artifacts and are excluded from Git.

The plugin uses NumPy and GDAL supplied by QGIS. Rasterio is optional; the native
GDAL adapter handles raster I/O when Rasterio is absent. No dependency installer
changes the QGIS interpreter. Restart QGIS after replacing an already loaded
MorphoDEM version.

The declared range is **QGIS 3.28–3.x**. Integration has been checked on **QGIS
3.44.12, Windows, Python 3.12**. Other platforms and versions still need testing.
The 1.0.0 candidate awaits manual review and publication.

## Start with a DEM

1. Add a local, single-band DEM to your QGIS project. Use a projected CRS,
   a north-up grid and matching horizontal and elevation units.
2. Select it in the workbench and choose a method and its parameters.
3. Click **Add product** for each desired result. Every product uses the original
   DEM; the list does not chain derivatives together.
4. Choose an output directory and click **Run and add layers**.
5. Review the added layers, metadata and **Run log**. Geomorphon classes receive
   a categorized legend.

Each panel run creates a new folder with GeoTIFFs, metadata sidecars and JSON run
manifests. Completed outputs are retained on failure or cancellation. Cancellation
uses cooperative tile, direction and hydrology checkpoints. Interrupted products
are staged separately and do not replace a prior complete destination.

## Tools

| Family | Included products |
| --- | --- |
| Relief visualization | Classic RRIM generator and RGB composer; seven experimental RRIM variants |
| Microrelief (NumPy) | Local Dominance, Anisotropic Sky-View Factor, Hillshade PCA, Multi-Scale Relief Model and Visualization for Archaeological Topography |
| Illumination and openness | Hillshade, multidirectional hillshade, positive/negative openness, openness difference and sky-view factor |
| Terrain derivatives | Slope, aspect, northness, eastness, surface area ratio and profile/plan/mean/tangential/Gaussian curvature |
| Local terrain context | TPI, normalized TPI (DEV), elevation standard deviation, VRM, local relief, Riley TRI and a wetness proxy |
| Terrain forms | Ten-class line-of-sight geomorphons, canonical patterns and a separate legacy simplified model |
| Additional hydrology | Depression filling, D8/MFD accumulation and TWI, D8 direction, outlet basins, flow length, stream power (SPI) and sediment transport (STI) |

The catalogue includes Gaussian SLRM, Hesse LRM with local interpolation at zero
crossings, signed three-scale MSTP, HAND and D8 Strahler stream order.

Processing exposes **64 tools**, including the 53 shared methods as individual algorithms
and 11 suite, block, classic RRIM, benchmark and recipe tools. They can be used
in batch jobs and Model Designer. Existing provider and algorithm identifiers
are retained, including the previous 43 method indices.

## Automate the same workflow

A portable JSON recipe works in the panel, Processing, CLI and Python API.
Older panel and recommendation recipes remain readable. For example, in the
QGIS Python console with MorphoDEM enabled:

    import processing

    result = processing.run("morphodem_rrim_suite:run_recipe", {
        "INPUT_DEM": "/path/to/dem.tif",
        "RECIPE": "/path/to/terrain.json",
        "OUT_DIR": "/path/to/results/run_001",
    })

Use a fresh output directory for each recipe execution. See the
[automation guide](docs/AUTOMATION.md) for Python, CLI, legacy formats,
cancellation, manifests and runnable examples.

## Scientific status and limits

- Windows and scales are in pixels. Elevation units are not inferred or
  converted; confirm that they match the horizontal units.
- Local products use blocks with halos. Experimental RRIM uses global
  normalization with retained scratch rasters. Hydrology still needs the full
  DEM in memory, even when a block size is requested. Hillshade PCA also uses the whole grid.
- The seven experimental RRIM variants use DEM spacing for gradients and pixel
  windows for focal statistics. The classic generator and composer are separate tools.
- Profile, plan and mean curvature return zero at valid near-flat cells. Missing
  cells interrupt openness and sky-view rays. STI requires metres.
- Geomorphons implements the documented basic comparison, not all GRASS options.
  Basic-mode agreement was checked against GRASS 8.5 on a public DEM; this does
  not establish agreement for every GRASS option or field accuracy.

The source suite and real-host regressions are recorded in [Status](docs/STATUS.md), with **9 optional Rust tests skipped**
because the extension was absent from that checkout. Real QGIS tests used an
isolated profile and offscreen Qt widgets. The 1.0.0 synthetic smoke covers all 54
tools and shared recipes. Earlier checks used a public elevation dataset and
independent GDAL/GRASS comparisons.
Classic RRIM now preserves the input grid and writes masked RGB directly,
without a PNG/layout render. These checks are not field validation.

## Documentation and development

- [User guide](docs/USER_GUIDE.md)
- [Automation and recipes](docs/AUTOMATION.md)
- [Geomorphon method and classes](docs/GEOMORPHONS.md)
- [Memory, tiling and optional hydrology](docs/SCALABILITY.md)
- [Development and packaging](docs/DEVELOPMENT.md)
- [Documentation index](docs/README.md) · [Documentación en español](docs/README.es.md)

QGIS is the primary desktop interface. The API and CLI remain available for
automation; the standalone GUI is retained as a secondary compatibility
interface. Rust accelerates selected kernels in the optional Python package.
See [LICENSE](LICENSE) for software licensing.
