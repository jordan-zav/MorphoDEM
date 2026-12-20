# Standalone interface

QGIS is the main MorphoDEM desktop interface; the [user guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/USER_GUIDE.md) covers the plugin.

The standalone interface serves environments without QGIS. It uses the same catalogue of 53 methods and the same numerical core. After python -m pip install morphodem, two commands are available:

- morphodem-gui opens the desktop interface (Tk required).
- morphodem-standalone runs compute-batch and benchmark-batch from the command line.

The morphodem command and the Python API cover recipes and automation. Installing the QGIS plugin does not install these commands into another Python environment.
