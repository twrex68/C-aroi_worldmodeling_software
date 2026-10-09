#!/usr/bin/env python3
"""
c1_s13_continent_ids_v1.py (the integrator, 2026-10-04; R126) -- track the continent-ID rasters built from THE AUTHOR'S
corrected split lines (R126-1: the yellow lines on the two corrected plates are the authoritative Lishan/Palantine and
Ulthwain/Arisca boundaries; R126-2: Lishan west, Palantine east; Ulthwain west, Arisca east).

Copies the verified builder outputs (builder_CID2, determinism-proven, registration per the R124-2 precedent) into one
rf1 generation with sha256 verification of every file and a manifest binding the author's source images.

    python c1_s13_continent_ids_v1.py --src <builder_CID2 dir> --out <rf1 generation dir>
"""
import argparse
import hashlib
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SLUGS = ["ela_tarem", "lp", "arisca_ulthwain", "alturasia", "kal_torith", "karas_guran", "kethara", "kal_ushar",
         "maris", "sironia", "polnaria", "farhold_group"]
AUTHOR_IMAGES = [ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png",
                 ROOT / "Review" / "Cearoi reference images" / "arisca_ulthwain_continent_split_plate corrected.png"]


def sha(p, chunk=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    src = Path(a.src)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    files = {}
    for s in SLUGS:
        for ext in (".npy", ".json"):
            f = src / f"{s}_continent_ids{ext}"
            assert f.exists(), f
            shutil.copy2(f, out / f.name)
            h1, h2 = sha(f), sha(out / f.name)
            assert h1 == h2
            files[f.name] = h1
    for name_src, name_dst in (("continent_summary2.json", "continent_summary.json"),
                               ("run_report2.json", "builder_run_report.json")):
        f = src / name_src
        shutil.copy2(f, out / name_dst)
        files[name_dst] = sha(out / name_dst)
    man = dict(schema="cearoi_continent_ids_v1", date=str(date.today()), authority="R126 (the author's yellow lines); R117-9 (per-continent endorheic quota)",
               names=dict(lp={1: "Lishan (west)", 2: "Palantine (east)"}, arisca_ulthwain={1: "Ulthwain (west)", 2: "Arisca (east)"},
                          note="every other sheet one continent under its own name; farhold_group its own"),
               author_source_images={str(p.relative_to(ROOT)): sha(p) for p in AUTHOR_IMAGES},
               builder_workspace=str(src), files_sha256=files)
    (out / "continent_ids_manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(json.dumps(dict(files=len(files), out=str(out)), indent=1))


if __name__ == "__main__":
    main()
