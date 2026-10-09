"""agent C diagnostic: where the large land-land membership jumps are (regions with jump > 0.2 in verify_bindings_all):
count of land-land pairs with a jump > 0.2, and for the worst 5: position, the two memberships and distances, water
within 2 px, and whether either cell lies in a 1/Q block that holds water (the geodesic's passability unit).
    python diag_jumps.py <slug> <region> [...]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v2 as RR  # noqa: E402

AC = Path(__file__).resolve().parent
slug = sys.argv[1]
PV = RP.recompute(slug)
rb = RR.load_bindings(AC / "rough_region_bindings_all_v1.json", slug)
P = np.load(RP.RF / PV["partition"] / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
water = np.isin(cls, (0, 1, 2, 3)) | lake
Q = PV["Q"]
out = {}
for rid in sys.argv[2:]:
    reg = next(r for r in rb["regions"] if r["id"] == rid)
    R = RR.membership(slug, PV, reg, water, lake, rb["kinds"])
    y0, y1, x0, x1 = R["bbox"]
    m = R["m"].astype(np.float64); d = R["dist_km"].astype(np.float64); wat = water[y0:y1, x0:x1]; lk = lake[y0:y1, x0:x1]
    near_lake = (ndimage.distance_transform_edt(~lk, sampling=(PV["dy"], PV["dx"])) < RR.LAKE_KM) if lk.any() else np.zeros_like(wat)
    ok = ~wat & ~near_lake
    # the 1/Q water-block flag at native resolution
    yy = np.arange(y0, y1) // Q; xx = np.arange(x0, x1) // Q
    wq = np.zeros(((y1 - y0 + Q) // Q + 2, (x1 - x0 + Q) // Q + 2), bool)
    wb_full = np.zeros((water.shape[0] // Q + 1, water.shape[1] // Q + 1), bool)
    H2, W2 = water.shape[0] // Q * Q, water.shape[1] // Q * Q
    wb_full[:H2 // Q, :W2 // Q] = water[:H2, :W2].reshape(H2 // Q, Q, W2 // Q, Q).any(axis=(1, 3))
    inblk = wb_full[yy][:, xx]
    rows = []
    for ax in (0, 1):
        j = np.abs(np.diff(m, axis=ax))
        okp = (ok[:-1] & ok[1:]) if ax == 0 else (ok[:, :-1] & ok[:, 1:])
        jj = np.where(okp, j, 0.0)
        rows.append((ax, jj))
    n_big = int(sum((jj > 0.2).sum() for _, jj in rows))
    cand = []
    for ax, jj in rows:
        idx = np.argsort(jj.ravel())[-5:]
        for i in idx:
            a, b = np.unravel_index(i, jj.shape)
            c2 = (a + 1, b) if ax == 0 else (a, b + 1)
            w2 = wat[max(0, a - 2):a + 3, max(0, b - 2):b + 3].any()
            cand.append(dict(jump=round(float(jj[a, b]), 4), yx=[int(a + y0), int(b + x0)], m=[round(float(m[a, b]), 3), round(float(m[c2]), 3)],
                             dist_km=[round(float(d[a, b]), 1), round(float(d[c2]), 1)], water_within_2px=bool(w2), in_water_block=[bool(inblk[a, b]), bool(inblk[c2])],
                             cls=[int(cls[a + y0, b + x0]), int(cls[c2[0] + y0, c2[1] + x0])]))
    cand.sort(key=lambda r: -r["jump"])
    out[rid] = dict(pairs_jump_gt_0p2=n_big, worst=cand[:5])
    print(rid, out[rid]["pairs_jump_gt_0p2"], json.dumps(cand[:5]))
(AC / f"diag_jumps_{slug}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
