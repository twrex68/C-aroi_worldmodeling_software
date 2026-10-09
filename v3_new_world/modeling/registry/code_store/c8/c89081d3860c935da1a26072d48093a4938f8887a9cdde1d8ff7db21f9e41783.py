"""Agent K: DESIGN CHECK (no project file touched) -- can the existing affine path of cearoi_s12_sheet_geom_v1
(cearoi_native_geom_v1.NativeTransform) serve an island frame (local equirectangular, 1 km/px) through a SYNTHETIC
transform record, with no new arithmetic? Builds the record per proposed frame, then compares NativeTransform.latlon /
step_km / cell_area_km2 with the frame's own definition (lat = lat_n - (y+.5) dlat, lon = lon_w + (x+.5) dlon).
Also the oblique azimuthal-equidistant alternative's scale error over each frame (for the comparison in the dossier)."""
import json
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402

OUT = Path(__file__).resolve().parent
K08 = json.loads((OUT / "k08_layouts.json").read_text(encoding="utf-8"))
WH, WW = 481, 1024
DLW, DOW = 2 * M.WORLD_LAT_MAX / WH, 360.0 / WW
res = {}
for bid, fr in K08["frames"].items():
    H, W = fr["H"], fr["W"]
    rec = dict(source_shape=[H, W], reduced_shape=[H, W], reflect=False, rotation_deg=0.0, crop_yxyx=[0, H, 0, W],
               scaled_shape=[H * fr["dlat_deg"] / DLW, W * fr["dlon_deg"] / DOW],
               offset_yx=[(M.WORLD_LAT_MAX - fr["lat_n"]) / DLW, fr["lon_w"] / DOW],
               world_shape=[WH, WW], nominal_scale=None,
               _note="SYNTHETIC island frame record (Agent K design check): local equirectangular 1 km/px")
    nt = G.NativeTransform(rec)
    ys = np.array([0, H // 2, H - 1, 0, H - 1], float)
    xs = np.array([0, W // 2, W - 1, W - 1, 0], float)
    la, lo = nt.latlon(ys, xs)
    la0 = fr["lat_n"] - (ys + 0.5) * fr["dlat_deg"]
    lo0 = fr["lon_w"] + (xs + 0.5) * fr["dlon_deg"]
    dy, dx = nt.step_km(la0)
    area = nt.cell_area_km2(la0)
    exp_dx = np.cos(np.radians(la0)) / np.cos(np.radians(fr["phi_c"]))
    J = nt.jacobian()
    # oblique azeq alternative: max radial/tangential scale error over the frame (c / sin c - 1 at the farthest corner)
    hd = np.hypot(H / 2, W / 2)
    c = hd / M.RADIUS_KM
    res[bid] = dict(max_abs_lat_err_deg=float(np.max(np.abs(la - la0))),
                    max_abs_lon_err_deg=float(np.max(np.abs(((lo - lo0 + 180) % 360) - 180))),
                    step_ns_km=[round(float(v), 6) for v in np.atleast_1d(dy)],
                    step_ew_km=[round(float(v), 6) for v in np.atleast_1d(dx)],
                    step_ew_expected=[round(float(v), 6) for v in exp_dx],
                    cell_area_km2=[round(float(v), 6) for v in np.atleast_1d(area)],
                    jacobian_offdiag=[float(J[0, 1]), float(J[1, 0])],
                    azeq_alt_max_scale_err_pct=round(100 * (c / np.sin(c) - 1), 3),
                    equirect_max_anisotropy_pct=fr["anisotropy_max_pct"], record=rec)
    print(bid, {k: v for k, v in res[bid].items() if k != "record"})
(OUT / "k12_frame_adapter_check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
