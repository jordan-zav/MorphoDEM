"""Publish complete single-band products; retain interrupted staging files for review."""
from functools import wraps
from inspect import signature
from pathlib import Path
import json
import os
import uuid
from pymorphodem.core.execution import checkpoint


def atomic_product(function):
    contract = signature(function)
    @wraps(function)
    def execute(*args, **kwargs):
        bound = contract.bind(*args, **kwargs)
        source, target = Path(bound.arguments["dem_path"]), Path(bound.arguments["out_path"])
        same = source.resolve() == target.resolve()
        if source.exists() and target.exists():
            same = same or os.path.samefile(source, target)
        if same:
            raise ValueError("Input DEM and output raster must be different files")
        if any(Path(str(target)+suffix).exists() for suffix in (".msk", ".ovr", ".aux.xml")):
            raise ValueError("Output has existing raster sidecars; choose a new output filename")
        write_qml = bound.arguments.get("write_qml", False)
        style = target.with_suffix(".qml")
        if write_qml and style.resolve() in {source.resolve(), target.resolve()}:
            raise ValueError("QML sidecar must differ from the input DEM and output raster")
        checkpoint()
        target.parent.mkdir(parents=True, exist_ok=True)
        staged = target.with_name(f".{target.stem}.{uuid.uuid4().hex}.partial{target.suffix}")
        bound.arguments["out_path"] = staged
        function(*bound.args, **bound.kwargs)
        checkpoint()
        sidecar = Path(str(staged)+".meta.json")
        metadata = json.loads(sidecar.read_text(encoding="utf-8"))
        metadata["published_output"] = str(target.resolve())
        pipeline_path = metadata.get("parameters", {}).get("pipeline_manifest")
        if pipeline_path:
            path = Path(pipeline_path)
            pipeline = json.loads(path.read_text(encoding="utf-8"))
            for stage in pipeline["stages"]:
                if Path(stage["output"]).resolve() == staged.resolve():
                    stage["output"] = str(target)
            path.write_text(json.dumps(pipeline,indent=2,allow_nan=False),encoding="utf-8")
        sidecar.write_text(json.dumps(metadata,indent=2,allow_nan=False),encoding="utf-8")
        os.replace(staged, target)
        os.replace(sidecar, Path(str(target)+".meta.json"))
        if write_qml:
            os.replace(staged.with_suffix(".qml"), style)
        return target
    return execute
