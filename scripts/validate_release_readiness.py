"""Three independent QGIS processes: real reliefs, ZIP installation and restart."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--bundle",type=Path,required=True)
args=parser.parse_args()
root=Path(os.environ["DEVRESOURCES_SESSION"])/"release_readiness";root.mkdir()
cases=[]
for index,case in enumerate(("lowland","andes","himalaya")):
    print("START release case:",case,flush=True)
    command=[sys.executable,str(Path(__file__).with_name("release_case_worker.py")),
        "--root",str(root),"--bundle",str(args.bundle),"--case",case]
    if index==0:command.append("--install")
    log=root/(case+".log")
    with log.open("w",encoding="utf-8") as handle:
        result=subprocess.run(command,stdout=handle,stderr=subprocess.STDOUT,timeout=600)
    if result.returncode:
        print(log.read_text(encoding="utf-8",errors="replace")[-12000:],flush=True)
        raise RuntimeError(f"Release case failed: {case}; evidence {root}")
    report=json.loads((root/case/"RESULT.json").read_text())
    cases.append(report)
    print("PASS release case:",case,report["shape"],report["elevation_range_m"],flush=True)
report=dict(status="pass",cases=cases,bundle=str(args.bundle),
    scope="QGIS 3.44.12 Windows; automated Qt/Processing workflow, not a human field session")
(root/"RESULT.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("Evidence:",root,flush=True)
