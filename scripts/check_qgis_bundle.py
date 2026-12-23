"""Verify ZIP integrity and byte agreement with the current source tree."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("bundle",type=Path)
args=parser.parse_args()
repo=Path(__file__).resolve().parents[1]
prefix="morphodem/"
with zipfile.ZipFile(args.bundle) as archive:
    assert archive.testzip() is None
    manifest=json.loads(archive.read(prefix+"bundle_manifest.json"))
    for item in manifest["files"]:
        data=archive.read(item["path"])
        if "sha256" in item:
            assert hashlib.sha256(data).hexdigest()==item["sha256"],item["path"]
        elif "size" in item:
            assert len(data)==item["size"],item["path"]
        relative=item["path"][len(prefix):]
        if relative.startswith("vendor/"):
            source = repo/relative[len("vendor/"):]
        elif relative.startswith("examples/"):
            source = repo/"examples/automation"/relative[len("examples/"):]
        elif relative in ("AUTOMATION.md","AUTOMATION.es.md","recipe.schema.json") or relative.startswith("images/"):
            source = repo/"docs"/relative
        elif relative=="LICENSE":
            source = repo/relative
        else:
            source = repo/"qgis_plugin"/relative
        expected = source.read_bytes()
        if relative in {"README.md", "README.es.md"}:
            expected = expected.replace(b"](../docs/images/qgis_", b"](images/qgis_")
        assert data == expected, str(source)
print(json.dumps(dict(status="pass",files=len(manifest["files"]),
    bundle=str(args.bundle),sha256=hashlib.sha256(args.bundle.read_bytes()).hexdigest()),indent=2))
