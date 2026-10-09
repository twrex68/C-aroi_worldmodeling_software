"""S12 in-development edit of l3_glacial_v1 (before any tracked run): trough and cirque distances in the LOCAL cell metric
(the native E-W cell shrinks with latitude: 0.93 km on LP north against the sheet mean 1.84), so troughs are not twice
too wide E-W at high latitude."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
p = S / "l3_glacial_v1.py"
s = p.read_text(encoding="utf-8")
R = [
    ("        dist, (iy, ix) = ndimage.distance_transform_edt(~trunk, sampling=(dy, dx), return_indices=True)\n",
     "        _, (iy, ix) = ndimage.distance_transform_edt(~trunk, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)\n"
     "        Yg, Xg = np.indices((H, W))\n"
     "        dist = np.hypot((Yg - iy) * gyy_l, (Xg - ix) * gxx_l)            # local metric (km)\n"
     "        del Yg, Xg\n"),
    ("    del lat\n    dy, dx = nt.mean_step_km(); step = 0.5 * (dy + dx)\n",
     "    del lat\n    dy, dx = nt.mean_step_km(); step = 0.5 * (dy + dx)\n"
     "    gyy_l = np.hypot(np.asarray(geom['gyy'], np.float64), np.asarray(geom['gxy'], np.float64))   # local N-S cell length (km)\n"
     "    gxx_l = np.hypot(np.asarray(geom['gyx'], np.float64), np.asarray(geom['gxx'], np.float64))   # local E-W cell length (km)\n"),
    ("    rpx = int(np.ceil(R_C / min(dy, dx))) + 1\n",
     "    rpx = int(np.ceil(R_C / float(gxx_l.min()))) + 1\n"),
    ("        d = np.hypot((yy - y) * dy, (xx - x) * dx) / R_C\n",
     "        d = np.hypot((yy - y) * gyy_l[y, x], (xx - x) * gxx_l[y, x]) / R_C\n"),
]
for a, b in R:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b, 1)
p.write_text(s, encoding="utf-8")
print("E local metric edited")
