"""Run the previously authorized bounded search on freshly extracted masks."""
import argparse
from pathlib import Path
from audit_native_v1 import SHEETS
from refit_registration_v2 import run

ap=argparse.ArgumentParser()
ap.add_argument("--root",type=Path,required=True)
ap.add_argument("--ela-root",type=Path,required=True)
ap.add_argument("--targets",type=Path,required=True)
ap.add_argument("--output",type=Path,required=True)
ap.add_argument("--slugs",nargs="+")
a=ap.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
for slug in SHEETS:
    if slug=="kethara": continue  # Already saved separately against corrected targets.
    if a.slugs and slug not in a.slugs: continue
    root=a.ela_root if slug=="ela_tarem" else a.root
    print(slug,flush=True)
    run(slug,root/f"intermediates/rf1/{slug}_rf1_masks.npz",a.targets,a.output/slug)
