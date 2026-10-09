"""agent_A2 scratch: print the lone rows / gates of Stage D window runs, with the full-sheet lone id of each window lone.
usage: python rows.py <run folder> [<run folder> ...]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
_lab = {}


def sheet_lab(slug, part):
    if slug not in _lab:
        cls = np.load(RF / part / f"{slug}_partition.npz")["cls"]
        _lab[slug] = ndimage.label(cls == 5, np.ones((3, 3), bool))[0]
    return _lab[slug]


KEYS = ("top", "base", "prominence", "p_min", "spike_m", "spike", "crater_m", "moat_m", "prom_ok", "shape_ok", "acted")


def rows(run):
    r = json.loads((Path(run) / "report.json").read_text(encoding="utf-8"))
    lp = r.get("lone_prominence_v19")
    g = r["gates"]
    print(f"== {run}  window {r['window']}  seconds {r['seconds']}")
    print("   gates:", {k: v for k, v in g.items() if not v} or "ALL GREEN", "| summit list:", r["lone_summit_list"])
    if lp is None:
        return r, {}
    lab = sheet_lab(r["slug"], r["partition"])
    out = {}
    for c in lp["all_rows"]:
        sid = int(lab[c["y"], c["x"]])
        c["sheet_id"] = sid
        out[sid] = c
        flag = "ACT" if c["acted"] else "   "
        print(f"   {flag} win#{c['lone']:3d} sheet#{sid:3d} ({c['y']},{c['x']}) px {c['px']:6d} " + " ".join(f"{k}={c[k]}" for k in KEYS))
    for k in ("fit", "second_pass", "single_top_fixes", "speck_shape_findings", "version"):
        if k in lp:
            print(f"   {k}:", json.dumps(lp[k])[:1500])
    return r, out


if __name__ == "__main__":
    for run in sys.argv[1:]:
        rows(run)
