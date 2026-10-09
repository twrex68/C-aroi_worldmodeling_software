#!/usr/bin/env python3
"""
c1_archive_copy_verify_v1.py  --  R72: COPY (never move) the prepared A1/A2 cold bundles to the
author-chosen destination and verify them (author 2026-09-23: destination "F: Elements",
"Plain copy").

For each bundle: copy every member listed in its manifest to
    <DEST>/Cearoi_cold_archive/S10_R72/<bundle>/<original project-relative path>
with shutil.copy2; place the manifest, references.json, the plan and the governing rulings beside
it; then RE-HASH every copied file and compare with the manifest (the rule: zero mismatches, equal
count and bytes). Then a SAMPLE RESTORE: copy two members back into the session scratch area,
re-hash, and open one .npz. Writes a verification report next to the bundle and in
archive_plans/. The project's working copies are NOT touched.

Run:  python c1_archive_copy_verify_v1.py F:\
"""
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
PLANS = PROJECT / "v3_new_world/modeling/archive_plans"
BUNDLES = ["A1_heights_r7_20260918", "A2_b1_terrain_build"]
SIDECARS = [PLANS / "references.json", PLANS / "R7_b1_COLD_BUNDLE_PLAN.md",
            PROJECT / "AUTHOR_RULINGS_2026-09-23_R72.md"]
SCRATCH = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4b7668d9-b728-49a8-a81b-fc8b64981b2b\scratchpad\restore_test")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 23), b""):
            h.update(b)
    return h.hexdigest()


def main():
    dest_root = Path(sys.argv[1]) / "Cearoi_cold_archive" / "S10_R72"
    report = dict(started=datetime.now().isoformat(timespec="seconds"), destination=str(dest_root), bundles={})
    for b in BUNDLES:
        man = json.loads((PLANS / f"{b}_manifest.json").read_text(encoding="utf-8"))
        broot = dest_root / b
        (broot / "_bundle_docs").mkdir(parents=True, exist_ok=True)
        shutil.copy2(PLANS / f"{b}_manifest.json", broot / "_bundle_docs" / f"{b}_manifest.json")
        for s in SIDECARS:
            shutil.copy2(s, broot / "_bundle_docs" / s.name)
        copied = skipped = 0
        for i, m in enumerate(man["members"]):
            src = PROJECT / m["path"]
            dst = broot / m["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists() and dst.stat().st_size == m["bytes"]:
                skipped += 1                     # resumable: verified below by hash anyway
            else:
                shutil.copy2(src, dst)
                copied += 1
            if (i + 1) % 50 == 0:
                print(f"  {b}: {i+1}/{man['files']} copied", flush=True)
        # verify
        bad, nbytes = [], 0
        for m in man["members"]:
            dst = broot / m["path"]
            if not dst.exists():
                bad.append(dict(path=m["path"], problem="missing")); continue
            nbytes += dst.stat().st_size
            if dst.stat().st_size != m["bytes"] or sha(dst) != m["sha256"]:
                bad.append(dict(path=m["path"], problem="hash/size mismatch"))
        ok = not bad and nbytes == man["total_bytes"]
        report["bundles"][b] = dict(files=man["files"], bytes=man["total_bytes"], copied=copied,
                                    already_present=skipped, verified_bytes=nbytes,
                                    mismatches=bad, verified=ok)
        print(f"{b}: {man['files']} files, verify {'PASS' if ok else 'FAIL'} ({len(bad)} problems)", flush=True)

    # sample restore
    SCRATCH.mkdir(parents=True, exist_ok=True)
    samples = []
    for b in BUNDLES:
        man = json.loads((PLANS / f"{b}_manifest.json").read_text(encoding="utf-8"))
        npz = [m for m in man["members"] if m["path"].endswith(".npz")]
        pick = (npz[:1] or man["members"][:1]) + [man["members"][-1]]
        for m in pick:
            src = dest_root / b / m["path"]
            dst = SCRATCH / b / Path(m["path"]).name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            good = sha(dst) == m["sha256"]
            opened = None
            if dst.suffix == ".npz":
                with np.load(dst, allow_pickle=False) as z:
                    opened = {k: list(z[k].shape) for k in list(z.files)[:3]}
            samples.append(dict(bundle=b, path=m["path"], restored_hash_ok=good, npz_opened=opened))
            dst.unlink()
    report["sample_restore"] = samples
    report["finished"] = datetime.now().isoformat(timespec="seconds")
    report["all_verified"] = all(v["verified"] for v in report["bundles"].values()) and all(s["restored_hash_ok"] for s in samples)
    txt = json.dumps(report, indent=1)
    (dest_root / "VERIFICATION_REPORT.json").write_text(txt, encoding="utf-8")
    (PLANS / "COPY_VERIFICATION_REPORT.json").write_text(txt, encoding="utf-8")
    print(f"ALL VERIFIED: {report['all_verified']}  -> {dest_root / 'VERIFICATION_REPORT.json'}")


if __name__ == "__main__":
    main()
