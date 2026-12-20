import configparser
import importlib.util
import json
import subprocess
import sys
import zipfile
from pathlib import Path


def test_plugin_zip_contains_a_standalone_python_core_and_verified_manifest(tmp_path):
    repo = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("mdem_bundle_builder", repo / "scripts" / "build_qgis_plugin.py")
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    bundle = builder.build_plugin(repo, tmp_path)
    with zipfile.ZipFile(bundle) as archive:
        names = set(archive.namelist())
        prefix = "morphodem/"
        for readme, suffix in (("README.md", ""), ("README.es.md", "_es")):
            guide = archive.read(prefix + readme).decode("utf-8")
            for view in ("workbench_empty", "workbench_results", "processing_toolbox", "geomorphons_dialog"):
                path = f"images/qgis_{view}{suffix}.png"
                other = "" if suffix else "_es"
                assert f"](images/qgis_{view}{other}.png)" not in guide
                assert f"]({path})" in guide
                assert archive.read(prefix + path) == (repo / "docs" / path).read_bytes()
        from pymorphodem import __version__

        metadata = configparser.ConfigParser()
        metadata.read_string(archive.read(prefix + "metadata.txt").decode("utf-8"))
        assert metadata["general"]["version"] == __version__
        assert prefix + "vendor/pymorphodem/streaming.py" in names
        assert prefix + "workbench.py" in names
        assert prefix + "recipe_algorithm.py" in names
        assert prefix + "vendor/pymorphodem/recipes.py" in names
        assert prefix + "AUTOMATION.md" in names
        assert prefix + "recipe.schema.json" in names
        assert prefix + "examples/terrain_recipe.json" in names
        assert prefix + "method_algorithm.py" in names
        assert prefix + "vendor/pymorphodem/core/raster_backend.py" in names
        assert prefix + "vendor/pymorphodem/core/hydrology.py" in names
        assert not any(part.startswith(".") or part == "__pycache__"
                       for name in names for part in name.split("/"))
        assert prefix + "compat.py" in names
        assert metadata["general"]["qgisMinimumVersion"] == "3.28"
        assert metadata["general"]["qgisMaximumVersion"] == "4.99"
        assert not any(name.endswith((".pyd", "auth.json")) for name in names)
        manifest = json.loads(archive.read(prefix + "bundle_manifest.json"))
        assert "GDAL (provided by QGIS)" in manifest["runtime_dependencies"]
        assert not any("rasterio" in dependency.lower() for dependency in manifest["runtime_dependencies"])
        for item in manifest["files"]:
            assert len(archive.read(item["path"])) == item["size"]
        archive.extractall(tmp_path / "installed")
    # Run outside the checkout: imports must resolve to the bundled Python core.
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); "
        "from morphodem.suite_imports import ensure_suite_importable; "
        "ensure_suite_importable(); import pymorphodem; print(pymorphodem.__file__)"
    )
    result = subprocess.run([sys.executable, "-c", code, str(tmp_path / "installed")],
                            cwd=tmp_path, check=True, capture_output=True, text=True)
    assert str(tmp_path / "installed" / "morphodem" / "vendor") in result.stdout
