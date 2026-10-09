"""Scratch (agent_I): the seam statistic of l3_seam_grade_v1 on any surface of a sheet (e.g. the Stage F output), with
the same units, seams, normals, water-facing test and thresholds as the producer's run on the Stage D input."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
import l3_seam_grade_v1 as SG
import cearoi_native_geom_v1 as G9
RF = PROJ / "intermediates/rf1"
slug, lem, fld, part, grade_dir = sys.argv[1:6]
surfaces = sys.argv[6:]          # name=path.npy ...
F = np.load(RF / fld / f"{slug}_uplift_field.npz")
P = np.load(RF / part / f"{slug}_partition.npz")
cls, lake = P["cls"], P["lake_id"]
H, W = cls.shape
sw = (slice(0, H), slice(0, W))
z_rec = np.asarray(np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r"), np.float32)
t = json.loads((RF / fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
kinds = {int(r["index"]): r["kind"] for r in ((t["uplands_v9"].get("regions_v16") or {}).get("regions") or [])}
cc, U, ucls, usub, land, water = SG.build_units(cls, lake, F, sw, z_rec, kinds, lambda s: None)
del z_rec
nt = G9.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
dy, dx = nt.mean_step_km()
cal = json.loads((Path(grade_dir) / "seam_grade_report.json").read_text(encoding="utf-8"))["calibration"]
z0 = np.load(RF / lem / f"{slug}_lem.npy")
ys, xs = np.nonzero(SG.boundary_cells(U, land))
ny, nx = SG.seam_normals(U, land, ys, xs, dy, dx)
dr, e = SG.steps_multi(z0, U, land, ys, xs, ny, nx, dy, dx)
own = np.isfinite(dr[:, 0]) & (dr[:, 0] >= 0)
trunk = F["canyon_trunk"] if "canyon_trunk" in F.files else np.zeros((H, W), bool)
dw = ndimage.distance_transform_edt(~water, sampling=(dy, dx)).astype(np.float32)
wet = ndimage.map_coordinates(dw, [ys + (e + 1.0) * ny / dy, xs + (e + 1.0) * nx / dx], order=1, mode="nearest") < 3.0
for s_ in SG.WATER_REACH_PROBES_KM:
    py = np.clip(np.rint(ys + (e + s_) * ny / dy), 0, H - 1).astype(np.int64); px = np.clip(np.rint(xs + (e + s_) * nx / dx), 0, W - 1).astype(np.int64)
    wet |= water[py, px] | ((trunk[py, px]) if s_ <= SG.TRUNK_REACH_KM else False)
interior = own & ~wet
cl_ = ucls[U[ys, xs]]
front = np.isin(cl_, SG.FRONT_CLASSES)
Tm = np.where(front[:, None], np.array([cal["T_m"]["mountain_front"][f"{R:g}"] for R in SG.RADII_KM])[None],
              np.array([cal["T_m"]["plateau_edge"][f"{R:g}"] for R in SG.RADII_KM])[None])
ln = SG.seam_length(ny, nx, dy, dx)
fm = np.isin(cc, SG.FRONT_CLASSES)
ii = np.nonzero(interior)[0]
out = {}
for spec in ["stageD_input=" + str(RF / lem / f"{slug}_lem.npy")] + surfaces:
    nm, pth = spec.split("=", 1)
    z = np.load(pth, mmap_mode="r")
    z = np.asarray(z[:H, :W], np.float32)
    ds = SG.steps_scan(z, U, land, fm, ys[ii], xs[ii], ny[ii], nx[ii], dy, dx, front_seam=front[ii])
    ext = np.where(np.isfinite(ds), ds / Tm[ii], 0.0).max(1) > 1.0
    row = {"sheet": round(float(ln[ii][ext].sum() / ln[ii].sum()), 4)}
    for c, cn in SG.CLASS_NAME.items():
        m = cl_[ii] == c
        if m.any():
            row[cn] = round(float(ln[ii][m & ext].sum() / ln[ii][m].sum()), 4)
    out[nm] = row
    print(nm, json.dumps(row), flush=True)
