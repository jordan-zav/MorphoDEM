"""Nine executable GRASS comparisons on the three release-readiness DEMs."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--campaign",type=Path,required=True)
parser.add_argument("--grass",type=Path,required=True)
args=parser.parse_args()
root=Path(os.environ["DEVRESOURCES_SESSION"])/"release_grass";root.mkdir()
records=[]
for case in ("lowland","andes","himalaya"):
    own=root/case;own.mkdir()
    env=os.environ.copy();env["DEVRESOURCES_SESSION"]=str(own)
    source=args.campaign/case/"real_dem_with_voids.tif"
    command=[sys.executable,str(Path(__file__).with_name("validate_grass_reference.py")),
             "--dem",str(source),"--grass",str(args.grass),"--matrix"]
    print("START GRASS matrix:",case,flush=True)
    result=subprocess.run(command,env=env,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=240)
    (own/"runner.log").write_text(result.stdout+result.stderr,encoding="utf-8")
    if result.returncode:raise RuntimeError(f"GRASS comparison failed: {own}")
    report=json.loads((own/"grass_reference/comparison.json").read_text())
    records.append(dict(case=case,**report))
    print("PASS GRASS matrix:",case,flush=True)
(root/"RESULT.json").write_text(json.dumps(dict(status="pass",cases=records),indent=2),encoding="utf-8")
print(root)
