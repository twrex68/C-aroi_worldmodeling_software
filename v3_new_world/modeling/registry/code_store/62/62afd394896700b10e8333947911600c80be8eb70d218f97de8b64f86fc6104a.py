"""agent_A2 scratch: (ii) the null check -- v20 vs v20c, both with the P4 flags minus --lone-prominence: every saved array
bit-exact and the report identical apart from the run's own fields; (iii') v20 vs v20c with --lone-prominence: the cells
that differ, and whether any of them lies in the footprint of a lone v20 did not act on.
usage: python null_check.py <window folder> ..."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SKIP = {"producer", "generation", "tag", "seconds", "tile_ledger"}


def strip(o, path=""):
    if isinstance(o, dict):
        return {k: strip(v, path + "/" + k) for k, v in o.items() if k not in SKIP}
    if isinstance(o, list):
        return [strip(v, path) for v in o]
    return o


def diff_keys(a, b, path=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(path + "/" + k + " (only in one)")
            else:
                out += diff_keys(a[k], b[k], path + "/" + k)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff_keys(x, y, f"{path}[{i}]")
    elif a != b:
        out.append(path)
    return out


def arrays(run, slug):
    return {n: np.load(Path(run) / f"{slug}_{n}.npy") for n in ("lem", "lem_raw", "lem_start", "lem_domain")}


def main(win):
    win = Path(win)
    slug = "ela_tarem"
    A, B = arrays(win / "v20_off", slug), arrays(win / "v20c_off", slug)
    ok = all(np.array_equal(A[k], B[k]) for k in A)
    ra = strip(json.loads((win / "v20_off/report.json").read_text(encoding="utf-8")))
    rb = strip(json.loads((win / "v20c_off/report.json").read_text(encoding="utf-8")))
    dk = diff_keys(ra, rb)
    print(f"== {win.name} NULL (flag off): arrays bit-exact {ok} " + ", ".join(f"{k}:{np.array_equal(A[k], B[k])}" for k in A)
          + f"; report differences (run fields aside): {dk if dk else 'none'}")
    # with the flag on: where do v20 and v20c differ?
    L, C = arrays(win / "v20_lp", slug), arrays(win / "v20c_lp", slug)
    print(f"   flag on: raw bit-exact {np.array_equal(L['lem_raw'], C['lem_raw'])}, start {np.array_equal(L['lem_start'], C['lem_start'])}, domain {np.array_equal(L['lem_domain'], C['lem_domain'])}")
    r = json.loads((win / "v20_lp/report.json").read_text(encoding="utf-8"))
    y0, x0, h, w = r["window"]
    cls = np.load(RF / r["partition"] / f"{slug}_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
    lab = ndimage.label(cls == 5, np.ones((3, 3), bool))[0]
    acted = {c["lone"] for c in r["lone_prominence_v19"]["acted"]}
    d = L["lem"] != C["lem"]
    dz = C["lem"].astype(np.float64) - L["lem"]
    print(f"   flag on: {int(d.sum())} cells differ (v20c - v20: min {dz[d].min() if d.any() else 0:.1f}, max {dz[d].max() if d.any() else 0:.1f} m)")
    for i in range(1, lab.max() + 1):
        m = lab == i
        n = int((d & m).sum())
        tag = "acted by v20" if i in acted else "NOT acted by v20"
        if n or i in acted:
            print(f"   lone win#{i} ({tag}): {n} of {int(m.sum())} footprint cells differ")
    un = np.isin(lab, [i for i in range(1, lab.max() + 1) if i not in acted])
    print(f"   footprint cells of lones v20 did not act on that differ: {int((d & un).sum())}")


if __name__ == "__main__":
    for w_ in sys.argv[1:]:
        main(w_)
