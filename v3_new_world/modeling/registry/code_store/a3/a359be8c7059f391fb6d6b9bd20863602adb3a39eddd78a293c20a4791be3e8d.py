"""Apply author R4: marked contacts are inner foothills, not mountain ink."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT,sha256

ap=argparse.ArgumentParser()
ap.add_argument("--input",type=Path,required=True)
ap.add_argument("--output",type=Path,required=True)
a=ap.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
scripts=Path(__file__).resolve().parent
records=[]
for slug,(_,hill_source) in SHEETS.items():
    old=a.input/slug; new=a.output/slug; new.mkdir()
    rough_path=old/"completed_layers/rough_country_ink.npz"
    glyph_path=old/"glyphs/glyph_classes.npz"
    with np.load(rough_path,allow_pickle=False) as z:
        hills=z["hill"]; inner=z["contact_review"]
    with np.load(glyph_path,allow_pickle=False) as z: support=z["mountain_support"]
    revised_support=support&~inner
    confirmed=hills|inner
    assert np.array_equal(confirmed&~hills,inner&~hills)
    assert not np.any(revised_support&inner)
    meta={"producer":"apply_inner_foothills_v4.py","ruling":"R4: all marked brown contacts are hills touching mountains, the innermost foothills",
          "rough_country_method":"R3 hill evidence union all R3 contact-review marks",
          "mountain_method":"Remove confirmed inner-foothill pixels from mountain support, then rerun source contrast/density and classes",
          "inner_foothill_px":int(inner.sum()),"hill_px_before":int(hills.sum()),"hill_px_after":int(confirmed.sum()),
          "height_status":"not generated; local geography controls height",
          "inputs":{str(p):sha256(p) for p in (rough_path,glyph_path)},"script_sha256":sha256(__file__)}
    np.save(new/"mountain_support.npy",revised_support)
    np.savez_compressed(new/"rough_country_ink.npz",hill=confirmed,inner_foothills=inner,_meta=np.array(json.dumps(meta)))
    source=PROJECT/"Review"/hill_source
    cmd=[sys.executable,str(scripts/"project_python.py"),str(scripts/"continent_extract_v3.py"),slug,str(source),
         "--root",str(new),"--lstd","8","--win","5","--erode","5","--lone-auto",
         "--mountain-support",str(new/"mountain_support.npy")]
    if slug=="lp": cmd += ["--anno",str(PROJECT/"Review/Lishan and Palantine V2 no grid - freshwater lakes, drainage.png")]
    print(f"Reclassifying {slug}: {meta['inner_foothill_px']} pixels confirmed inner foothill ink",flush=True)
    with (new/"extraction.log").open("x",encoding="utf-8") as f:
        result=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    meta.update(command=cmd,exit_code=result.returncode)
    (new/"ruling_application.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    if result.returncode: raise SystemExit(f"{slug} extraction failed; preserved log")
    records.append(meta)
(a.output/"ruling_application.json").write_text(json.dumps({"ruling":"R4","sheets":records},indent=2),encoding="utf-8")
