# Development and packaging

See [Tested scope and limitations](LIMITATIONS.md) before treating experimental methods as validated.
The QGIS plugin and Python package share a release version and have separate build paths.

## Build the QGIS ZIP

From a complete source checkout with Python 3.10 or newer:

    python scripts/build_qgis_plugin.py --out-dir dist/qgis

The packager uses the standard library, includes the Python core, English/Spanish
instructions, automation guides, schema and examples, and records each member’s path and size in bytes. It excludes local environment settings, caches and Rust binaries.
Archives have versioned unique names and are ignored by Git. Do not distribute an
archive of the repository as if it were the installable plugin.

Installing the ZIP does not require Rust or a pip installation into QGIS. Follow
the user guide and test it with an isolated profile before wider distribution.

## Python development without Rust

Create and activate a virtual environment using the normal commands for your
platform. For a source checkout using the Rasterio backend:

    python -m pip install numpy rasterio pytest matplotlib
    python -m pytest -q
    python -m pymorphodem.cli --help

Run from the repository root. The CLI module supports the same arguments as the
installed morphodem command. Tests that require the compiled extension are
skipped when it is absent. A passing Python fallback suite is not a Rust build.

## Build the Python distribution

From the repository root:

    python -m pip install ".[dev]"
    python -m build
    python -m twine check --strict dist/*

The wheel and source distribution use Hatchling. The wheel installs pymorphodem
and three console entry points. For release steps see [Releasing](RELEASING.md).

## Optional Rust accelerator for development

In an activated development environment with Rust and Cargo installed:

    python -m pip install "maturin>=1,<2"
    cd core_rs
    python -m maturin develop --release
    cd ..
    python -c "from pymorphodem import morphodem_core_rs"
    python -m pytest tests/test_rust_kernels.py

Maturin builds the native module for the current interpreter. The PyPI wheel
and QGIS ZIP use the Python implementation and exclude native libraries.

## Checks

| Check | Command |
| --- | --- |
| Test suite | python -m pytest -q |
| Plugin archive and import | python -m pytest tests/test_plugin_bundle.py -q |
| Plugin archive contents | python scripts/check_qgis_bundle.py dist/qgis/morphodem_*.zip |
| Recipe validation | morphodem validate-recipe --recipe examples/automation/terrain_recipe.json |

## Method references

The description, formula, parameters and references of every method live in pymorphodem/references.py. The tool help in QGIS, the workbench and the standalone interface read them from there, and docs/METHODS.md and docs/METHODS.es.md are generated from the same data:

    python scripts/generate_methods_reference.py

Every new reference needs a DOI or a stable URL, and tests/test_references.py checks that each method has a complete entry.

## Interface languages

Display strings of the plugin are English. Their Spanish translations are in qgis_plugin/ui_labels.py, and tests/test_catalogue.py fails if a tool or group name has no translation.

## Maintenance rules

Keep numerical methods in the shared core. Do not change Processing algorithm IDs or the order of METHODS in pymorphodem/methods.py, because saved models refer to them. New recipe formats need an explicit schema version. Keep method counts and the tested platform consistent across metadata.txt, the READMEs and docs/LIMITATIONS.md.

## Reproduce the bilingual QGIS screenshots

Run from the repository root in PowerShell on Windows with QGIS 3.44.12, its bundled
Python, Qt Spanish catalogs and Segoe UI. Set QGIS_ROOT to the installation
directory, NEWARK_DEM to a USGS 3DEP 1 m extract of the Newark Earthworks in
geographic coordinates and CAPTURE_SESSION to an empty writable folder. Use one
process per locale.

    $env:TEMP = $env:TMP = $env:CAPTURE_SESSION
    $env:PYTHONDONTWRITEBYTECODE = "1"
    foreach ($locale in "en_US", "es_ES") {
        & "$env:QGIS_ROOT\bin\python-qgis-ltr.bat" scripts\capture_qgis_screenshots.py --session "$env:CAPTURE_SESSION" --dem "$env:NEWARK_DEM" --locale $locale
        if ($LASTEXITCODE) { throw "Capture failed for $locale" }
    }

The [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) public-domain Newark
extract is 1360 by 1330 cells, EPSG:4326, SHA-256
81499896ddb0bc3f455ce191f02545697cac1e0b47cf488ff8fd0678989e4791.
The script copies the input and uses bilinear GDAL reprojection to EPSG:32617
at 1 m. The framing and color stops target this specific site. Workbench runs
multidirectional hillshade and a 31-pixel SLRM independently. The canvas
renders the latter at 64% opacity over the former.

Each process uses an isolated profile, locale override and offscreen Qt widgets.
The capture host supplies a map canvas and the plugin dock, filters the native
Processing tree to MorphoDEM and opens the Geomorphons dialog. In Spanish it
also translates the advanced parameters heading left in English by QGIS 3.44.12.
Widget grabs go to docs/images by default. Pass --output to preview elsewhere.
Inspect all four PNGs per language at native size before committing. Run folder
timestamps and random identifiers vary. The ZIP builder includes both sets.
