"""Agent M scratch: compare two Stage C field folders (npz sha256, per-array equality and changed-cell map, report json).
usage: python cmp_field.py <slug> <ref dir> <test dir> [--map out.npz] [--islands inventory.json]
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
VOL = {"producer", "generation", "date"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in VOL and k != "inventory" and k != "seconds" and k != "source"}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def jdiff(a, b, p="", out=None, lim=60):
    out = [] if out is None else out
    if len(out) >= lim:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in list(a) + [k for k in b if k not in a]:
            if k not in a or k not in b:
                out.append((p + "/" + str(k), "ADDED" if k not in a else "REMOVED"))
            else:
                jdiff(a[k], b[k], p + "/" + str(k), out, lim)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (u, v) in enumerate(zip(a, b)):
            jdiff(u, v, p + f"[{i}]", out, lim)
    elif a != b:
        out.append((p, json.dumps(a)[:120] + " -> " + json.dumps(b)[:120]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug"); ap.add_argument("ref"); ap.add_argument("test")
    ap.add_argument("--map", default=None)
    ap.add_argument("--part", default=None, help="partition folder name (for the island-body attribution)")
    a = ap.parse_args()
    s = a.slug
    fr, ft = Path(a.ref) / f"{s}_uplift_field.npz", Path(a.test) / f"{s}_uplift_field.npz"
    hr, ht = sha(fr), sha(ft)
    print("npz sha256 ref ", hr); print("npz sha256 test", ht); print("NPZ BYTE-IDENTICAL" if hr == ht else "npz bytes differ")
    R, T = np.load(fr), np.load(ft)
    assert sorted(R.files) == sorted(T.files), (R.files, T.files)
    anyc = None
    per = {}
    for k in R.files:
        x, y = R[k], T[k]
        if x.shape != y.shape or x.dtype != y.dtype:
            print("SHAPE/DTYPE", k, x.shape, y.shape, x.dtype, y.dtype); continue
        c = (x != y) & ~(np.isnan(x) & np.isnan(y)) if x.dtype.kind == "f" else (x != y)
        n = int(c.sum())
        per[k] = n
        if n:
            anyc = c if anyc is None else (anyc | c)
            ys, xs = np.nonzero(c)
            dv = (y[c].astype(np.float64) - x[c].astype(np.float64)) if x.dtype.kind in "fiu" else None
            print(f"  {k}: {n} cells differ; bbox y {ys.min()}..{ys.max()} x {xs.min()}..{xs.max()}" + (f"; delta min/max {dv.min():.4g}/{dv.max():.4g}" if dv is not None and dv.size else ""))
    print("arrays with differences:", {k: v for k, v in per.items() if v})
    if anyc is not None:
        part = a.part
        if part:
            P = np.load(RF / part / f"{s}_partition.npz")
            cls, lake_id = P["cls"], P["lake_id"]
            land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
            lab, n = ndimage.label(land, np.ones((3, 3), bool))
            b = lab[anyc]
            u, cnt = np.unique(b, return_counts=True)
            print("changed cells by inventory body (0 = water/lake/channel):", dict(zip([int(v) for v in u], [int(v) for v in cnt])))
            # changed cells outside the bodies' own cells: distance to the nearest changed body
        lab2, n2 = ndimage.label(anyc, np.ones((3, 3), bool))
        print("changed-cell components:", n2, "total cells", int(anyc.sum()))
        if a.map:
            np.savez_compressed(a.map, changed=anyc)
    jr = json.loads((Path(a.ref) / f"{s}_uplift_table.json").read_text(encoding="utf-8"))
    jt = json.loads((Path(a.test) / f"{s}_uplift_table.json").read_text(encoding="utf-8"))
    d = jdiff(strip(jr), strip(jt))
    print("report diffs (producer/generation/date/inventory/seconds/source ignored):", len(d))
    for x in d[:60]:
        print("  ", x)


if __name__ == "__main__":
    main()
