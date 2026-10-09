#!/usr/bin/env python3
"""
c1_lem_sweep_windows_v2.py -- v1 counting range + lone pixels (LP's fjord family is lone stamps), with the
LP himalayan window restricted to district instance 8 (LP-E008, the one-sided range of R87-3).

c1_lem_sweep_windows_v1.py -- pick the Stage D sweep windows (R87-2): for each (sheet, family) the 1024 x 1024
window holding the most unprotected RANGE pixels of that family (stride 64, >= 64 px from the sheet edge).

    python c1_lem_sweep_windows_v1.py --out <json>   (reads rf1/uplift_field_20260924_v1_<slug>)
Families (district codes): LP himalayan 10, LP alpine 1, LP fjord 8, Ela Tarem alpine 1.
"""
import argparse
import json
from pathlib import Path

import numpy as np

RF = Path(__file__).resolve().parents[3] / "v3_new_world/modeling/intermediates/rf1"
N, STRIDE, EDGE = 1024, 64, 64
WANT = [("lp", 10, "lp_himalayan"), ("lp", 1, "lp_alpine"), ("lp", 8, "lp_fjord"), ("ela_tarem", 1, "et_alpine")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {}
    cache = {}
    for slug, code, name in WANT:
        if slug not in cache:
            F = np.load(RF / f"uplift_field_20260924_v1_{slug}" / f"{slug}_uplift_field.npz")
            part = json.loads((RF / f"uplift_field_20260924_v1_{slug}" / f"{slug}_uplift_table.json").read_text(
                encoding="utf-8"))["inputs"]["partition"]
            P = np.load(RF / part / f"{slug}_partition.npz")
            cache[slug] = (F["family"], F["protect"], P["cls"])
        fam, prot, cls = cache[slug]
        m = np.isin(cls, (4, 5)) & ~prot & (fam == code)
        if name == "lp_himalayan":
            import cearoi_districts_loader_v1 as DL
            ins = np.kron(DL.load_districts(slug, purpose="terrain")["instance"], np.ones((96, 96), np.int32))
            ins = np.pad(ins, ((0, max(0, m.shape[0] - ins.shape[0])), (0, max(0, m.shape[1] - ins.shape[1]))), mode="edge")[:m.shape[0], :m.shape[1]]
            m &= ins == 8
        H, W = m.shape
        S = np.pad(m.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        ys = np.arange(EDGE, H - N - EDGE + 1, STRIDE); xs = np.arange(EDGE, W - N - EDGE + 1, STRIDE)
        Y, X = np.meshgrid(ys, xs, indexing="ij")
        s = S[Y + N, X + N] - S[Y, X + N] - S[Y + N, X] + S[Y, X]
        i = np.unravel_index(s.argmax(), s.shape)
        res[name] = dict(slug=slug, family_code=code, window=[int(Y[i]), int(X[i]), N, N], family_range_px=int(s[i]),
                         family_range_px_total=int(m.sum()))
        print(name, res[name])
    Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
