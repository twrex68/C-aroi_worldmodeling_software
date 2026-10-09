"""builder_GV8: prove the two null paths bit-exact (np.array_equal on the arrays; sha256 + exact JSON diff on the
reports)."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"


def sha256_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare_pair(tag, slug):
    d7 = RUNS / f"{tag}_v7"
    d8 = RUNS / f"{tag}_v8"
    print(f"\n=== {tag} ===")
    for arrname in (f"{slug}_glacial.npy", f"{slug}_glacial_touched.npy"):
        a7 = np.load(d7 / arrname)
        a8 = np.load(d8 / arrname)
        eq = np.array_equal(a7, a8)
        print(f"  {arrname}: array_equal={eq}  sha256_v7={sha256_of(d7/arrname)[:16]}...  sha256_v8={sha256_of(d8/arrname)[:16]}...")
        assert eq, f"{tag}/{arrname} NOT bit-exact"

    r7 = json.loads((d7 / "report.json").read_text(encoding="utf-8"))
    r8 = json.loads((d8 / "report.json").read_text(encoding="utf-8"))
    diffs = {}
    for k in set(r7) | set(r8):
        if r7.get(k) != r8.get(k):
            diffs[k] = (r7.get(k), r8.get(k))
    print(f"  report.json top-level diffs: {list(diffs.keys())}")
    for k, (a, b) in diffs.items():
        print(f"    {k}: v7={a!r}  v8={b!r}")

    c7p = d7 / "control_carve_report.json"
    c8p = d8 / "control_carve_report.json"
    if c7p.exists() or c8p.exists():
        c7 = json.loads(c7p.read_text(encoding="utf-8")) if c7p.exists() else None
        c8 = json.loads(c8p.read_text(encoding="utf-8")) if c8p.exists() else None
        same_bytes = c7p.exists() and c8p.exists() and sha256_of(c7p) == sha256_of(c8p)
        print(f"  control_carve_report.json byte-identical: {same_bytes}")
        if not same_bytes and c7 is not None and c8 is not None:
            cdiffs = {k: (c7.get(k), c8.get(k)) for k in set(c7) | set(c8) if c7.get(k) != c8.get(k)}
            print(f"    control report diffs: {list(cdiffs.keys())}")
            for k, (a, b) in cdiffs.items():
                print(f"      {k}: v7={a!r} v8={b!r}")
    else:
        print("  (no control_carve_report.json -- no --control given, as expected for null path 1)")


compare_pair("null1", "ela_tarem")
compare_pair("null2", "ela_tarem")


def compare_v9(tag, slug):
    """v9 vs v7 (not v8, since v8's docstring differs from v9's too -- the array/control-report CONTENT is what
    matters): same bit-exactness checks, but control_carve_report.json's "schema" key is EXPECTED to differ
    (v2 -> v3, v9 item 5) -- reported separately, not asserted equal."""
    d7 = RUNS / f"{tag}_v7"
    d9 = RUNS / f"{tag}_v9"
    print(f"\n=== {tag} (v9 vs v7) ===")
    for arrname in (f"{slug}_glacial.npy", f"{slug}_glacial_touched.npy"):
        a7 = np.load(d7 / arrname)
        a9 = np.load(d9 / arrname)
        eq = np.array_equal(a7, a9)
        print(f"  {arrname}: array_equal={eq}  sha256_v7={sha256_of(d7/arrname)[:16]}...  sha256_v9={sha256_of(d9/arrname)[:16]}...")
        assert eq, f"{tag}/{arrname} NOT bit-exact (v9 vs v7)"
    c7p = d7 / "control_carve_report.json"
    c9p = d9 / "control_carve_report.json"
    if c7p.exists() or c9p.exists():
        c7 = json.loads(c7p.read_text(encoding="utf-8")) if c7p.exists() else None
        c9 = json.loads(c9p.read_text(encoding="utf-8")) if c9p.exists() else None
        cdiffs = {k: (c7.get(k), c9.get(k)) for k in set(c7) | set(c9) if c7.get(k) != c9.get(k)} if (c7 and c9) else {}
        print(f"  control_carve_report.json diffs: {list(cdiffs.keys())}")
        for k, (a, b) in cdiffs.items():
            print(f"    {k}: v7={a!r}  v9={b!r}")
    else:
        print("  (no control_carve_report.json -- no --control given, as expected for null path 1)")


compare_v9("null1", "ela_tarem")
compare_v9("null2", "ela_tarem")
