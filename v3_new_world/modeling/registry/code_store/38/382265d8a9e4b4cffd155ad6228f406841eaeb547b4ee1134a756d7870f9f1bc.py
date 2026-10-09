"""Fixtures for cearoi_native_geom_v1 (S7-03). Run: python test_cearoi_native_geom_v1.py

t01 reproduces the audit's Kal Torith continuous-transform samples EXACTLY (the S7-03
evidence, `native_transform.json`); t02 affine-latitude exactness; t03 consistency with
the discrete registration `Transform.apply` on a synthetic rotated+reflected case;
t04 the audit's EDT decimation counterexample (target must survive, error bounded);
t05 Polnaria azeq metric vs independent great-circle distances; t06 native step lengths
vs great-circle distances between adjacent-pixel lat/lons on the real KT transform.
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PROJECT = HERE.parents[2]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))

import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G

FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


REFIT = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
AUDIT = (PROJECT / "ChatGPT/physical_model/outputs/s7_readiness_audit_20260920_01/"
         "native_transform.json")

# t01 — reproduce the audit's KT samples exactly
kt = G.NativeTransform.from_json(REFIT / "kal_torith/candidate_transform.json")
aud = json.loads(AUDIT.read_text(encoding="utf-8"))
errs = []
for s in aud["samples"]:
    la, lo = kt.latlon(*s["native_yx"])
    errs += [abs(float(la) - s["derived_lat_lon"][0]),
             abs(float(lo) - s["derived_lat_lon"][1])]
d = abs(kt.latlon(*aud["samples"][0]["native_yx"])[0]
        - kt.latlon(*aud["samples"][1]["native_yx"])[0])
errs.append(abs(float(d) - aud["true_latitude_difference_same_row"]))
check("t01_audit_reproduction", max(errs) < 1e-9, f"max_err={max(errs):.2e}")

# t02 — affine latitude is exact
rng = np.random.default_rng(7)
ys = rng.uniform(0, kt.source[0] - 1, 50)
xs = rng.uniform(0, kt.source[1] - 1, 50)
c0, cy, cx = kt.lat_affine()
aff = c0 + cy * ys + cx * xs
direct = kt.latlon(ys, xs)[0]
check("t02_affine_exact", float(np.abs(aff - direct).max()) < 1e-9,
      f"max_err={np.abs(aff - direct).max():.2e}")
lf = kt.lat_field((8, 16))
check("t02_lat_field", abs(float(lf[3, 9]) - (c0 + cy * 3 + cx * 9)) < 1e-4)

# t03 — consistency with the discrete Transform.apply (synthetic rotated+reflected)
import c1_registration_review_v1 as geom
t = {"source_shape": [400, 600], "reduced_shape": [100, 150], "reflect": True,
     "rotation_deg": 27.0, "crop_yxyx": [10, 160, 12, 170],
     "scaled_shape": [120, 126], "offset_yx": [40, 300], "world_shape": [481, 1024],
     "nominal_scale": 0.8}
nt = G.NativeTransform(t)
tr = geom.Transform(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in t.items()})
def placed_centroid(by, bx):
    field = np.zeros((400, 600), np.uint8)
    field[by - 20:by + 20, bx - 20:bx + 20] = 1
    wy, wx = np.nonzero(tr.apply(field))
    return np.array([wy.mean(), wx.mean()])


# absolute: loose (the legacy nearest_resize floor-indexes, ~half-px bias per stage);
# differential: tight (the bias is systematic and cancels; tests the linear part)
b1, b2 = (210, 380), (120, 180)
c1 = placed_centroid(*b1); c2 = placed_centroid(*b2)
p1 = np.array(nt.world_yx(b1[0] - 0.5, b1[1] - 0.5))
p2 = np.array(nt.world_yx(b2[0] - 0.5, b2[1] - 0.5))
abs_err = max(float(np.abs(c1 - p1).max()), float(np.abs(c2 - p2).max()))
dif_err = float(np.abs((c1 - c2) - (p1 - p2)).max())
# tolerances: the block spans ~8 world px, its mask edges quantize independently at
# each position (~1 px centroid noise); a wrong rotation sign/reflect axis would show
# tens of px here. Exact-convention proof is t01 (audit reproduction, 0 error).
check("t03_discrete_consistency", abs_err < 3.0 and dif_err < 1.5,
      f"abs_err_px={abs_err:.3f} (nearest-bias tolerance) diff_err_px={dif_err:.3f}")

# t04 — the audit's EDT decimation counterexample
mask = np.ones((21, 21), bool)
mask[11, 11] = False                      # 1-px target at an odd (unsampled) location
exact = ndimage.distance_transform_edt(mask, sampling=(1.0, 1.0))
old = np.kron(ndimage.distance_transform_edt(mask[::2, ::2], sampling=(2.0, 2.0)),
              np.ones((2, 2)))[:21, :21]
safe = G.edt_km_coarse_safe(mask, 1.0, 1.0, q=2)
old_at_target = float(old[11, 11])
safe_at_target = float(safe[11, 11])
bound = 2 * np.hypot(1.0, 1.0) + 2 * 1.0   # documented conservative bound, q=2
max_err = float(np.abs(safe - exact).max())
check("t04_target_survives", safe_at_target <= bound
      and max_err <= bound and old_at_target > 10,
      f"old@target={old_at_target:.2f} safe@target={safe_at_target:.2f} "
      f"max_err={max_err:.2f} bound={bound:.2f}")

# t05 — Polnaria azeq metric vs independent great-circle distances
pol = G.PolnariaAzeq({"center_xy": [500.0, 500.0], "px_per_deg_colat": 20.0})
c_deg = 20.0
r_px = c_deg * 20.0
# radial: two points on the same azimuth, 1 px apart -> R * dc (KM_PER_DEG / ppd)
gc_rad = M.gc_km(-(90 - c_deg), 0.0, -(90 - (c_deg + 1 / 20.0)), 0.0)
sy, sx = pol.step_km(500.0, 500.0 + r_px)        # due +x from center: +x is radial
check("t05_radial", abs(sx - gc_rad) / gc_rad < 1e-6
      and abs(sx - pol.radial_km) / pol.radial_km < 1e-9,
      f"step={sx:.6f} gc={float(gc_rad):.6f}")
# tangential: same colat, azimuth 1 px apart -> R sin(c) dtheta; +y step at that point
dtheta_deg = np.degrees(1.0 / r_px)
gc_tan = M.gc_km(-(90 - c_deg), 0.0, -(90 - c_deg), dtheta_deg)
check("t05_tangential", abs(sy - gc_tan) / gc_tan < 1e-4,
      f"step={sy:.6f} gc={float(gc_tan):.6f} "
      f"sinc_ratio={sy / sx:.6f} vs {np.sin(np.radians(c_deg)) / np.radians(c_deg):.6f}")
# area agrees with the S7-07 handoff Jacobian
import c1_polnaria_to_world_v3 as P3
aw = P3.area_weight(c_deg)
check("t05_area_consistent",
      abs(pol.cell_area_km2(500.0, 500.0 + r_px) - aw * pol.radial_km ** 2) < 1e-9)

# t06 — KT native step lengths vs great-circle between adjacent pixels (end-to-end)
pts = [(1000.0, 2000.0), (3395.0, 4000.0), (5500.0, 7000.0)]
worst = 0.0
for (y, x) in pts:
    la0, lo0 = kt.latlon(y, x)
    laY, loY = kt.latlon(y + 1, x)
    laX, loX = kt.latlon(y, x + 1)
    gcy = float(M.gc_km(la0, lo0, laY, loY))
    gcx = float(M.gc_km(la0, lo0, laX, loX))
    sy_km, sx_km = kt.step_km(float(la0))
    worst = max(worst, abs(sy_km - gcy) / gcy, abs(sx_km - gcx) / gcx)
check("t06_steps_vs_greatcircle", worst < 1e-4, f"worst_rel={worst:.2e}")

print(("ALL GREEN" if not FAIL else "FAILURES: " + ", ".join(FAIL)))
sys.exit(1 if FAIL else 0)
