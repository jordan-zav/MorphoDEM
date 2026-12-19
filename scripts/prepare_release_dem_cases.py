"""Cache public Terrain Tiles HGT sources for the release-readiness campaign."""
import gzip
import hashlib
import json
import os
from pathlib import Path
from urllib.request import urlopen


def main():
    root=Path(os.environ["DEVRESOURCES_ROOT"])/"Shared/benchmarks/MorphoDEM/terrain_tiles"
    root.mkdir(parents=True,exist_ok=True)
    sources=[]
    for name in ("S14W072","N27E086"):
        url=f"https://elevation-tiles-prod.s3.amazonaws.com/skadi/{name[:3]}/{name}.hgt.gz"
        compressed=root/(name+".hgt.gz")
        if not compressed.exists():
            with urlopen(url,timeout=60) as response:
                content=response.read(64*1024**2)
            if len(content)>=64*1024**2:raise ValueError("Unexpected download size")
            # Check the complete gzip stream before caching it.
            raw=gzip.decompress(content)
            if len(raw) not in (1201*1201*2,3601*3601*2):raise ValueError("Invalid HGT dimensions")
            with compressed.open("xb") as handle:handle.write(content)
        content=compressed.read_bytes()
        raw=gzip.decompress(content)
        destination=root/(name+".hgt")
        if destination.exists():
            if hashlib.sha256(destination.read_bytes()).digest()!=hashlib.sha256(raw).digest():
                raise ValueError(f"Existing HGT differs: {destination}")
        else:
            with destination.open("xb") as handle:handle.write(raw)
        record=dict(tile=name,url=url,compressed_sha256=hashlib.sha256(content).hexdigest(),
            hgt_sha256=hashlib.sha256(raw).hexdigest(),path=str(destination),
            attribution="Terrain Tiles / Mapzen, AWS Open Data; see https://github.com/tilezen/joerd/blob/master/docs/attribution.md")
        sources.append(record)
        print(json.dumps(record),flush=True)
    (root/"sources.json").write_text(json.dumps(sources,indent=2),encoding="utf-8")


if __name__=="__main__":main()
