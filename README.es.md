<p align="center"><a href="README.md">English</a> · <strong>Español</strong></p>

<div align="center">
  <img src="docs/images/morphodem_logo.png" alt="Logo de MorphoDEM" width="112">

# MorphoDEM

**Banco de trabajo de relieve, micro-relieve y geomorfometría para QGIS**

53 métodos de terreno · 64 herramientas de Processing · API de Python y CLI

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

## Funcionamiento

El panel y Processing utilizan NumPy y GDAL de QGIS. La API y la CLI comparten el mismo núcleo numérico. Las recetas JSON de formato morphodem-recipe 1.0 conservan los parámetros y cada ejecución genera un manifiesto de entradas y salidas.

Las derivadas respetan el espaciado rectangular. En curvatura en planta se devuelve cero cuando el gradiente cuadrático es inferior a 10⁻⁶ y la vecindad es válida. Las búsquedas de horizonte se detienen en NoData.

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

[Methods and references](docs/METHODS.md) · [Métodos y referencias](docs/METODOS.md)

| Grupo de Processing | Métodos y herramientas |
| --- | --- |
| **Visualización del relieve** | Sombreado · Sombreado multidireccional · Hillshade PCA · Sky-view factor · Anisotropic sky-view factor · Positive openness · Negative openness · Openness difference · Local dominance · Modelo simple de relieve local (SLRM) · Local relief model (Hesse) · Multi-scale relief model (MSRM) · Multi-scale topographic position (MSTP) · Visualization for archaeological topography (VAT) |
| **Mapa de relieve rojo (RRIM)** | RRIM baseline · RRIM multiscale · RRIM anisotropic · RRIM anisotropic multiscale · RRIM structural · RRIM structural multiscale · RRIM plus · RRIM classic generator · RRIM classic RGB composer |
| **Pendiente y orientación** | Pendiente · Orientación · Componente norte · Componente este |
| **Curvatura** | Profile curvature · Plan curvature · Tangential curvature · Mean curvature · Gaussian curvature · Curvature set (profile, plan, mean) |
| **Posición topográfica y rugosidad** | Topographic position index (TPI) · Deviation from mean elevation (DEV) · Local relief · Elevation standard deviation · Terrain ruggedness index (TRI) · Terrain ruggedness index (Riley) · Vector ruggedness measure (VRM) · Surface area ratio · TPI and wetness proxy |
| **Formas del terreno** | Geomorfones · Patrón ternario de geomorfones · Geomorfones simplificados (versión anterior) · Geomorfones por línea de visión (10 formas) |
| **Hidrología** | Fill depressions · Flow direction (D8) · Flow accumulation (D8) · Flow accumulation (MFD) · Flow length (D8) · Drainage basins (D8) · Strahler stream order · Height above nearest drainage (HAND) · Topographic wetness index (D8) · Topographic wetness index (MFD) · Wetness proxy · Stream power index (D8) · Sediment transport index (D8) |
| **Lotes, recetas y pruebas de rendimiento** | Compute any method · Compute any method on a folder of DEMs · Run portable recipe · Benchmark methods · Benchmark methods on a folder of DEMs |

Las siete variantes RRIM del núcleo son composiciones experimentales. Las dos herramientas clásicas producen las capas de visualización y la imagen RGB.

## Instalación

En Complementos → Administrar e instalar complementos figura **MorphoDEM Workbench** en el [repositorio de QGIS](https://plugins.qgis.org/plugins/morphodem/). La opción **Instalar a partir de ZIP** admite el [paquete de la versión publicada](https://github.com/jordan-zav/MorphoDEM/releases/latest). La carpeta del complemento se llama **morphodem**.

## Panel de terreno en QGIS

**Ráster → MorphoDEM → MorphoDEM** abre el panel. En **Productos**, **Añadir producto** guarda el método y sus parámetros. **Ejecutar y añadir capas** calcula cada producto a partir del DEM original.

![Relieve local del octógono de Newark sobre sombreado multidireccional](docs/images/qgis_workbench_results_es.png)

Terraplenes del octógono de Newark, Ohio. El modelo simple de relieve local (SLRM, ventana de 31 píxeles) se superpone al sombreado multidireccional. MDE LiDAR de [USGS 3DEP](https://www.usgs.gov/3d-elevation-program), de dominio público, reproyectado de WGS 84 (EPSG:4326) a WGS 84 / UTM 17N (EPSG:32617) con celdas de 1 m.

[Panel vacío](docs/images/qgis_workbench_empty_es.png) · [Ejecución terminada](docs/images/qgis_workbench_results_es.png) · [Caja de herramientas de Processing](docs/images/qgis_processing_toolbox_es.png) · [Parámetros de geomorfones](docs/images/qgis_geomorphons_dialog_es.png)

El proveedor **morphodem_rrim_suite** registra 53 métodos individuales, ocho herramientas de la suite, dos de RRIM clásico y una de recetas. La [guía de uso](docs/USER_GUIDE.es.md) describe las entradas, las salidas y Processing.

## Python y CLI

La biblioteca se importa como **pymorphodem**. El comando instalado es **morphodem**. Desde el código fuente se utiliza **python -m pymorphodem.cli**. La [guía de desarrollo](docs/DEVELOPMENT.md) detalla las dependencias ráster y el acelerador opcional de desarrollo en Rust.

    morphodem validate-recipe --recipe examples/automation/terrain_recipe.json
    morphodem compute --dem dem.tif --out slrm.tif --method slrm --window 31 --tile-size 512
    morphodem run-recipe --recipe examples/automation/terrain_recipe.json --dem dem.tif --out-dir run_001

La [guía de automatización](docs/AUTOMATIZACION.md) describe las recetas portátiles y los manifiestos. Cada ejecución requiere una carpeta de salida nueva.

## Validación y licencia

El rango declarado de QGIS es 3.28–3.99. Las [pruebas documentadas](docs/AUDITORIA_Y_ESTADO.md) corresponden a QGIS 3.44.12 en Windows. La hidrología de grilla completa estima la memoria con un umbral predeterminado de 1024 MiB, configurable mediante MORPHODEM_MEMORY_LIMIT_MB. La [guía de escalabilidad](docs/ESCALABILIDAD_Y_HIDROLOGIA.md) explica los límites.

La galería utiliza LiDAR de terreno desnudo USGS 3DEP de 1 m (dominio público) y Copernicus DEM GLO-30 (© DLR / Airbus / ESA). El código se distribuye bajo [GPL-3.0-or-later](LICENSE).
