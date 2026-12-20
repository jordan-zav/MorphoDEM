<p align="center"><a href="README.md">English</a> · <strong>Español</strong></p>

<div align="center">
  <img src="docs/images/morphodem_logo.png" alt="Logo de MorphoDEM" width="112">

# MorphoDEM

**Banco de trabajo de relieve, micro-relieve y geomorfometría para QGIS**

53 métodos de terreno · 64 herramientas de Processing · API de Python y CLI

[![Última versión](https://img.shields.io/github/v/release/jordan-zav/MorphoDEM?color=E06647&label=release)](https://github.com/jordan-zav/MorphoDEM/releases/latest)
[![PyPI](https://img.shields.io/pypi/v/morphodem?color=3775A9&label=PyPI)](https://pypi.org/project/morphodem/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25421849.svg)](https://doi.org/10.5281/zenodo.25421849)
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

[Methods and references](docs/METHODS.md) · [Métodos y referencias](docs/METHODS.es.md)

| Grupo de Processing | Métodos y herramientas |
| --- | --- |
| **Visualización del relieve** | Sombreado · Sombreado multidireccional · Sombreado por componentes principales (PCA) · Factor de visión del cielo · Factor de visión del cielo anisotrópico · Apertura positiva · Apertura negativa · Diferencia de aperturas · Dominancia local · Modelo simple de relieve local (SLRM) · Modelo de relieve local (Hesse) · Modelo de relieve multiescala (MSRM) · Posición topográfica multiescala (MSTP) · Visualización para topografía arqueológica (VAT) |
| **Mapa de relieve rojo (RRIM)** | RRIM básico · RRIM multiescala · RRIM anisotrópico · RRIM anisotrópico multiescala · RRIM estructural · RRIM estructural multiescala · RRIM plus · Generador del RRIM clásico · Compositor RGB del RRIM clásico |
| **Pendiente y orientación** | Pendiente · Orientación · Componente norte · Componente este |
| **Curvatura** | Curvatura de perfil · Curvatura en planta · Curvatura tangencial · Curvatura media · Curvatura gaussiana · Conjunto de curvaturas (perfil, planta, media) |
| **Posición topográfica y rugosidad** | Índice de posición topográfica (TPI) · Desviación de la elevación media (DEV) · Relieve local · Desviación estándar de la elevación · Índice de rugosidad del terreno (TRI) · Índice de rugosidad del terreno (Riley) · Medida vectorial de rugosidad (VRM) · Relación de área superficial · TPI e indicador de humedad |
| **Formas del terreno** | Geomorfones · Patrón ternario de geomorfones · Geomorfones simplificados (versión anterior) · Geomorfones por línea de visión (10 formas) |
| **Hidrología** | Rellenar depresiones · Dirección de flujo (D8) · Acumulación de flujo (D8) · Acumulación de flujo (MFD) · Longitud de flujo (D8) · Cuencas de drenaje (D8) · Orden de cauces de Strahler · Altura sobre el drenaje más cercano (HAND) · Índice topográfico de humedad (D8) · Índice topográfico de humedad (MFD) · Indicador de humedad · Índice de potencia del cauce (D8) · Índice de transporte de sedimentos (D8) |
| **Lotes, recetas y pruebas de rendimiento** | Calcular cualquier método · Calcular cualquier método en una carpeta de MDE · Ejecutar receta portable · Medir el rendimiento de los métodos · Medir el rendimiento en una carpeta de MDE |

Las siete variantes RRIM del núcleo son composiciones experimentales. Las dos herramientas clásicas producen las capas de visualización y la imagen RGB.

## Instalación

**Plugin de QGIS.** En QGIS, Complementos → Administrar e instalar complementos permite buscar **MorphoDEM Workbench**, publicado en el [repositorio de plugins de QGIS](https://plugins.qgis.org/plugins/morphodem/). El ZIP de cada [versión publicada](https://github.com/jordan-zav/MorphoDEM/releases/latest) también se instala con **Instalar a partir de ZIP**.

**Paquete de Python.** Con Python 3.10 o posterior se ejecuta **python -m pip install morphodem**, o **python -m pip install "morphodem[raster]"** para leer y escribir GeoTIFF con Rasterio. El paquete base solo requiere NumPy. Incluye el comando **morphodem**, la herramienta por lotes **morphodem-standalone** y la interfaz de escritorio **morphodem-gui** (requiere Tk).

## Panel de terreno en QGIS

**Ráster → MorphoDEM → MorphoDEM** abre el panel. En **Productos**, **Añadir producto** guarda el método y sus parámetros. **Ejecutar y añadir capas** calcula cada producto a partir del MDE original.

![Relieve local del octógono de Newark sobre sombreado multidireccional](docs/images/qgis_workbench_results_es.png)

Terraplenes del octógono de Newark, Ohio. El modelo simple de relieve local (SLRM, ventana de 31 píxeles) se superpone al sombreado multidireccional. MDE LiDAR de [USGS 3DEP](https://www.usgs.gov/3d-elevation-program), de dominio público, reproyectado de WGS 84 (EPSG:4326) a WGS 84 / UTM 17N (EPSG:32617) con celdas de 1 m.

[Panel vacío](docs/images/qgis_workbench_empty_es.png) · [Ejecución terminada](docs/images/qgis_workbench_results_es.png) · [Caja de herramientas de Processing](docs/images/qgis_processing_toolbox_es.png) · [Parámetros de geomorfones](docs/images/qgis_geomorphons_dialog_es.png)

El proveedor de Processing registra una herramienta para cada uno de los 53 métodos y 11 herramientas generales para lotes, recetas, pruebas de rendimiento y el RRIM clásico. Cada herramienta muestra su descripción, fórmula y referencias en su panel de ayuda. La interfaz sigue el idioma de QGIS, inglés o español. La [guía de uso](docs/USER_GUIDE.es.md) describe las entradas, las salidas y Processing.

## Python y CLI

La biblioteca se importa como **pymorphodem**. El comando instalado es **morphodem**. Desde el código fuente se utiliza **python -m pymorphodem.cli**. La [guía de desarrollo](docs/DEVELOPMENT.md) detalla las dependencias ráster y el acelerador opcional de desarrollo en Rust.

    morphodem validate-recipe --recipe examples/automation/terrain_recipe.json
    morphodem compute --dem dem.tif --out slrm.tif --method slrm --window 31 --tile-size 512
    morphodem run-recipe --recipe examples/automation/terrain_recipe.json --dem dem.tif --out-dir run_001

La [guía de automatización](docs/AUTOMATION.es.md) describe las recetas portátiles y los manifiestos. Cada ejecución requiere una carpeta de salida nueva.

## Validación y licencia

El rango declarado de QGIS es 3.28–4.99. Las [pruebas documentadas](docs/LIMITATIONS.es.md) corresponden a QGIS 3.44.12 y 4.4.1 en Windows. La hidrología de grilla completa estima la memoria con un umbral predeterminado de 1024 MiB, configurable mediante MORPHODEM_MEMORY_LIMIT_MB. La [guía de escalabilidad](docs/SCALABILITY.es.md) explica los límites.

La hidrología de MorphoDEM sirve de apoyo al análisis morfológico en mallas moderadas. Para cuencas grandes o análisis hidrológicos completos se recomienda usar [WhiteboxTools](https://github.com/jblindsay/whitebox-tools), [GRASS GIS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html) (r.watershed, r.fill.dir, r.stream.*), [SAGA GIS](https://saga-gis.sourceforge.io/en/index.html) o [TauDEM](https://hydrology.usu.edu/taudem/taudem5/).

La galería utiliza LiDAR de terreno desnudo USGS 3DEP de 1 m (dominio público) y Copernicus DEM GLO-30 (© DLR / Airbus / ESA). El código se distribuye bajo [GPL-3.0-or-later](LICENSE).

## Cita

MorphoDEM se cita mediante su DOI de concepto en Zenodo, que abarca todas las versiones: [10.5281/zenodo.25421849](https://doi.org/10.5281/zenodo.25421849). [CITATION.cff](CITATION.cff) contiene los metadatos. Cuando un resultado depende de un método concreto, conviene citar también las referencias originales que recoge [Métodos y referencias](docs/METHODS.es.md).
