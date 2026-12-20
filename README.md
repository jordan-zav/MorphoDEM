<p align="center"><strong>English</strong> · <a href="https://github.com/jordan-zav/MorphoDEM/blob/main/README.es.md">Español</a></p>

<div align="center">
  <img src="https://raw.githubusercontent.com/jordan-zav/MorphoDEM/main/docs/images/morphodem_logo.png" alt="MorphoDEM logo" width="112">

# MorphoDEM

**Relief, micro-relief and geomorphometry workbench for QGIS**

53 terrain methods · 64 Processing tools · Python API and CLI

[![Latest release](https://img.shields.io/github/v/release/jordan-zav/MorphoDEM?color=E06647&label=release)](https://github.com/jordan-zav/MorphoDEM/releases/latest)
[![PyPI](https://img.shields.io/pypi/v/morphodem?color=3775A9&label=PyPI)](https://pypi.org/project/morphodem/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25421849.svg)](https://doi.org/10.5281/zenodo.25421849)
[![QGIS 3.28+](https://img.shields.io/badge/QGIS-3.28%2B-589632?logo=qgis&logoColor=white)](https://plugins.qgis.org/plugins/morphodem/)
[![Methods: 53](https://img.shields.io/badge/methods-53-1f6feb)](https://github.com/jordan-zav/MorphoDEM/blob/main/README.md#method-catalogue-53-methods)
[![Dependencies: NumPy + GDAL](https://img.shields.io/badge/deps-NumPy%20%2B%20GDAL-0f766e)](https://github.com/jordan-zav/MorphoDEM/blob/main/README.md#installation)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-334155)](https://github.com/jordan-zav/MorphoDEM/blob/main/LICENSE)

</div>

> [!NOTE]
> MorphoDEM integrates the classic RRIM generator and block-wise RGB composer from [QGIS-RRIM](https://github.com/jordan-zav/QGIS-RRIM).

<p align="center">
  <img src="https://raw.githubusercontent.com/jordan-zav/MorphoDEM/main/docs/images/newark_30m_vs_1m.jpg" alt="Newark Octagon Earthworks: same 1 x 1 km site at 30 m Copernicus GLO-30 vs. 1 m USGS 3DEP LiDAR" width="100%">
  <br>
  <sub>Exact same 1 × 1 km footprint at <b>Newark Octagon Earthworks</b> (Ohio, USA · EPSG:32617). Top: 30 m Copernicus GLO-30 (34 × 34 px). Bottom: 1 m USGS 3DEP bare-earth LiDAR (1000 × 1000 px).</sub>
</p>

## How it works

The panel and Processing use NumPy and GDAL supplied by QGIS. The API and CLI share the same numerical core. Portable morphodem-recipe 1.0 JSON files preserve parameters. Each recipe run produces an input and output manifest.

Derivatives account for rectangular cells. Plan curvature returns zero where the squared gradient is below 10⁻⁶ and the neighborhood is valid. Horizon searches stop at NoData.

## Gallery (1 m USGS 3DEP LiDAR)

<p align="center">
  <img src="https://raw.githubusercontent.com/jordan-zav/MorphoDEM/main/docs/images/newark_octagon_panel.jpg" alt="Newark Octagon Earthworks 12-product MorphoDEM panel" width="100%">
  <br>
  <sub><b>Newark Octagon Earthworks</b> (Ohio, UNESCO World Heritage) · 12 products rendered at 1 m/px in pure NumPy.</sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/jordan-zav/MorphoDEM/main/docs/images/cahokia_mounds_panel.jpg" alt="Cahokia Monks Mound 12-product MorphoDEM panel" width="100%">
  <br>
  <sub><b>Cahokia Mounds — Monks Mound</b> (Illinois, UNESCO World Heritage) · 12 products rendered at 1 m/px in pure NumPy.</sub>
</p>

## Method Catalogue (53 methods)

[Methods and references](docs/METHODS.md) · [Métodos y referencias](docs/METHODS.es.md)

| Processing group | Methods and tools |
| --- | --- |
| **Relief visualization** | Hillshade · Multidirectional hillshade · Hillshade PCA · Sky-view factor · Anisotropic sky-view factor · Positive openness · Negative openness · Openness difference · Local dominance · Simple local relief model (SLRM) · Local relief model (Hesse) · Multi-scale relief model (MSRM) · Multi-scale topographic position (MSTP) · Visualization for archaeological topography (VAT) |
| **Red relief image map (RRIM)** | RRIM baseline · RRIM multiscale · RRIM anisotropic · RRIM anisotropic multiscale · RRIM structural · RRIM structural multiscale · RRIM plus · RRIM classic generator · RRIM classic RGB composer |
| **Slope and aspect** | Slope · Aspect · Northness · Eastness |
| **Curvature** | Profile curvature · Plan curvature · Tangential curvature · Mean curvature · Gaussian curvature · Curvature set (profile, plan, mean) |
| **Topographic position and roughness** | Topographic position index (TPI) · Deviation from mean elevation (DEV) · Local relief · Elevation standard deviation · Terrain ruggedness index (TRI) · Terrain ruggedness index (Riley) · Vector ruggedness measure (VRM) · Surface area ratio · TPI and wetness proxy |
| **Landforms** | Geomorphons · Geomorphon ternary pattern · Geomorphons, simplified (legacy) · Geomorphons, line of sight (10 forms) |
| **Hydrology** | Fill depressions · Flow direction (D8) · Flow accumulation (D8) · Flow accumulation (MFD) · Flow length (D8) · Drainage basins (D8) · Strahler stream order · Height above nearest drainage (HAND) · Topographic wetness index (D8) · Topographic wetness index (MFD) · Wetness proxy · Stream power index (D8) · Sediment transport index (D8) |
| **Batch, recipes and benchmarks** | Compute any method · Compute any method on a folder of DEMs · Run portable recipe · Benchmark methods · Benchmark methods on a folder of DEMs |

The seven core RRIM variants are experimental compositions. The two classic tools produce display layers and an RGB image.

## Installation

For the Python API and console tools, use Python 3.10 or newer. To install the release wheel, run **python -m pip install morphodem-1.1.0-py3-none-any.whl** in its download directory. From a checkout, run **python -m pip install .** or **python -m pip install ".[raster]"** for GeoTIFF I/O with Rasterio. The base package requires NumPy. The standalone commands are **morphodem-standalone** and **morphodem-gui** (Tk required for the GUI).

The [QGIS plugin repository](https://plugins.qgis.org/plugins/morphodem/) lists **MorphoDEM Workbench** under Plugins → Manage and Install Plugins. The [release ZIP](https://github.com/jordan-zav/MorphoDEM/releases/latest) also works with **Install from ZIP**. The plugin folder is named **morphodem**.

## Terrain Workbench in QGIS

**Raster → MorphoDEM → MorphoDEM** opens the panel. In **Products**, **Add product** records the selected method and parameters. **Run and add layers** processes each product from the original DEM.

![Local relief of the Newark Octagon over multidirectional hillshade](https://raw.githubusercontent.com/jordan-zav/MorphoDEM/main/docs/images/qgis_workbench_results.png)

Octagon earthworks in Newark, Ohio. The simple local relief model (SLRM, 31-pixel window) overlays multidirectional hillshade. The public-domain [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) lidar DEM was reprojected from WGS 84 (EPSG:4326) to WGS 84 / UTM zone 17N (EPSG:32617) at 1 m spacing.

[Empty workbench](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/images/qgis_workbench_empty.png) · [Completed run](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/images/qgis_workbench_results.png) · [Processing toolbox](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/images/qgis_processing_toolbox.png) · [Geomorphons parameters](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/images/qgis_geomorphons_dialog.png)

The **morphodem_rrim_suite** provider registers 53 individual methods, eight suite tools, two classic RRIM tools and one recipe runner. The [user guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/USER_GUIDE.md) covers inputs, outputs and Processing.

## Python and CLI

The library imports as **pymorphodem**. The installed console command is **morphodem**. From a source checkout, the equivalent command is **python -m pymorphodem.cli**. The [development guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/DEVELOPMENT.md) explains raster dependencies and the optional Rust development accelerator.

    morphodem validate-recipe --recipe examples/automation/terrain_recipe.json
    morphodem compute --dem dem.tif --out slrm.tif --method slrm --window 31 --tile-size 512
    morphodem run-recipe --recipe examples/automation/terrain_recipe.json --dem dem.tif --out-dir run_001

The [automation guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/AUTOMATION.md) describes portable recipes and manifests. Each run requires a fresh output directory.

## Validation and license

The declared QGIS range is 3.28–3.99. The [documented checks](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/LIMITATIONS.md) cover QGIS 3.44.12 on Windows. Full-grid hydrology uses a memory estimate with a default threshold of 1024 MiB, configurable through MORPHODEM_MEMORY_LIMIT_MB. The [scalability guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/SCALABILITY.md) explains the limits.

The gallery uses USGS 3DEP 1 m bare-earth LiDAR (public domain) and Copernicus DEM GLO-30 (© DLR / Airbus / ESA). The code uses [GPL-3.0-or-later](https://github.com/jordan-zav/MorphoDEM/blob/main/LICENSE).
