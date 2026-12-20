# Standalone compatibility interface

QGIS is the primary MorphoDEM desktop interface. The [plugin guide](https://github.com/jordan-zav/MorphoDEM/blob/main/docs/USER_GUIDE.md) covers the workbench, ZIP installation and Processing tools.

The standalone GUI is retained for existing users and environments without
QGIS. It uses the shared catalogue of 53 methods. The launchers are morphodem-gui and run_standalone_gui.bat in a configured environment. The separate morphodem-standalone command provides
compute-batch and benchmark-batch.

The primary morphodem CLI and Python API support portable recipe automation.
No new standalone installer has been produced. Method, memory and validation
limits are the same as in the shared core. See the development guide for Python
package setup; installing the QGIS ZIP does not install standalone command entry
points into another Python environment.
