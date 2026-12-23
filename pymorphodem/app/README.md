# Standalone interface

QGIS is the main MorphoDEM desktop interface; the [user guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/USER_GUIDE.md) covers the plugin.

The standalone interface serves environments without QGIS. It uses the same catalogue of 75 methods and the same numerical core. After python -m pip install morphodem, two standalone commands are available. QGIS exposes 89 Processing tools for the same core.

- morphodem-gui opens the desktop interface (Tk required).
- morphodem-standalone runs compute-batch and benchmark-batch from the command line.

The morphodem command and the Python API cover recipes and automation. Installing the QGIS plugin does not install these commands into another Python environment.

Compose the three-band product from either console. Use morphodem-gui for single-band computation and batch runs.

    morphodem-standalone mstp-rgb --dem dem.tif --out position_rgb.tif --tile-size 512

The QGIS Workbench includes four scale-aware product presets and optional perceptual raster styling on load.

The main morphodem CLI also provides --version, methods, presets, inspect, swath, mstp-rgb and relief-blend-rgb. Presets exports portable recipes, inspect checks DEM geometry and elevation coverage, and swath writes a straight profile CSV. Both RGB commands write masked GeoTIFFs.
