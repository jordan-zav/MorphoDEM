# Changelog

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

- Shipped 53 terrain methods and 64 Processing tools with updated icons and bilingual documentation.
- Added micro-relief visualizations, HAND and Strahler stream order.
- Corrected plan curvature on nearly flat terrain and preserved the DEM mask in classic RRIM slope outputs.
