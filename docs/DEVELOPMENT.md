# Development and packaging

See [Status](STATUS.md) before treating experimental methods as validated.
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

| Check | Command or entry point |
| --- | --- |
| Source suite | python -m pytest -q |
| Plugin archive/import | python -m pytest tests/test_plugin_bundle.py -q |
| Recipe parameters | python -m pymorphodem.cli validate-recipe --recipe examples/automation/terrain_recipe.json |
| Real QGIS runtime | scripts/validate_qgis_runtime.py with QGIS's own Python launcher |
| Synthetic science notebook | python scripts/execute_validation_notebook.py --out-dir benchmarks/out/scientific_validation |

The real-host script reads DEVRESOURCES_SESSION. It builds
and extracts a ZIP into that session, uses an isolated QGIS profile and offscreen
Qt, and leaves artifacts and a report. It does not activate a plugin in the
normal user profile. On the configured Windows workstation, run it through:

    "<path-to-python-qgis-ltr.bat>" scripts\validate_qgis_runtime.py

The QGIS Python launcher depends on the installation.

## Maintenance rules

Keep numerical methods in the shared core. Preserve Processing IDs and the first
six historical suite indices for saved models. New recipe formats require an
explicit schema version and reader compatibility decisions. Verify links in
both language READMEs and keep method counts and tested-host claims consistent
with metadata, the provider and recorded evidence.

The sample notebook needs the notebooks optional dependencies and a Python
kernel. Its outputs and benchmark artifacts belong to unique run directories;
they are not field-validation data. Documentation changes do not require a new
scientific validation run, but updated plugin documentation must be included in
a freshly checked ZIP.
