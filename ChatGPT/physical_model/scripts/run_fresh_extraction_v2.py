"""Run fresh source extraction serially with separate logs and fail-fast behavior."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from audit_native_v1 import SHEETS
from c1_registration_review_v1 import PROJECT, sha256

ap = argparse.ArgumentParser()
ap.add_argument("--output", required=True, type=Path)
ap.add_argument("--slugs", nargs="+", required=True)
ap.add_argument("--mountain-support", type=Path)
a = ap.parse_args()
a.output.mkdir(parents=True, exist_ok=False)
script_dir = Path(__file__).resolve().parent
records = []
for slug in a.slugs:
    source = PROJECT / "Review" / SHEETS[slug][slug == "ela_tarem"]
    if slug == "ela_tarem" and not a.mountain_support:
        raise ValueError("Ela hill art requires fresh mountain/hill separation first")
    cmd = [sys.executable, str(script_dir / "project_python.py"), str(script_dir / "continent_extract_v2.py"),
           slug, str(source), "--root", str(a.output.resolve()), "--lstd", "8", "--win", "5", "--erode", "5", "--lone-auto"]
    if slug == "lp":
        cmd += ["--anno", str(PROJECT / "Review/Lishan and Palantine V2 no grid - freshwater lakes, drainage.png")]
    if slug == "ela_tarem":
        cmd += ["--mountain-support", str(a.mountain_support.resolve())]
    print(f"Starting {slug}", flush=True)
    with (a.output / f"{slug}.log").open("x", encoding="utf-8") as f:
        result = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    records.append({"slug": slug, "source_sha256": sha256(source), "command": cmd, "exit_code": result.returncode})
    with (a.output / f"{slug}_run.json").open("x", encoding="utf-8") as f:
        json.dump(records[-1], f, indent=2)
    print(f"Finished {slug}: {result.returncode}", flush=True)
    if result.returncode: raise SystemExit(result.returncode)
