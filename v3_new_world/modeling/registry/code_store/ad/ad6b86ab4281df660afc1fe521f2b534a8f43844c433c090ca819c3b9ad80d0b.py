"""agent_G step 1: the COMPARATOR -- LP's rollout fjord upland interior (and coast) vs the Norway ETOPO interior (and coast),
at the same sampling. LP: mountain_lem_20260927_v2_lp (Stage D), glacial_20260927_v2_lp (Stage E),
drainage_integrity_20260927_v2_lp (final); field uplift_field_20260927_v2_lp (the field the rollout LEM actually used);
fjord regions fjord_regions_20260926_v2_lp. Interior = upl_type 1 & w >= 0.8 & > 30 km from water (fjord, sea, lake) & land.
Coast = upl_type 1 & <= 30 km from water & land. Crops of 512 native cells with a 64-cell margin (values kept on the core)."""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_lib as ML  # noqa: E402

RF = ML.RF
t0 = time.time()
slug = "lp"
MK = np.load(HERE / "lp_masks.npz")
interior, dw, water = MK["interior"], MK["dw"], MK["water"]
F = np.load(RF / "uplift_field_20260927_v2_lp" / "lp_uplift_field.npz")
t1 = (F["upl_type"] == 1)
coast = t1 & ~water & (dw <= 30.0)
del F
nt = ML.nt_of(slug)
H, W = interior.shape
sy_all, sx_all = ML.row_steps(nt, 0, H, W / 2.0)
surfs = {"LP Stage D (lem v2)": RF / "mountain_lem_20260927_v2_lp" / "lp_lem.npy",
         "LP Stage E (glacial v2)": RF / "glacial_20260927_v2_lp" / "lp_glacial.npy",
         "LP final (integrity v2)": RF / "drainage_integrity_20260927_v2_lp" / "lp_elev_integrity.npy"}
Z = {k: np.load(p, mmap_mode="r") for k, p in surfs.items()}
ys, xs = np.nonzero(interior | coast)
Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
C, MG = 512, 64
parts = {k: [] for k in Z}
ncrop = 0
for cy0 in range(Y0, Y1, C):
    for cx0 in range(X0, X1, C):
        cy1, cx1 = min(cy0 + C, Y1), min(cx0 + C, X1)
        core_n = int((interior[cy0:cy1, cx0:cx1] | coast[cy0:cy1, cx0:cx1]).sum())
        if core_n < 500:
            continue
        a0, a1, b0, b1 = max(0, cy0 - MG), min(H, cy1 + MG), max(0, cx0 - MG), min(W, cx1 + MG)
        core = np.zeros((a1 - a0, b1 - b0), bool); core[cy0 - a0:cy1 - a0, cx0 - b0:cx1 - b0] = True
        masks = dict(interior=interior[a0:a1, b0:b1], coast=coast[a0:a1, b0:b1])
        sy = float(np.median(sy_all[a0:a1])); sx = sx_all[a0:a1]
        for k, z in Z.items():
            parts[k].append(ML.surface_values(np.asarray(z[a0:a1, b0:b1], np.float64), sy, sx, masks, core=core))
        ncrop += 1
        print(f"crop {ncrop} y{cy0} x{cx0} core {core_n} ({time.time() - t0:.0f} s)", flush=True)
rows = {}
for k in Z:
    P = ML.pool(parts[k])
    for mk in ("interior", "coast"):
        rows[f"{k} | {mk}"] = ML.summarize(P[mk])
# the E-W step at the interior cells (for the Norway sampling)
iy, ix = np.nonzero(interior)
sxi = float(np.median(sx_all[iy])); syi = float(np.median(sy_all[iy]))
for tag, (sy_, sx_) in (("Norway ETOPO @ LP interior sampling", (syi, sxi)), ("Norway ETOPO @ 30s (information)", (ML.ETOPO_DY, ML.ETOPO_DY * np.cos(np.radians(61.75))))):
    zn, land = ML.norway_native(sy_, sx_)
    nm = ML.norway_masks(zn, land, sy_, sx_)
    P = ML.surface_values(zn, sy_, np.full(zn.shape[0], sx_), nm)
    for mk in ("interior", "coast"):
        rows[f"{tag} [{sy_:.2f} x {sx_:.2f} km] | {mk}"] = ML.summarize(P[mk])
res = dict(note=__doc__, crops=ncrop, lp_interior_px=int(interior.sum()), lp_coast_px=int(coast.sum()), lp_interior_steps_km=[round(syi, 3), round(sxi, 3)],
           seconds=round(time.time() - t0, 1), rows=rows)
(HERE / "comparator_lp_norway.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
for k, r in rows.items():
    print(k, json.dumps(r))
