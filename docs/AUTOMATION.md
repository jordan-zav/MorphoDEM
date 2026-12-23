# Automating MorphoDEM

English | [Español](AUTOMATION.es.md)

The same JSON recipe works in the QGIS workbench, Processing, the CLI and the
Python API. They use the shared validator/executor in pymorphodem.recipes.

## Direct Python API

Install morphodem for arrays or morphodem[raster] for GeoTIFF input and output outside QGIS.

| Signature | Main arguments and return value |
| --- | --- |
| compute_array(dem, *, method="slope", cell_size=(1.0, 1.0), **parameters) | Takes a 2D array and (dy, dx) spacing in elevation units. Returns (float32 array, list of applied scales in pixels, parameter metadata). Missing elevations use NaN. |
| compute_raster(dem_path, out_path, *, method="slope", tile_size=0, write_qml=False, **parameters) | Takes a single-band GeoTIFF and derives spacing from its transform. Returns the output Path and writes a .meta.json sidecar. Positive tile_size requests blocks, subject to the documented global methods. |
| compute_batch(dem_dir, out_dir, *, method="slope", pattern="*", recursive=True, write_qml=False, **parameters) | Applies a method to matching DEMs. Returns (list of output paths, batch manifest path). |
| compute_mstp_rgb(dem_path, out_path, *, local_scales=(3,5,7), meso_scales=(9,15,21), broad_scales=(25,45,65), cutoff=2.5, tile_size=0) | Writes three uint8 channels in broad, meso, local order and an internal validity mask. Returns the output Path and writes a .meta.json sidecar. |
| compute_mstp_rgb_array(dem, *, local_scales=(3,5,7), meso_scales=(9,15,21), broad_scales=(25,45,65), cutoff=2.5) | Returns a uint8 RGB array shaped (3, H, W) and a boolean mask shaped (H, W). |

Typical parameters include odd pixel windows, scales, azimuth_deg and directions. The default window is 11 for local hypsometric integral and 9 for other windowed methods. TPI landforms takes the first and last odd scales (5 and 21 by default). DAH defaults to 202.5°. Existing compute_rrim entries still default to rrim_baseline.

Run this example with a projected dem.tif and a folder dems containing one or more projected GeoTIFFs.

    import numpy as np
    from pymorphodem import compute_array, compute_batch, compute_mstp_rgb, compute_raster

    y, x = np.mgrid[:25, :31]
    slope, scales, metadata = compute_array(0.2 * x + 0.1 * y, cell_size=(2.0, 3.0))
    output = compute_raster("dem.tif", "classes.tif", method="tpi_landforms",
                            scales=(5, 21), tile_size=512)
    outputs, manifest = compute_batch("dems", "slopes", pattern="*.tif", recursive=False)
    rgb = compute_mstp_rgb("dem.tif", "position_rgb.tif", tile_size=512)

The equivalent RGB command is shown below. In a recipe, use method mstp_rgb with the same scale groups, cutoff and tile size.

    morphodem mstp-rgb --dem dem.tif --out position_rgb.tif --tile-size 512

### QGIS styles from Python

Set write_qml=True on compute_raster, compute_batch or execute_recipe to
write a file such as relief.qml beside relief.tif. Batch and recipe manifests
record the style path for each single-band product. RGB GeoTIFFs carry their
display colors in three bands.

To style an existing GeoTIFF or an in-memory array, use:

    from pymorphodem import write_qml_style

    write_qml_style("slope", "slope.qml", raster_path="slope.tif")
    write_qml_style("tpi", "tpi.qml", data=tpi_array)

Export uses NumPy and XML without starting QGIS. Passing raster_path requires
Rasterio or GDAL. Continuous contrast uses P2 and P98 from a regular sample
of up to 128 × 128 cells, excluding NoData. Basin classes are read from all
blocks. Angular styles wrap at 360° for aspect and 180° for structural strike.

## Choose an interface

| Environment | Interface |
| --- | --- |
| QGIS, without scripting | Workbench recipes, Processing batch jobs or Model Designer |
| QGIS Python console/scripts | processing.run with morphodem_rrim_suite:run_recipe |
| Terminal or scheduled job | morphodem run-recipe |
| Python program/notebook | Public execute_recipe API |

These are local interfaces. Enable the plugin before importing its bundled core
in QGIS. Outside QGIS, install the Python package or use the source development
environment. The plugin ZIP is the main distribution for QGIS users.

## Portable recipe format

New documents use morphodem-recipe with schema_version 1.0:

    {
      "format": "morphodem-recipe",
      "schema_version": "1.0",
      "input_assumptions": {},
      "products": [
        {"method": "slope", "parameters": {"tile_size": 512}},
        {"method": "geomorphons", "parameters": {"window": 9}}
      ]
    }

Each product uses the original DEM. Unspecified parameters receive the format's
defaults. Saving through the panel or save_recipe writes explicit parameters.
The JSON Schema is recipe.schema.json beside this guide. Examples are in
examples/automation in the repository and examples inside the ZIP.

Windows and scales are in pixels. Set input_assumptions.pixel_size_m to require
a particular resolution: execution checks both axes after conversion to metres.
An empty assumptions object allows different resolutions, so review the physical
meaning of the pixel windows yourself. Use a local, single-band, north-up DEM
with a projected CRS and matching horizontal/elevation units.

## QGIS workbench and Processing

Save recipe exports a file for the CLI, API or Processing. Load recipe accepts current and legacy documents. Resolution
assumptions, roles and rationale survive import/export.

The sample recipe is examples/automation/terrain_recipe.json in the source tree and examples/terrain_recipe.json in the ZIP. The following command validates the sample from the repository root.

    morphodem validate-recipe --recipe examples/automation/terrain_recipe.json

In the QGIS Python console with MorphoDEM enabled:

    import processing

    result = processing.run("morphodem_rrim_suite:run_recipe", {
        "INPUT_DEM": "/path/to/dem.tif",
        "RECIPE": "/path/to/terrain.json",
        "OUT_DIR": "/path/to/results/run_001",
    })
    print(result["MANIFEST"])

Run portable recipe is in the **Batch, recipes and benchmarks** group. It supports Processing batches
and Model Designer. Use different output directories for different jobs. This
tool returns an output folder and manifest; the workbench additionally loads
product layers into the project.

## Command line

With the MorphoDEM CLI installed in the active environment:

    morphodem validate-recipe --recipe terrain.json
    morphodem run-recipe --recipe terrain.json --dem dem.tif --out-dir run_001 --write-qml

    morphodem compute --dem dem.tif --method slope --out slope.tif --write-qml
    morphodem compute-batch --dem-dir dems --out-dir slopes --method slope --write-qml

Generate an objective-based recipe or convert an old document:

    morphodem recommend --objective landforms --pixel-size-m 2 --out forms.json
    morphodem validate-recipe --recipe legacy.json --out portable.json

validate-recipe checks the whole document without opening a DEM or computing
products. Execution checks the real DEM resolution. A normal CLI run exits with
zero; an uncaught error exits nonzero. Retain stdout/stderr in scheduled jobs.
In a source development checkout, python -m pymorphodem.cli accepts the same
arguments without installing a command entry point.

## Python API

    from pymorphodem import create_recipe, save_recipe, execute_recipe

    recipe = create_recipe([
        {"method": "slope", "parameters": {"tile_size": 512}},
        {"method": "tri_riley"},
    ])
    save_recipe(recipe, "terrain.json")
    outputs, manifest = execute_recipe(
        "terrain.json", dem_path="dem.tif", out_dir="run_001",
    )

| Public function | Result |
| --- | --- |
| create_recipe(products, ...) | Canonical document with defaults and optional assumptions/metadata |
| load_recipe(path) | Validated canonical document; accepts UTF-8 with or without a BOM |
| normalize_recipe(document) | Detached canonical copy, with no file I/O |
| save_recipe(document, path) | Validated canonical JSON written to the requested path |
| execute_recipe(document_or_path, ...) | Completed output paths and execution-manifest path |

execute_recipe accepts progress, a callable receiving a percentage, and
cancelled, a callable returning a boolean. Cancellation is checked between
products and at cooperative tile, direction and hydrology checkpoints. A native
operation may complete before responding. A cancelled run returns completed outputs
and a manifest marked cancelled; inspect that status before declaring success.

The API function recommend keeps its original recommendation structure.
save_recipe converts it to portable JSON. Existing calls through
pymorphodem.recommendations.execute_recipe remain available as a compatibility
adapter. Direct raster/array APIs, such as compute_rrim and compute_rrim_array,
remain available when a recipe is unnecessary.

## Defaults and explicit comparisons

| Recipe/API parameter | Format 1.0 default |
| --- | --- |
| window / scales | 9 / [5, 15, 45] pixels |
| azimuth_deg | 0 degrees |
| tile_size | 0, full-array request |
| flatness_deg / geomorphon_skip | 1 degree / 0 |
| directional_weight | 0.5 |
| anisotropy_weight / roughness_weight / structural_weight | 0.35 / 0.25 / 0.15 |

The panel starts with azimuth 45 and block size 512 and saves those explicit
values. Direct Processing compute tools keep their own defaults: azimuth 45,
directional weight 0.6, anisotropy weight 0.3 and structural weight 0.2.
Set parameters explicitly when comparing a direct Processing call with a recipe.
Every frontend uses the same numerical engine, but initial UI defaults are not
identical. The run_recipe tool reads the recipe's values.

### RVT-inspired relief parameters

Local Dominance uses min_radius and max_radius (10 and 20 pixels by default).
Set directions for Local Dominance, ASVF, Hillshade PCA and VAT (16 by default).
ASVF and VAT use window // 2 as search radius and default to azimuth_deg=315.
PCA and VAT accept altitude_deg=45 and z_factor=1. MSRM uses odd scales
(default [5, 11, 21]) and preserves elevation units. PCA needs the whole DEM.

The compute and compute-batch CLI commands accept --min-radius, --max-radius,
--directions, --altitude-deg and --z-factor. ASVF/VAT use --azimuth and MSRM uses --scales. See docs/USER_GUIDE.md in the source checkout for formula details.

## Files, failures and concurrent jobs

Core products create GeoTIFFs and metadata sidecars. recipe_run_manifest.json
records the normalized recipe, actual DEM profile and SHA-256, completed products,
parameters, output hashes and complete/cancelled/failed status. The workbench also
writes workflow.json as a compatibility view of that record.

All products are validated before computation. API preflight errors, including
invalid methods or incompatible resolution, create no output products. If a
later product fails, completed products and a failed manifest are retained, and
the error is re-raised. The panel also records preflight failures in its run log.

Existing products and manifests are rejected. An exclusively created
recipe_run.reservation.json prevents two recipe jobs from sharing an output
directory. It is retained after success or failure; choose a fresh directory to
retry. There is no automatic cleanup or resume mechanism. This overwrite guard
belongs to the recipe executor; do not assume that every low-level compute call
has the same policy.

## Compatibility and limits

The reader accepts portable morphodem-recipe 1.0, morphodem-workbench version 1
and recommendation schema_version 1.0. New files use the portable format;
unsupported versions are rejected. Processing exposes 89 tools, including the 75 shared catalogue methods.

Automation does not change method limits. The seven core RRIM variants remain experimental,
geomorphons implements the documented basic rule, and hydrology needs full-grid
memory. Review units, scale and outputs before interpreting them. Synthetic and
offscreen QGIS integration checks do not establish field accuracy.

Build the four preset product lists in Python with pymorphodem.build_preset_products and save them with create_recipe. Pass pixel_size_m to adapt their windows. Relief parameters include altitude_deg for MDOW and cast shadow, z_factor for MDOW, and stream_threshold for divide height and RSP. Workbench can apply cartographic styling when adding results.

## CLI discovery and products

    morphodem --version
    morphodem methods --category curvature --json
    morphodem presets --preset archaeology_microrelief --pixel-size-m 1 --out recipe.json
    morphodem inspect --dem dem.tif --json
    morphodem swath --dem dem.tif --start 500000,4400000 --end 500300,4399700 --width 100 --out profile.csv
    morphodem mstp-rgb --dem dem.tif --out position_rgb.tif --tile-size 512
    morphodem relief-blend-rgb --dem dem.tif --out relief_rgb.tif --tile-size 512

Run an exported morphodem-recipe 1.0 with morphodem run-recipe. Methods reports category, label and execution mode. Presets lists all four presets when no ID is given. Inspect reports exact valid-cell statistics, grid geometry, metric window suggestions and the configured hydrology memory limit in MiB. Swath accepts --step for bin length and --json to print its rows. Use QGIS for multi-segment vector profiles. Relief Blend RGB uses a fixed SLRM clip of 2 elevation units by default. A nonpositive --slrm-clip uses scene P2/P98 and requires --tile-size 0. Portable raster recipes support both RGB compositors.

The Python API includes inspect_dem, compute_swath_profile, compute_swath_profile_raster, compute_relief_blend_rgb_array and compute_relief_blend_rgb. See the [method catalogue](METHODS.md) for formulae and masks.
