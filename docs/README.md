# MorphoDEM documentation

[Methods and references](METHODS.md) · [Métodos y referencias](METODOS.md)

English | [Español](README.es.md)

The introduction is in the [project README](../README.md). QGIS is the primary desktop
interface; the shared Python core and CLI support automation. Plugin 1.0.1 ships with 53 shared methods and 64 Processing tools.

[Empty workbench](images/qgis_workbench_empty.png) · [Completed run](images/qgis_workbench_results.png) · [Processing toolbox](images/qgis_processing_toolbox.png) · [Geomorphons parameters](images/qgis_geomorphons_dialog.png)

Octagon earthworks in Newark, Ohio. The simple local relief model (SLRM, 31-pixel window) overlays multidirectional hillshade. The public-domain [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) lidar DEM was reprojected from WGS 84 (EPSG:4326) to WGS 84 / UTM zone 17N (EPSG:32617) at 1 m spacing.

## User documentation

| Document | Purpose |
| --- | --- |
| [User guide](USER_GUIDE.md) | Installation, DEM preparation, workbench, outputs and troubleshooting |
| [Automation](AUTOMATION.md) | Portable recipes, Python API, CLI, Processing and manifests |
| [Recipe schema](recipe.schema.json) | JSON Schema for morphodem-recipe 1.0 |
| [Geomorphons](GEOMORPHONS.md) | Search geometry, class codes, NoData and method limits |
| [Scalability](SCALABILITY.md) | Block processing, scratch disk, cache behavior and optional hydrology |
| [Status](STATUS.md) | Verified behavior, known issues and remaining validation |
| [QGIS plugin guide](../qgis_plugin/README.md) | Self-contained plugin instructions, also included in the ZIP |

## Development and project records

| Document | Purpose |
| --- | --- |
| [Development](DEVELOPMENT.md) | Source setup, ZIP/wheel packaging and appropriate checks |
| [Implementation plan, Spanish](IMPLEMENTATION_PLAN.md) | Implemented work and outstanding priorities |
| [Feature coverage, Spanish](COBERTURA.md) | Implemented features and limits |
| [Local audit history, Spanish](AUDITORIA_Y_ESTADO.md) | Historical checks |
| [Original brief](PROJECT_BRIEF.md) | Historical planning context, not the current feature list |
| [Initial requirements](REQUIREMENTS.md) | Original requirements and changes in product direction |

## Repository layout

| Folder | Responsibility |
| --- | --- |
| qgis_plugin | Primary desktop UI, QGIS tasks and Processing adapters |
| pymorphodem | API, method catalogue, recipes, streaming and validation |
| pymorphodem/core | Numerical methods and raster I/O |
| core_rs | Optional Rust kernels |
| pymorphodem/cli | Command-line interface |
| pymorphodem/app | Secondary compatibility UI |
| examples/automation | Runnable Python/Processing examples and sample JSON |
| tests | Numerical and integration checks |
| notebooks | Reproducible synthetic validation notebook |
| benchmarks | Performance tooling and retained run artifacts |
| paper | Manuscript outline; publication remains pending |

English user guides are the default. Spanish guides are listed in the
[Spanish index](README.es.md). Method identifiers, UI labels and JSON keys remain
unchanged across languages. Documentation language does not change the QGIS UI.
