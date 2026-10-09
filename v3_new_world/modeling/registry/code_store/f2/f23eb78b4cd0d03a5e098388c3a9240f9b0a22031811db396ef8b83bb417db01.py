"""Agent M scratch: compare a Stage D output folder with the candidate's: every .npy / .npz array, the changed cells by
inventory body (and their distance to the nearest changed island), the report (volatile keys ignored).
usage: python cmp_lem.py <slug> <ref dir> <test dir> <partition folder> [--bodies 68,...]
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
VOL = {"producer", "generation", "date", "seconds", "tag", "pid", "warm_step", "parallel_v11"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in VOL}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def jdiff(a, b, p="", out=None, lim=80):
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
        out.append((p, json.dumps(a)[:140] + " -> " + json.dumps(b)[:140]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug"); ap.add_argument("ref"); ap.add_argument("test"); ap.add_argument("part")
    ap.add_argument("--bodies", default="", help="the rebuilt islands' inventory body ids, comma-separated")
    ap.add_argument("--map", default=None)
    a = ap.parse_args()
    s = a.slug; R = Path(a.ref); T = Path(a.test)
    P = np.load(RF / a.part / f"{s}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lab, n = ndimage.label(land, np.ones((3, 3), bool))
    bodies = [int(v) for v in a.bodies.split(",") if v.strip()]
    isl = np.isin(lab, bodies) if bodies else np.zeros_like(land)
    d_isl = ndimage.distance_transform_edt(~isl) if bodies else None
    anyc = None
    names = sorted({p.name for p in R.iterdir() if p.suffix in (".npy", ".npz")} | {p.name for p in T.iterdir() if p.suffix in (".npy", ".npz")})
    for nm in names:
        fr, ft = R / nm, T / nm
        if not fr.exists() or not ft.exists():
            print(f"{nm}: only in {'test' if ft.exists() else 'ref'}"); continue
        same_b = sha(fr) == sha(ft)
        if nm.endswith(".npy"):
            arrs = {"": (np.load(fr), np.load(ft))}
        else:
            zr, zt = np.load(fr, allow_pickle=True), np.load(ft, allow_pickle=True)
            arrs = {k: (zr[k], zt[k]) for k in sorted(set(zr.files) | set(zt.files)) if k in zr.files and k in zt.files}
        msg = []
        for k, (x, y) in arrs.items():
            if x.shape != y.shape:
                msg.append(f"{k} shape {x.shape} vs {y.shape}"); continue
            if x.dtype.kind == "f":
                c = (x != y) & ~(np.isnan(x) & np.isnan(y))
            elif x.dtype.kind == "O":
                c = np.array(x.tolist() != y.tolist())
            else:
                c = x != y
            nc = int(np.count_nonzero(c))
            if nc:
                info = f"{k or 'array'}: {nc} differ"
                if c.shape == land.shape:
                    anyc = c if anyc is None else (anyc | c)
                    b = lab[c]; u_, cnt = np.unique(b, return_counts=True)
                    info += f"; by body {dict(zip([int(v) for v in u_], [int(v) for v in cnt]))}"
                    if d_isl is not None:
                        out_ = c & ~isl
                        info += f"; outside the islands {int(out_.sum())} (max distance {float(d_isl[out_].max()) if out_.any() else 0:.1f} px)"
                    dv = (y[c].astype(np.float64) - x[c].astype(np.float64)) if x.dtype.kind in "fiu" else None
                    if dv is not None:
                        info += f"; delta min/p50/max {dv.min():.3g}/{np.median(dv):.3g}/{dv.max():.3g}"
                msg.append(info)
        print(f"{nm}: {'BYTE-IDENTICAL' if same_b else 'bytes differ'}" + ("" if not msg else " | " + " | ".join(msg)))
    if anyc is not None and a.map:
        np.savez_compressed(a.map, changed=anyc)
    jr = json.loads((R / "report.json").read_text(encoding="utf-8"))
    jt = json.loads((T / "report.json").read_text(encoding="utf-8"))
    d = jdiff(strip(jr), strip(jt))
    print("report diffs (volatile keys ignored):", len(d))
    for x in d[:80]:
        print("  ", x)


if __name__ == "__main__":
    main()
