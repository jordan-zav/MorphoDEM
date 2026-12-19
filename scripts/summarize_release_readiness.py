"""Evaluate the previously declared 1.0 acceptance gates from saved evidence."""
import argparse
import hashlib
import json
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
for name in ("campaign","grass","benchmark","regression","bundle","out"):
    parser.add_argument("--"+name,type=Path,required=True)
args=parser.parse_args()
def load(path):return json.loads(path.read_text(encoding="utf-8-sig"))
campaign=load(args.campaign/"RESULT.json")
grass=load(args.grass/"RESULT.json")
benchmark=load(args.benchmark/"RESULT.json")
regression=load(args.regression/"RESULT.json")
sha=hashlib.sha256(args.bundle.read_bytes()).hexdigest()
cases=campaign["cases"]
comparisons=[config for case in grass["cases"] for config in case["configurations"]]
gates=dict(
    three_real_reliefs=len(cases)==3 and all(c["status"]=="pass" for c in cases),
    installed_and_restarted=cases[0]["installation"]=="fresh ZIP installation" and all("reopened" in c["installation"] for c in cases[1:]),
    exact_bundle_tested=all(c["bundle_sha256"]==sha for c in cases),
    named_processing_runs=sum(c["named_processing_algorithms"] for c in cases)==96,
    grids_masks_and_replay=all(c["whole_vs_tiled"]==c["classic_grid_mask"]==c["panel_task_loaded_layers"]==c["recipe_replay"]=="pass" for c in cases),
    independent_slope=all(c["slope_gdal_max_error_deg"]<2e-4 for c in cases),
    independent_geomorphons=len(comparisons)==9 and all(c["cells"]>0 and c["disagreements"]==0 for c in comparisons),
    large_windowed_run=benchmark["shape"]==[4096,4096] and benchmark["classic_grid_and_nodata"]=="pass" and benchmark["memory_gate_passed"],
    oversized_hydrology_guard=benchmark["oversized_global_hydrology_rejected"] is True,
    qgis_regression=regression["status"]=="pass" and regression["registered_algorithms"]==43 and regression["unload_during_active_task"]=="pass",
)
report=dict(status="pass" if all(gates.values()) else "fail",version_tested="0.5.2",bundle_sha256=sha,
    recommendation="approved_1.0.0_candidate" if all(gates.values()) else "not_approved",
    support_scope="QGIS 3.44.12, Windows, Python/GDAL bundle; RRIM experimental methods retain that label",
    release_number_changed=False,published=False,gates=gates,
    cell_configuration_comparisons=sum(c["cells"] for c in comparisons),
    note="Comparison cells are repeated across parameter settings, not independent field observations",
    campaign=campaign,grass=grass,benchmark=benchmark,regression=regression)
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(dict(status=report["status"],recommendation=report["recommendation"],gates=gates),indent=2))
if not all(gates.values()):raise RuntimeError("Release readiness gate failed")
