# Releasing MorphoDEM

A release publishes the same reviewed commit to GitHub, PyPI and the QGIS plugin repository.

## Prepare

1. Set the new version in pymorphodem/_version.py and in qgis_plugin/metadata.txt. Update version and date-released in CITATION.cff, and add the changelog entry to CHANGELOG.md and to the changelog field of metadata.txt.
2. Regenerate the method guides with python scripts/generate_methods_reference.py if references changed.
3. Run python -m pytest -q and make sure continuous integration passes on main.
4. Build and check the artifacts from a clean checkout:

        python -m pip install build "twine>=6.1"
        python -m build
        python -m twine check --strict dist/*
        python scripts/build_qgis_plugin.py --out-dir dist/qgis
        python scripts/check_qgis_bundle.py dist/qgis/morphodem_*.zip

5. Install the wheel in a fresh environment outside the repository and run morphodem --help and a short computation.

## Publish

1. Tag the reviewed commit as vX.Y.Z and push the tag.
2. Publish a GitHub release for the tag with the changelog entry and attach the wheel, the source distribution and the plugin ZIP.
3. The published release starts .github/workflows/publish.yml, which rebuilds the distribution, checks that the tag matches the version and uploads it to PyPI through Trusted Publishing. PyPI must list jordan-zav/MorphoDEM, workflow publish.yml and environment pypi as the trusted publisher of morphodem.
4. Upload the plugin ZIP at https://plugins.qgis.org/plugins/morphodem/version/add/. New versions are published after the automatic security scan and the review of the QGIS team.
5. Zenodo archives the GitHub release and assigns a version DOI.

After publishing, install morphodem from PyPI in a fresh environment and check the version.

[Trusted Publishing](https://docs.pypi.org/trusted-publishers/) · [QGIS plugin repository](https://plugins.qgis.org/)
