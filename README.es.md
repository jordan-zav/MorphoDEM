<p align="center"><a href="README.md">English</a> · <strong>Español</strong></p>

<div align="center">
  <img src="docs/images/morphodem_logo.png" alt="Logo de MorphoDEM" width="112">

# MorphoDEM

**Banco de trabajo de relieve, micro-relieve y geomorfometría para QGIS**

53 métodos de terreno · 64 herramientas Processing · NumPy puro · Cero dependencias extra · API Python y CLI headless

[![Release v1.0.1](https://img.shields.io/github/v/release/jordan-zav/MorphoDEM?color=E06647&label=release)](https://github.com/jordan-zav/MorphoDEM/releases/latest)
[![QGIS 3.28+](https://img.shields.io/badge/QGIS-3.28%2B-589632?logo=qgis&logoColor=white)](https://plugins.qgis.org/plugins/morphodem/)
[![Métodos: 53](https://img.shields.io/badge/m%C3%A9todos-53-1f6feb)](#catálogo-de-métodos-53)
[![Dependencias: NumPy + GDAL](https://img.shields.io/badge/deps-NumPy%20%2B%20GDAL-0f766e)](#instalación)
[![Licencia: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-334155)](LICENSE)

</div>

> [!NOTE]
> MorphoDEM integra el generador de RRIM clásico y el compositor RGB por bloques de [QGIS-RRIM](https://github.com/jordan-zav/QGIS-RRIM).

<p align="center">
  <img src="docs/images/newark_30m_vs_1m.jpg" alt="Newark Octagon Earthworks: mismo sitio de 1 x 1 km a 30 m Copernicus GLO-30 vs. 1 m USGS 3DEP LiDAR" width="100%">
  <br>
  <sub>Exactamente la misma área de 1 × 1 km en <b>Newark Octagon Earthworks</b> (Ohio, EE. UU. · EPSG:32617). Arriba: 30 m Copernicus GLO-30 (34 × 34 px). Abajo: 1 m USGS 3DEP LiDAR (1000 × 1000 px).</sub>
</p>

## Por qué MorphoDEM

- **Cero dependencias extra:** funciona con **NumPy** puro y el **GDAL** que ya trae QGIS — sin Numba, sin binarios externos y sin instalar nada adicional.
- **Headless y reutilizable:** el mismo núcleo numérico alimenta el **panel de QGIS**, **Processing (64 herramientas)**, la **API Python** y la **CLI**, fácil de integrar en flujos fuera de QGIS.
- **Recetas reproducibles:** JSON portátil (`morphodem-recipe 1.0`) ejecutable de forma idéntica desde QGIS, API y CLI con manifiestos.
- **Integridad de `NoData` y grilla:** protección en `curvature_plan` casi plano (`g < 1e-6 → 0.0`), rayos detenidos en `NoData` para aperturas/SVF/ASVF, espaciado rectangular respetado en derivadas y RRIM, y cero fugas de `NoData` en pendiente/RGB del RRIM clásico.

## Galería (1 m USGS 3DEP LiDAR)

<p align="center">
  <img src="docs/images/newark_octagon_panel.jpg" alt="Panel de 12 productos MorphoDEM en Newark Octagon Earthworks" width="100%">
  <br>
  <sub><b>Newark Octagon Earthworks</b> (Ohio, Patrimonio UNESCO) · 12 productos a 1 m/px en NumPy puro.</sub>
</p>

<p align="center">
  <img src="docs/images/cahokia_mounds_panel.jpg" alt="Panel de 12 productos MorphoDEM en Cahokia Monks Mound" width="100%">
  <br>
  <sub><b>Cahokia Mounds — Monks Mound</b> (Illinois, Patrimonio UNESCO) · 12 productos a 1 m/px en NumPy puro.</sub>
</p>

## Catálogo de métodos (53)

| Grupo | Resolución de ejemplo | Métodos |
| --- | --- | --- |
| **Visualización de micro-relieve** (estilo RVT, NumPy puro) | 0,25–5 m | `local_dominance`, `anisotropic_svf`, `hillshade_pca`, `msrm`, `vat`, `slrm` (gaussiano circular), `lrm_hesse` (cruces por cero) |
| **Geomorfometría** | Todas las escalas | `slope`, `aspect`, `northness`, `eastness`, `hillshade`, `multidirectional_hillshade`, `positive_openness`, `negative_openness`, `openness_difference`, `sky_view_factor`, `curvature_profile`, `curvature_plan`, `curvature_mean`, `curvature_tangential`, `curvature_gaussian`, `tpi`, `dev`, `mstp`, `tri`, `tri_riley`, `vrm`, `elevation_std`, `local_relief`, `surface_area_ratio`, `wetness_proxy` |
| **Formas del terreno** | 1–30 m | `geomorphons` (10 clases con leyenda automática en QGIS), `geomorphon_ternary` |
| **RRIM clásico y compuestos experimentales** | 0,25–30 m | Generador y compositor RGB clásico por bloques (Chiba et al. 2008). Siete variantes heredadas del núcleo (`rrim_baseline`, `rrim_multiscale`, `rrim_anisotropic`, `rrim_anisotropic_multiscale`, `rrim_structural`, `rrim_structural_multiscale`, `rrim_plus`) se mantienen etiquetadas como **compuestos visuales experimentales**. |
| **Hidrología morfológica** (grilla completa en memoria) | 10–90 m | `fill_depressions`, `flow_direction_d8`, `flow_accumulation_d8`, `flow_length_d8`, `drainage_basins_d8`, `twi_d8`, `flow_accumulation_mfd`, `twi_mfd`, `spi_d8`, `sti_d8`, `hand`, `stream_order_strahler` |

## Instalación

En Complementos → Administrar e instalar complementos figura **MorphoDEM Workbench** en el [repositorio de QGIS](https://plugins.qgis.org/plugins/morphodem/). La opción **Instalar a partir de ZIP** admite el [paquete de la versión publicada](https://github.com/jordan-zav/MorphoDEM/releases/latest). La carpeta del complemento se llama **morphodem**.

## Panel de terreno en QGIS

**Ráster → MorphoDEM → MorphoDEM** abre el panel. En **Products**, **Add product** guarda el método y sus parámetros. **Run and add layers** calcula cada producto a partir del DEM original. El ejemplo muestra la pendiente y los geomorphons de una grilla sintética. El mapa representa las clases de terreno.

![Mapa de geomorphons y registro de la ejecución terminada](docs/images/qgis_workbench_results.png)

[Panel vacío](docs/images/qgis_workbench_empty.png) · [Ejecución terminada](docs/images/qgis_workbench_results.png) · [Caja de herramientas de Processing](docs/images/qgis_processing_toolbox.png) · [Parámetros de geomorphons](docs/images/qgis_geomorphons_dialog.png)

El proveedor **morphodem_rrim_suite** registra 53 métodos individuales, ocho herramientas de la suite, dos de RRIM clásico y una de recetas. La [guía de uso](docs/USER_GUIDE.es.md) describe las entradas, las salidas y Processing.

## Python y CLI

La biblioteca se importa como **pymorphodem**. El comando instalado es **morphodem**. Desde el código fuente se utiliza **python -m cli.morphodem_cli**. La [guía de desarrollo](docs/DEVELOPMENT.md) detalla las dependencias ráster y las herramientas de Rust para compilar el paquete.

    morphodem validate-recipe --recipe examples/automation/terrain_recipe.json
    morphodem compute --dem dem.tif --out slrm.tif --method slrm --window 31 --tile-size 512
    morphodem run-recipe --recipe examples/automation/terrain_recipe.json --dem dem.tif --out-dir run_001

La [guía de automatización](docs/AUTOMATIZACION.md) describe las recetas portátiles y los manifiestos. Cada ejecución requiere una carpeta de salida nueva.

## Validación y licencia

El rango declarado de QGIS es 3.28–3.99. Las [pruebas documentadas](docs/AUDITORIA_Y_ESTADO.md) corresponden a QGIS 3.44.12 en Windows. La hidrología de grilla completa estima la memoria con un umbral predeterminado de 1024 MiB, configurable mediante MORPHODEM_MEMORY_LIMIT_MB. La [guía de escalabilidad](docs/ESCALABILIDAD_Y_HIDROLOGIA.md) explica los límites.

La galería utiliza LiDAR de terreno desnudo USGS 3DEP de 1 m (dominio público) y Copernicus DEM GLO-30 (© DLR / Airbus / ESA). El código se distribuye bajo [GPL-3.0-or-later](LICENSE).
