# MorphoDEM documentation

English | [Español](README.es.md)

MorphoDEM is a QGIS plugin and a Python package for relief visualization and geomorphometry. The [project README](../README.md) gives an overview and installation options.

## User guides

| Document | Purpose |
| --- | --- |
| [User guide](USER_GUIDE.md) | Installation, DEM preparation, the workbench panel, outputs and troubleshooting |
| [QGIS plugin guide](../qgis_plugin/README.md) | Plugin instructions, also included in the plugin ZIP |
| [Choose a terrain method](METHOD_SELECTION.md) | Select methods by DEM resolution, feature size and mapping objective |
| [Methods and references](METHODS.md) | Description, formula, parameters and references for each of the 75 methods |
| [Automation](AUTOMATION.md) | Portable recipes, Python API, CLI and Processing |
| [Recipe schema](recipe.schema.json) | JSON Schema for morphodem-recipe 1.0 |
| [Geomorphons](GEOMORPHONS.md) | Search geometry, class codes and NoData handling |
| [Scalability](SCALABILITY.md) | Block processing, scratch disk and memory use of hydrology |
| [Tested scope and limitations](LIMITATIONS.md) | Tested platform, reference comparisons and known limitations |

## Development

| Document | Purpose |
| --- | --- |
| [Development](DEVELOPMENT.md) | Source setup, tests, plugin ZIP and Python packaging |
| [Releasing](RELEASING.md) | Release checklist for GitHub, PyPI and the QGIS plugin repository |

## Repository layout

| Folder | Contents |
| --- | --- |
| qgis_plugin | QGIS plugin: workbench panel, Processing provider and tasks |
| pymorphodem | Python package: API, method catalogue, references and recipes |
| pymorphodem/core | Numerical methods and raster input and output |
| pymorphodem/cli | Command-line interface |
| pymorphodem/app | Standalone desktop interface |
| core_rs | Optional Rust kernels |
| examples/automation | Recipe, Python API and Processing examples |
| scripts | Plugin packaging, screenshot capture and reference generation |
| tests | Automated tests |
