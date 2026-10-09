"""S13 W2 -- independent verification (not just by-construction trust) that every trunk/tributary centreline in
every layout's FULL design stays inside district land and never crosses a drawn range/lone stamp (cls 4/5) or a
protected cell, as the brief's Step 2 asks ('verify and report'). Densifies each feature's centreline fresh (same
method as the builder, but as a separate pass over the FINAL saved JSON, not reusing any in-memory state from
layouts.py's own construction) and checks every dense point.
"""
import json

import numpy as np

import ws_common as C


def verify_design(design, ctx):
    land_district = ctx["land_district"]; cls = ctx["cls"]; protect = ctx["protect"]
    geom = ctx["geom"]
    H, W = cls.shape
    bad = []
    n_checked = 0
    for feat in design["features"]:
        if feat["kind"] not in ("trunk_valley", "tributary_valley"):
            continue
        pts = [(p["y"], p["x"]) for p in feat["centreline_local"]]
        ys, xs, frac, total = C.densify_polyline(pts, geom, step_km=0.2)
        n_checked += len(ys)
        iy = np.clip(np.round(ys).astype(int), 0, H - 1)
        ix = np.clip(np.round(xs).astype(int), 0, W - 1)
        off_land = ~land_district[iy, ix]
        on_stamp = np.isin(cls[iy, ix], (4, 5))
        on_protect = protect[iy, ix]
        violation = off_land | on_stamp | on_protect
        if violation.any():
            bad.append(dict(feature=feat["id"], n_violations=int(violation.sum()), n_dense=len(ys),
                             off_land=int(off_land.sum()), on_stamp=int(on_stamp.sum()), on_protect=int(on_protect.sum())))
    return dict(n_features_checked=sum(1 for f in design["features"] if f["kind"] in ("trunk_valley", "tributary_valley")),
                n_dense_points_checked=n_checked, n_features_with_violations=len(bad), violations=bad)


def main():
    ctx = C.load_context()
    out = {}
    for lid in ("L1", "L2", "L3"):
        design = json.loads((C.WS / f"control_{lid}_full.json").read_text(encoding="utf-8"))
        r = verify_design(design, ctx)
        out[lid] = r
        print(lid, "checked", r["n_features_checked"], "features /", r["n_dense_points_checked"], "dense points;",
              "violations in", r["n_features_with_violations"], "features")
    (C.WS / "containment_verification.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
