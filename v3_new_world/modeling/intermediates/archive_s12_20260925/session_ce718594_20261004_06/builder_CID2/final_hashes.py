"""Compute sha256 for every deliverable file in this workspace, for the final report."""
import hashlib
import json
from pathlib import Path

WORKDIR = Path(__file__).resolve().parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


FILES = [
    "cid_lib2.py", "plate_geom.py", "run_build2.py", "run_plates2.py",
    "continent_summary2.json", "run_report2.json", "diff_table.json", "deviation_report.json",
    "determinism_report.json", "registration_report.json",
    "lp_continent_split_plate_CONFIRM.png", "arisca_ulthwain_continent_split_plate_CONFIRM.png",
] + [f"{slug}_continent_ids.npy" for slug in
     ["ela_tarem", "alturasia", "kal_torith", "kal_ushar", "karas_guran", "kethara", "maris",
      "polnaria", "sironia", "farhold_group", "lp", "arisca_ulthwain"]
     ] + [f"{slug}_continent_ids.json" for slug in
          ["ela_tarem", "alturasia", "kal_torith", "kal_ushar", "karas_guran", "kethara", "maris",
           "polnaria", "sironia", "farhold_group", "lp", "arisca_ulthwain"]]

out = {}
for name in FILES:
    p = WORKDIR / name
    if p.exists():
        out[name] = dict(sha256=sha256_file(p), size_bytes=p.stat().st_size)
    else:
        out[name] = dict(missing=True)

print(json.dumps(out, indent=2))
with open(WORKDIR / "final_hashes.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
