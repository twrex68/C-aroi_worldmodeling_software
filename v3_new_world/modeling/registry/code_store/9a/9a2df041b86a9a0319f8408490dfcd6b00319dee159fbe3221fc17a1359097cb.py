"""Proposed placements derived directly from fresh hill-art native masks."""
import argparse
import subprocess
import sys
from pathlib import Path
from audit_native_v1 import SHEETS

ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,required=True)
ap.add_argument("--targets",type=Path,required=True)
a=ap.parse_args()
for slug in SHEETS:
    root=a.root/slug
    if (root/"placement/report.json").exists(): continue
    for attempt in range(2,4):
        out=root/f"placement_attempt{attempt}"
        if out.exists():
            if (out/"report.json").exists(): break
            continue
        print(f"Fitting {slug}, attempt {attempt}",flush=True)
        scripts=Path(__file__).resolve().parent
        cmd=[sys.executable,str(scripts/"project_python.py"),str(scripts/"refit_registration_v2.py"),
             "--slug",slug,"--masks",str(root/f"intermediates/rf1/{slug}_rf1_masks.npz"),
             "--targets",str(a.targets),"--output",str(out)]
        with (root/f"placement_attempt{attempt}.log").open("x",encoding="utf-8") as f:
            result=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
        if result.returncode==0: break
    else: raise SystemExit(f"{slug} placement failed; attempts preserved")
