"""Download/reuse a pinned public DEM without using private project data."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

SOURCE = "https://raw.githubusercontent.com/pysheds/pysheds/f55659b64394240b5dd640c07c089e748821a93f/data/dem.tif"
SHA256 = "b6ed6303945b0d85b59c314df8a265c91a85b9768dc70dff3c5df35970e49b6b"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():
        data=args.out.read_bytes()
    else:
        with urlopen(SOURCE,timeout=60) as response:
            data=response.read(10*1024**2)
    if hashlib.sha256(data).hexdigest()!=SHA256:
        raise ValueError("DEM checksum mismatch; existing files are preserved")
    args.out.parent.mkdir(parents=True,exist_ok=True)
    if not args.out.exists():
        with args.out.open("xb") as handle: handle.write(data)
    manifest=dict(source=SOURCE,sha256=SHA256,bytes=len(data),purpose="public reproducible terrain example",
                  note="Implementation checks, not field truth; not bundled with the plugin")
    Path(str(args.out)+".source.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(args.out)


if __name__=="__main__": main()
