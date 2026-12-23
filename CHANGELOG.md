# Changelog

## 1.3.2 (2026-12-23)

- Simplified the QGIS Workbench RAM dialog with progressive disclosure: compact default view with live stacked RAM bar chart, safe-ceiling marker, and three buttons (**Allow safe limit**, **Cancel**, **Advanced options…**).
- Added an **Open last run folder** button in the Workbench **Run log** tab to open the timestamped run folder (`recipe_run_manifest.json` and `workflow.json`).
- Wrapped the remaining Workbench DEM validation errors in `ui(...)` for full automatic English/Spanish coverage.
- Synced bilingual plugin README and scalability documentation.

## 1.3.1 (2026-12-23)

- Added cross-platform system RAM telemetry (`pymorphodem.core.memory.get_system_memory_mib`, pure stdlib) and structured `MemoryBudgetExceededError` (subclass of `MemoryError`).
- Added an interactive RAM limit dialog in the QGIS Workbench (`qgis_plugin/memory_dialog.py`, Qt 5 and Qt 6, EN/ES) displaying a stacked horizontal bar chart of used, estimated and remaining free RAM, a spinbox for the new limit, a session-remember checkbox and an **Allow and run** button.
- Added a "Save to temporary folder (no folder needed)" checkbox in the QGIS Workbench Outputs panel (`QgsProcessingUtils.tempFolder()`), so users can generate temporary layers without picking an output directory.
- Documented the QGIS Python Console one-liner and permanent environment variable setting in `docs/SCALABILITY.md` and `docs/SCALABILITY.es.md`.

## 1.3.0 (2026-12-22)

- Added headless QGIS QML symbology export with --write-qml on compute, compute-batch and run-recipe, and write_qml_style in Python.

- Added convergence index, local hypsometric integral, diurnal anisotropic heat, ten-class TPI landforms and sky illumination.
- Added the masked MSTP RGB compositor to Python, the CLI, recipes and QGIS.
- Added the slope-first Python entry points compute_array, compute_raster and compute_batch. Existing RRIM entry points and saved Processing method indices retain their behaviour.
- Added English and Spanish method-selection guides, direct Python examples and method references. Updated citation metadata and removed the unused scientific dependency extra.

- Appended 12 methods covering structure tensors, divide height and relative slope position, texture and Iwahashi–Pike classification, MDOW and cast shadows, Jenness area ratio, unsphericity, difference curvature and rotor.
- Appended Perona–Malik smoothing, maximal and minimal curvature, surface convexity and wind exposition. The catalogue has 75 methods and 89 Processing tools.
- Added the metric swath-profile CSV and masked Relief Blend RGB tools in Python, the CLI and QGIS. Relief Blend RGB supports portable recipes and fixed-contrast blocks.
- Added CLI version, method and preset discovery, recipe export and DEM inspection. Recaptured the QGIS Workbench and Processing interface in English and Spanish.
- Added four resolution-aware product presets and optional automatic cartographic styling in the QGIS Workbench.

## 1.2.2

- The classic RRIM generator no longer returns an empty slope for DEMs that declare no NoData and contain large flat areas at elevation 0, such as coastal DEMs with the sea at 0. QGIS native slope now receives a virtual copy of the DEM with an unused NoData value; the source DEM is not modified.

## 1.2.1

- The classic RRIM generator now creates the normalized slope and differential openness layers by default, since they are the published RRIM display layers.

## 1.2.0

- Added QGIS 4 and Qt 6 compatibility while retaining QGIS 3.28 as the minimum version. Processing IDs and method order are unchanged.
- Clarified the scope of morphological hydrology in English and Spanish. Memory checks now recommend dedicated tools for large catchments.

## 1.1.1

- Rewrote the QGIS plugin guide and the documentation index, added a tested scope and limitations page in English and Spanish, and corrected the scalability and hydrology notes.
- Renamed the Spanish guides to the *.es.md pattern.
- Tool help links now point to the documentation of the installed version.
- Comparison reports and recommendation notes from the API and CLI are written in English.
- Removed internal development records from the source repository.

## 1.1.0

- Grouped QGIS Processing tools by task and gave them readable names.
- Illustrated the workbench and Processing documentation with QGIS screenshots.
- Prepared a pure Python distribution named morphodem. The API, numerical core, CLI and standalone application now install under pymorphodem.
- Documented every method with a short description, the implemented formula, parameters and verified references to the original and current sources, shown in each tool's help, the workbench and the bilingual guides docs/METHODS.md and docs/METHODS.es.md.
- Translated the workbench and every Processing tool, group and parameter into Spanish when QGIS runs in Spanish.
- Rendered screenshots in English and Spanish, with a real 1 m LiDAR example.

## 1.0.1

- Recorded file sizes in the QGIS bundle manifest to avoid false positives during repository scanning.

## 1.0.0

- Shipped 53 terrain methods and 82 Processing tools with updated icons and bilingual documentation.
- Added micro-relief visualizations, HAND and Strahler stream order.
- Corrected plan curvature on nearly flat terrain and preserved the DEM mask in classic RRIM slope outputs.
