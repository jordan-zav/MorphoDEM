# Publishing MorphoDEM

Build from the reviewed commit in a fresh checkout. Match pymorphodem/_version.py and qgis_plugin/metadata.txt, update CHANGELOG.md and run the full suite.

## TestPyPI rehearsal

Use an empty dist directory. Create a TestPyPI account and supply its upload token to Twine when prompted. After uploading, install NumPy from PyPI in a fresh environment and fetch only MorphoDEM from TestPyPI. Run the commands outside the checkout.

    python -m pip install build "twine>=6.1"
    python -m build
    python -m twine check --strict dist/*
    python -m twine upload --repository testpypi dist/*

    python -m pip install numpy
    python -m pip install --no-deps --index-url https://test.pypi.org/simple/ morphodem==1.1.0
    python -c "import pymorphodem; print(pymorphodem.__version__)"
    morphodem --help

## Production release

For the first release, register a pending Trusted Publisher for morphodem in the PyPI account publishing settings. For an existing project use its Publishing settings. Enter GitHub owner jordan-zav, repository MorphoDEM, workflow filename publish.yml and environment pypi. Create the matching GitHub environment and set its release approval rules.

After the TestPyPI check passes, tag that same reviewed commit v1.1.0 and publish a GitHub Release for the tag. The published release triggers the workflow to rebuild, check the tag and upload the artifacts using OIDC. Verify the version, README images and downloads on PyPI.

[TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/) · [Trusted Publishing](https://docs.pypi.org/trusted-publishers/)
