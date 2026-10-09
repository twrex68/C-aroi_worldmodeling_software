"""agent_A (2026-09-26): the null test -- two driver outputs bit-for-bit on the four arrays (lem, domain, start, raw),
plus the report's gates and the tile signatures of the ledger.

    python null_check.py <slug> <ref dir> <test dir> [<out.json>]
"""
import json
import sys
from pathlib import Path

import numpy as np


def main():
    slug, ra, rb = sys.argv[1:4]
    ra, rb = Path(ra), Path(rb)
    res = dict(ref=str(ra), test=str(rb))
    for nm in ("", "_domain", "_start", "_raw"):
        a = np.load(ra / f"{slug}_lem{nm}.npy"); b = np.load(rb / f"{slug}_lem{nm}.npy")
        eq = bool(np.array_equal(a, b))
        res["lem" + nm] = dict(bit_exact=eq, shape=list(a.shape), dtype=str(a.dtype),
                               max_abs_diff=0.0 if eq else float(np.abs(a.astype(np.float64) - b.astype(np.float64)).max()))
    A = json.loads((ra / "report.json").read_text(encoding="utf-8")); B = json.loads((rb / "report.json").read_text(encoding="utf-8"))
    res["gates_equal"] = A["gates"] == B["gates"]
    res["tile_sigs_equal"] = [t["sig"] for t in A["tile_ledger"]] == [t["sig"] for t in B["tile_ledger"]]
    res["tiles_rerun_in_test"] = "see the test run's log ('tiles to run')"
    res["all_bit_exact"] = all(res["lem" + nm]["bit_exact"] for nm in ("", "_domain", "_start", "_raw"))
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 4:
        Path(sys.argv[4]).write_text(json.dumps(res, indent=1), encoding="utf-8")


main()
