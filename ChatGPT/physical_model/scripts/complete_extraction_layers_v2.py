"""Fresh hill ink and re-rasterized author passes; never reads old field arrays."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import cv2
import numpy as np
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT, sha256

ap=argparse.ArgumentParser()
ap.add_argument("--root",type=Path,required=True)
ap.add_argument("--ela-root",type=Path,required=True)
ap.add_argument("--ela-glyphs",type=Path,required=True)
a=ap.parse_args()
scripts=Path(__file__).resolve().parent
for slug,(base,hill) in SHEETS.items():
    root=a.ela_root if slug=="ela_tarem" else a.root
    directory=root/"intermediates/rf1"
    if slug!="ela_tarem":
        cmd=[sys.executable,str(scripts/"project_python.py"),str(scripts/"extract_hill_ink_v2.py"),slug,
             str(PROJECT/"Review"/base),str(PROJECT/"Review"/hill),"--root",str(root.resolve())]
        if slug=="kal_ushar": cmd += ["--reg"]
        print(f"Hill ink {slug}",flush=True)
        with (root/f"{slug}_hill.log").open("x",encoding="utf-8") as f:
            subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
    else:
        with np.load(a.ela_glyphs,allow_pickle=False) as z:
            hill_mask=z["hill"]; hill_meta=str(z["_meta"])
        np.savez_compressed(directory/f"{slug}_hill_ink_v2.npz",hill=hill_mask,_meta=np.array(hill_meta))
    with np.load(directory/f"{slug}_rf1_masks.npz",allow_pickle=False) as z:
        land=z["land"]; auto=z["passes"]
    pid=np.zeros(land.shape,np.uint8)
    provenance={"producer":"complete_extraction_layers_v2.py", "method":"Fresh automatic passes plus re-rasterized recorded author polygons; no old pass arrays", "source":None}
    if slug in ("lp","alturasia"):
        path=PROJECT/f"v3_new_world/modeling/intermediates/rf1/{slug}_manual_passes.json"
        manual=json.loads(path.read_text(encoding="utf-8"))
        provenance.update(source=str(path),source_sha256=sha256(path))
        for p in manual["passes"]:
            polygons=[np.array(poly,np.int32) for poly in p["arms"].values()] if p.get("kind")=="junction" else [cv2.convexHull(np.array(p["hull_xy"],np.int32))]
            cv2.fillPoly(pid,[poly.reshape(-1,1,2) for poly in polygons],int(p["id"]))
        pid[~land]=0
    path=directory/f"{slug}_passes_v2.npz"
    if path.exists(): raise FileExistsError(path)
    np.savez_compressed(path,pass_auto=auto,pass_id=pid,_meta=np.array(json.dumps(provenance)))
    print(f"Completed hill/pass layers {slug}",flush=True)
