"""[builder_V25PROOF] Compare a v43 run's outputs against the corresponding v41 run: np.array_equal on every
saved array, sha256 of each file, and a report.json diff restricted to the gates dict + the keys a gate-only patch
could plausibly touch (one_summit_per_lone, lone_summit_violations, lone_summit_list) -- everything else in the
report must match exactly too (seconds/pid naturally differ and are excluded).
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SLUG = "alturasia"
ARRAYS = [f"{SLUG}_lem.npy", f"{SLUG}_lem_domain.npy", f"{SLUG}_lem_start.npy", f"{SLUG}_lem_raw.npy"]
IGNORE_REPORT_KEYS = {"seconds", "producer", "generation", "tag"}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    dir_v41, dir_v43 = sys.argv[1], sys.argv[2]
    d41, d43 = HERE / dir_v41, HERE / dir_v43
    print(f"=== comparing {dir_v41} (v41) vs {dir_v43} (v43) ===")
    all_arrays_equal = True
    for fn in ARRAYS:
        p41, p43 = d41 / fn, d43 / fn
        a41, a43 = np.load(p41), np.load(p43)
        eq = np.array_equal(a41, a43)
        all_arrays_equal &= eq
        print(f"{fn:28s} shape={a41.shape} dtype={a41.dtype} array_equal={eq} "
              f"sha256_v41={sha(p41)[:16]}... sha256_v43={sha(p43)[:16]}... same_hash={sha(p41) == sha(p43)}")
    rep41 = json.loads((d41 / "report.json").read_text(encoding="utf-8"))
    rep43 = json.loads((d43 / "report.json").read_text(encoding="utf-8"))
    print("\n-- gates --")
    g41, g43 = rep41["gates"], rep43["gates"]
    gate_keys = sorted(set(g41) | set(g43))
    gates_equal = True
    for k in gate_keys:
        same = g41.get(k) == g43.get(k)
        gates_equal &= same
        marker = "" if same else "  <<< DIFFERS"
        print(f"  {k:28s} v41={g41.get(k)!s:7s} v43={g43.get(k)!s:7s}{marker}")
    print(f"all_green v41={rep41['all_green']} v43={rep43['all_green']}")
    print("\nlone_summit_violations v41=", rep41.get("lone_summit_violations"), "v43=", rep43.get("lone_summit_violations"))
    print("\n-- full report.json top-level key diff (excluding", IGNORE_REPORT_KEYS, ") --")
    k41, k43 = set(rep41) - IGNORE_REPORT_KEYS, set(rep43) - IGNORE_REPORT_KEYS
    other_diffs = []
    for k in sorted(k41 | k43):
        if k in ("gates", "all_green", "lone_summit_violations", "lone_summit_list"):
            continue
        if rep41.get(k) != rep43.get(k):
            other_diffs.append(k)
    print("non-gate report keys that differ:", other_diffs if other_diffs else "NONE")
    print(f"\n=== SUMMARY: arrays_identical={all_arrays_equal}  gates_identical={gates_equal} "
          f"non_gate_report_identical={not other_diffs} ===")


if __name__ == "__main__":
    main()
