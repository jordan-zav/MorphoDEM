# Tested scope and known limitations

English | [Español](LIMITATIONS.es.md)

## Tested platform

- The Windows ZIP smoke covers QGIS 3.44.12 (Qt 5) and QGIS 4.4.1 (Qt 6) offscreen with isolated profiles. Each host checks 89 Processing tools in eight groups, 75 single-band methods on a projected rectangular grid with NoData, MSTP RGB and Relief Blend RGB internal masks, and Swath Profile on a reprojected vector line. The smoke also covers five renderer families, four presets and 89 Spanish tool labels. Declared range 3.28–4.99.
- The Python package is tested on Windows and Ubuntu with Python 3.10, 3.11 and 3.12. The optional Rust kernels are built and tested in continuous integration but are not part of the published wheel.

## Reference comparisons

- Slope agrees with GDAL central differences within 0.00002 degrees on public DEMs.
- Basic geomorphons agree with GRASS GIS r.geomorphon on every compared interior cell with complete horizons, for nine radius, skip and flatness combinations on three public reliefs.
- The fourteen local methods added in 1.3.0 have full-grid versus tiled checks with rectangular pixels and NoData. Synthetic checks establish numerical behaviour for the tested surfaces, and field interpretation requires independent evidence.

These checks are bounded comparisons. They do not establish field accuracy or equivalence with other software in every configuration.

## Known limitations

- **Experimental RRIM variants.** The seven RRIM variants are MorphoDEM visual composites. They use DEM spacing for gradients and pixel windows for local statistics, and they are not validated reproductions of the classic RRIM. Use the classic RRIM generator and RGB composer for the classic workflow.
- **Relief visualizations.** Local dominance, anisotropic sky-view factor, MSRM and VAT follow documented MorphoDEM formulas inspired by the Relief Visualization Toolbox and support block processing. Hillshade PCA uses a whole-grid decomposition whose memory grows with the number of directions.
- **Curvature.** Profile, plan and mean curvature use a 3×3 stencil and return zero where the squared gradient falls below the applicable threshold (1e-6 for plan curvature, about 0.057 degrees).
- **Openness and sky-view factor.** Rays stop at NoData.
- **Geomorphons.** The basic comparison of Jasiewicz and Stepinski (2013) is implemented; the extended correction and alternative comparison modes are not.
- **Hydrology.** Hydrology tools load the full grid; block size does not bound their memory use. A conservative preflight estimates 512 bytes per cell and stops above 1024 MiB by default, configurable through the MORPHODEM_MEMORY_LIMIT_MB environment variable. The estimate is not an exact limit of process memory. MorphoDEM hydrology supports morphological interpretation on moderate grids. For large catchments or full hydrological analysis, use [WhiteboxTools](https://github.com/jblindsay/whitebox-tools), [GRASS GIS](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html) (r.watershed, r.fill.dir, r.stream.*), [SAGA GIS](https://saga-gis.sourceforge.io/en/index.html) or [TauDEM](https://hydrology.usu.edu/taudem/taudem5/).
- **Units and grids.** Horizontal and vertical units must match. There is no vertical unit conversion, vertical datum inference or support for rotated grids.
- **Cancellation.** Runs stop at safe checkpoints between tiles, directions and hydrology steps, so a native operation may finish before the run responds. Interrupted outputs never replace completed rasters. Intermediate files of the classic RRIM and reserved recipe folders stay on disk; there is no automatic cleanup or resume.

See [Scalability](SCALABILITY.md) for memory and block processing, and [Methods](METHODS.md) for the formula and references of every method.

Iwahashi–Pike thresholds depend on the scene. Divide height and RSP depend on D8 connectivity and the contributing-cell threshold. Cast shadow considers terrain within the configured radius and NoData along a ray invalidates the result.

- Wind exposition estimates terrain shelter and exposure from sampled horizons. Actual wind fields depend on atmospheric and surface conditions beyond the DEM.
- Swath profiles sample eligible cell centres and omit empty bins. Width, step and line alignment govern the sample. The raster API reads the whole DEM. Relief Blend RGB with automatic contrast uses the whole grid. A fixed clip supports halo-based blocks.
