<p align="center"><strong>English</strong> · <a href="README.es.md">Español</a></p>

<div align="center">
  <img src="docs/images/morphodem_logo.png" alt="MorphoDEM logo" width="112">

# MorphoDEM

**Relief, micro-relief and geomorphometry workbench for QGIS**

53 terrain methods · 64 Processing tools · Pure NumPy · Zero extra dependencies · Headless Python API & CLI

[![Release v1.0.1](https://img.shields.io/github/v/release/jordan-zav/MorphoDEM?color=E06647&label=release)](https://github.com/jordan-zav/MorphoDEM/releases/latest)
[![QGIS 3.28+](https://img.shields.io/badge/QGIS-3.28%2B-589632?logo=qgis&logoColor=white)](https://plugins.qgis.org/plugins/morphodem/)
[![Methods: 53](https://img.shields.io/badge/methods-53-1f6feb)](#method-catalogue-53-methods)
[![Dependencies: NumPy + GDAL](https://img.shields.io/badge/deps-NumPy%20%2B%20GDAL-0f766e)](#installation)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-334155)](LICENSE)

</div>

> [!NOTE]
> MorphoDEM integrates the classic RRIM generator and block-wise RGB composer from [QGIS-RRIM](https://github.com/jordan-zav/QGIS-RRIM).

<p align="center">
  <img src="docs/images/newark_30m_vs_1m.jpg" alt="Newark Octagon Earthworks: same 1 x 1 km site at 30 m Copernicus GLO-30 vs. 1 m USGS 3DEP LiDAR" width="100%">
  <br>
  <sub>Exact same 1 × 1 km footprint at <b>Newark Octagon Earthworks</b> (Ohio, USA · EPSG:32617). Top: 30 m Copernicus GLO-30 (34 × 34 px). Bottom: 1 m USGS 3DEP bare-earth LiDAR (1000 × 1000 px).</sub>
</p>

## Why MorphoDEM?

- **Zero extra dependencies:** runs on plain **NumPy** and the **GDAL** already shipped with QGIS — no Numba, no external binaries, nothing to `pip install`.
- **Headless & pipeline-ready:** the exact same numerical core powers the **QGIS dock panel**, **Processing toolbox (64 tools)**, **Python API**, and **CLI**, so it plugs easily into non-QGIS workflows.
- **Reproducible recipes:** portable JSON recipes (`morphodem-recipe 1.0`) run identically across QGIS, API, and CLI with input/output manifests.
- **Strict NoData & grid integrity:** near-flat `curvature_plan` safeguard (`g < 1e-6 → 0.0`), NoData-aware ray termination for openness/SVF/ASVF, rectangular pixel spacing respected across derivatives and RRIM, and zero NoData leaks in classic RRIM slope/RGB outputs.

## Gallery (1 m USGS 3DEP LiDAR)

<p align="center">
  <img src="docs/images/newark_octagon_panel.jpg" alt="Newark Octagon Earthworks 12-product MorphoDEM panel" width="100%">
  <br>
  <sub><b>Newark Octagon Earthworks</b> (Ohio, UNESCO World Heritage) · 12 products rendered at 1 m/px in pure NumPy.</sub>
</p>

<p align="center">
  <img src="docs/images/cahokia_mounds_panel.jpg" alt="Cahokia Monks Mound 12-product MorphoDEM panel" width="100%">
  <br>
  <sub><b>Cahokia Mounds — Monks Mound</b> (Illinois, UNESCO World Heritage) · 12 products rendered at 1 m/px in pure NumPy.</sub>
</p>

## Method Catalogue (53 methods)

| Domain | Example resolution | Methods |
| --- | --- | --- |
| **Micro-relief visualization** (RVT-inspired, pure NumPy) | 0.25–5 m | `local_dominance`, `anisotropic_svf`, `hillshade_pca`, `msrm`, `vat`, `slrm` (Gaussian circular), `lrm_hesse` (zero-crossing trend) |
| **Geomorphometry** | All scales | `slope`, `aspect`, `northness`, `eastness`, `hillshade`, `multidirectional_hillshade`, `positive_openness`, `negative_openness`, `openness_difference`, `sky_view_factor`, `curvature_profile`, `curvature_plan`, `curvature_mean`, `curvature_tangential`, `curvature_gaussian`, `tpi`, `dev`, `mstp`, `tri`, `tri_riley`, `vrm`, `elevation_std`, `local_relief`, `surface_area_ratio`, `wetness_proxy` |
| **Landforms** | 1–30 m | `geomorphons` (10 classes, auto-styled in QGIS), `geomorphon_ternary` |
| **Classic RRIM & experimental composites** | 0.25–30 m | Classic RRIM Generator + direct block-wise RGB Composer (Chiba et al. 2008). Seven legacy core variants (`rrim_baseline`, `rrim_multiscale`, `rrim_anisotropic`, `rrim_anisotropic_multiscale`, `rrim_structural`, `rrim_structural_multiscale`, `rrim_plus`) are kept labeled as **experimental visual composites**. |
| **Morphological hydrology** (full-grid memory) | 10–90 m | `fill_depressions`, `flow_direction_d8`, `flow_accumulation_d8`, `flow_length_d8`, `drainage_basins_d8`, `twi_d8`, `flow_accumulation_mfd`, `twi_mfd`, `spi_d8`, `sti_d8`, `hand`, `stream_order_strahler` |

## Installation

The [QGIS plugin repository](https://plugins.qgis.org/plugins/morphodem/) lists **MorphoDEM Workbench** under Plugins → Manage and Install Plugins. The [release ZIP](https://github.com/jordan-zav/MorphoDEM/releases/latest) also works with **Install from ZIP**. The plugin folder is named **morphodem**.

## Terrain Workbench in QGIS

**Raster → MorphoDEM → MorphoDEM** opens the panel. In **Products**, **Add product** records the selected method and parameters. **Run and add layers** processes each product from the original DEM. The example shows slope and geomorphons on a synthetic grid. The map displays terrain classes.

![Geomorphons map and completed run log](docs/images/qgis_workbench_results.png)

[Empty workbench](docs/images/qgis_workbench_empty.png) · [Completed run](docs/images/qgis_workbench_results.png) · [Processing toolbox](docs/images/qgis_processing_toolbox.png) · [Geomorphons parameters](docs/images/qgis_geomorphons_dialog.png)

The **morphodem_rrim_suite** provider registers 53 individual methods, eight suite tools, two classic RRIM tools and one recipe runner. The [user guide](docs/USER_GUIDE.md) covers inputs, outputs and Processing.

## Python and CLI

The library imports as **pymorphodem**. The installed console command is **morphodem**. From a source checkout, the equivalent command is **python -m cli.morphodem_cli**. The [development guide](docs/DEVELOPMENT.md) explains raster dependencies and the Rust toolchain for package builds.

    morphodem validate-recipe --recipe examples/automation/terrain_recipe.json
    morphodem compute --dem dem.tif --out slrm.tif --method slrm --window 31 --tile-size 512
    morphodem run-recipe --recipe examples/automation/terrain_recipe.json --dem dem.tif --out-dir run_001

The [automation guide](docs/AUTOMATION.md) describes portable recipes and manifests. Each run requires a fresh output directory.

## Validation and license

The declared QGIS range is 3.28–3.99. The [documented checks](docs/STATUS.md) cover QGIS 3.44.12 on Windows. Full-grid hydrology uses a memory estimate with a default threshold of 1024 MiB, configurable through MORPHODEM_MEMORY_LIMIT_MB. The [scalability guide](docs/SCALABILITY.md) explains the limits.

The gallery uses USGS 3DEP 1 m bare-earth LiDAR (public domain) and Copernicus DEM GLO-30 (© DLR / Airbus / ESA). The code uses [GPL-3.0-or-later](LICENSE).
