# MorphoDEM for QGIS

<img src="icon.png" alt="MorphoDEM icon" width="64">

English | [Español](README.es.md)

MorphoDEM Workbench is a QGIS plugin for relief visualization, micro-relief and geomorphometry: 75 terrain methods and 89 Processing tools. It runs on the NumPy and GDAL libraries supplied by QGIS and installs nothing else. The interface follows the QGIS language, English or Spanish.

In Relief visualization, **Multi-scale topographic position RGB** creates a masked 8-bit RGB image. Red shows broad position, green meso position and blue local position. The Workbench also categorizes TPI landforms when adding the output layer.

## Installation

In QGIS, open **Plugins → Manage and Install Plugins**, search for MorphoDEM and install it. To install a specific version, download its ZIP from the [GitHub releases](https://github.com/jordan-zav/MorphoDEM/releases) and use **Install from ZIP**. Restart QGIS after replacing an older version.

The plugin declares QGIS 3.28–4.99 and is tested on QGIS 3.44.12 and 4.4.1 for Windows.

## Workbench panel

**Raster → MorphoDEM → MorphoDEM** opens the panel.

1. **Input DEM**: choose a single-band DEM in a projected CRS whose horizontal and elevation units match.
2. **Terrain products**: choose a group and a method. The information line shows a short description and its reference.
3. **Parameters**: set the method parameters and press **Add product**. Each product keeps its own parameters and is computed from the original DEM; the list is not a chain of filters.
4. **Outputs**: choose a folder (or leave it blank / check **Save to temporary folder** to use QGIS's session temp folder) and press **Run and add layers**. Each run inside a working folder creates its own timestamped folder with GeoTIFF outputs and JSON manifests. Click **Open last run folder** in the **Run log** tab to inspect it.

**Save recipe** and **Load recipe** store and reuse the product list as portable JSON. The **Run log** tab records outputs and errors.

![Completed run](../docs/images/qgis_workbench_results.png)

Octagon earthworks in Newark, Ohio: simple local relief model (SLRM, 31-pixel window) over multidirectional hillshade. USGS 3DEP 1 m lidar DEM (public domain), reprojected to WGS 84 / UTM zone 17N.

## Processing toolbox

The **MorphoDEM** provider groups its tools by task: Relief visualization; Red relief image map (RRIM); Slope and aspect; Curvature; Topographic position and roughness; Landforms; Hydrology; and Batch, recipes and benchmarks. Every tool shows its description, formula, parameters and references in the help panel of its dialog.

![Processing toolbox](../docs/images/qgis_processing_toolbox.png)

![Geomorphons dialog with its help](../docs/images/qgis_geomorphons_dialog.png)

The tools work in Processing batch mode and in the Model Designer. Tool identifiers stay stable across versions, so saved models keep working. The **Run portable recipe** tool runs a recipe saved from the panel.

![Empty workbench](../docs/images/qgis_workbench_empty.png)

## Good to know

- The seven RRIM variants are experimental visual composites. The **RRIM classic generator** and **RRIM classic RGB composer** reproduce the classic workflow.
- Hydrology tools and Hillshade PCA load the whole DEM. A memory check stops runs estimated above 1024 MiB, configurable through the MORPHODEM_MEMORY_LIMIT_MB environment variable. In the Workbench, an interactive RAM dialog shows available vs. estimated memory with a safe-ceiling marker and lets you approve a higher limit in one click (or open **Advanced options…** for manual MiB, presets and session persistence). See [Scalability](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/SCALABILITY.md).
- No vertical unit conversion is applied.

## Documentation

- [User guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/USER_GUIDE.md)
- [Methods and references](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/METHODS.md)
- [Automation: recipes, Python API and CLI](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/AUTOMATION.md), also included in this ZIP as AUTOMATION.md together with recipe.schema.json and examples
- [Tested scope and limitations](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/LIMITATIONS.md)
- [Issue tracker](https://github.com/jordan-zav/MorphoDEM/issues)

## Presets and output styling

Choose one of the four Workbench presets and click **Load preset** to replace the product list. Archaeological microrelief combines MDOW, SLRM, Local Dominance, VAT and sky-view factor. Structural lineaments combines MDOW, strike, coherence, anisotropic sky-view factor and unsphericity. Landforms and slopes combines slope, TPI landforms, geomorphons, convergence and RSP. Regional geomorphology combines MDOW, MSTP, VRM, local hypsometry, HAND and MFD wetness.

A metric projected DEM scales target windows with its pixel size (geometric mean of both dimensions). Presets use odd windows of 3–101 pixels, with pixel defaults when the physical resolution is unavailable. **Apply perceptual styling** is on by default for finished QGIS layers. It uses discrete classes, zero-centred diverging colours, cyclic angles, grayscale for illumination or sequential colours. Continuous ranges use sampled P2–P98 where appropriate. Style changes affect display only.

**Swath topographic profile** writes elevation statistics along a connected vector line to CSV. **Multi-layer relief blend RGB** combines SLRM, sky-view factor and MDOW hillshade in a masked GeoTIFF. [CLI automation](AUTOMATION.md)
