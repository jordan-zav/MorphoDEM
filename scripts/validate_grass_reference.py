"""Compare basic geomorphons with an installed GRASS executable on the same DEM."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--dem",type=Path,required=True)
    parser.add_argument("--grass",type=Path,required=True)
    parser.add_argument("--matrix",action="store_true")
    args=parser.parse_args()
    root=Path(os.environ["DEVRESOURCES_SESSION"])/"grass_reference"
    root.mkdir()
    env=os.environ.copy()
    env["GISBASE"]=str(args.grass)
    env["GRASS_PYTHON"]=sys.executable
    env["GRASS_GUI"]="text"
    env["PATH"]=os.pathsep.join(str(args.grass/p) for p in ("bin","lib","extrabin"))+os.pathsep+env["PATH"]
    env["PYTHONPATH"]=str(args.grass/"etc/python")+os.pathsep+env.get("PYTHONPATH","")
    bootstrap=args.grass/"etc/grass85.py"
    project=root/"location"
    commands=[
        [sys.executable,str(bootstrap),"-c",str(args.dem),str(project),"-e"],
        [sys.executable,str(bootstrap),str(project/"PERMANENT"),"--exec",sys.executable,
         str(Path(__file__).with_name("grass_reference_worker.py")),str(args.dem),str(root)],
    ]
    if args.matrix:commands[1].append("--matrix")
    for index,command in enumerate(commands):
        result=subprocess.run(command,env=env,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=180)
        (root/f"command{index}.log").write_text(result.stdout+result.stderr,encoding="utf-8")
        if result.returncode:
            print(result.stdout,result.stderr)
            raise RuntimeError(f"GRASS comparison failed, see {root}")
    print((root/"comparison.json").read_text())
    print("Evidence:",root)


if __name__=="__main__": main()
