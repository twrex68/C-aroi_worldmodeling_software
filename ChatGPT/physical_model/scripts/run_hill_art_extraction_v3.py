"""Fresh source-only hill-art extraction for every continent, author ruling R3."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT,sha256

ap=argparse.ArgumentParser()
ap.add_argument("--output",type=Path,required=True)
a=ap.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
scripts=Path(__file__).resolve().parent
manifest={"_meta":"R3 all ten authoritative hill-art sheets; no base subtraction or old masks", "sheets":{}}
for slug,(_,hill) in SHEETS.items():
    source=PROJECT/"Review"/hill
    root=a.output/slug
    root.mkdir()
    print(f"Separating {slug}",flush=True)
    commands=[
        [sys.executable,str(scripts/"project_python.py"),str(scripts/"separate_hill_art_v3.py"),
         "--slug",slug,"--output",str(root/"glyphs")],
        [sys.executable,str(scripts/"project_python.py"),str(scripts/"continent_extract_v3.py"),
         slug,str(source),"--root",str(root),"--lstd","8","--win","5","--erode","5","--lone-auto",
         "--mountain-support",str(root/"glyphs/mountain_support.npy")]]
    if slug=="lp": commands[1]+=["--anno",str(PROJECT/"Review/Lishan and Palantine V2 no grid - freshwater lakes, drainage.png")]
    for stage,cmd in zip(("separation","extraction"),commands):
        with (root/f"{stage}.log").open("x",encoding="utf-8") as f:
            result=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        record={"command":cmd,"exit_code":result.returncode,"source_sha256":sha256(source)}
        (root/f"{stage}_run.json").write_text(json.dumps(record,indent=2),encoding="utf-8")
        if result.returncode: raise SystemExit(f"{slug} {stage} failed; see preserved log")
    manifest["sheets"][slug]={"source":str(source),"source_sha256":sha256(source),"root":str(root)}
    print(f"Extracted {slug}",flush=True)
(a.output/"source_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
