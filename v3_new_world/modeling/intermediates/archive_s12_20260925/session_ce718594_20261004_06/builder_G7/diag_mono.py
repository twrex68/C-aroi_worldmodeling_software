import json
import numpy as np
from scipy import ndimage
import sys

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v1 as SGEO

P1 = r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_P1"
design = json.load(open(P1 + r"\control_design.json", encoding="utf-8"))
cd = np.load(P1 + r"\control_design.npz")
CTX = design["window"]["context"]
y0w, x0w = CTX["y0"], CTX["x0"]

zD = np.load(P1 + r"\outD_b\ela_tarem_lem.npy").astype(np.float64)
H, W = zD.shape
nt = SGEO.sheet_geom("ela_tarem", H, W)
dy, dx = nt.mean_step_km(); step = 0.5 * (dy + dx)
n10 = max(3, int(round(10.0 / step)) | 1)
relief10 = ndimage.maximum_filter(zD, size=n10) - zD
sigma_px = 30.0 / step
local_upland_D = ndimage.gaussian_filter(zD, sigma=sigma_px, mode="nearest")
control_rcap = 0.7
cap_field = control_rcap * relief10

cy = np.asarray(cd["trunk_centre_y"], np.float64) - y0w
cx = np.asarray(cd["trunk_centre_x"], np.float64) - x0w
cf = np.asarray(cd["trunk_centre_frac"], np.float64)
feat = [f for f in design["features"] if f["id"] == "trunk_valley_1"][0]
fdepth = feat["floor_depth_m_below_local_upland"]
iy_ = np.clip(np.round(cy).astype(np.int64), 0, H - 1)
ix_ = np.clip(np.round(cx).astype(np.int64), 0, W - 1)
upl_here = local_upland_D[iy_, ix_]
zD_here = zD[iy_, ix_]
ftarget_raw = upl_here - fdepth
deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)
cap_here = cap_field[iy_, ix_]
deep_capped = np.minimum(deep_raw, cap_here)
floor_capped = zD_here - deep_capped

n = len(cf)
ds_order = np.arange(n - 1, -1, -1)
floor_mono = floor_capped.copy()
run_min = np.inf
for k in ds_order:
    if floor_capped[k] < run_min:
        run_min = floor_capped[k]
    floor_mono[k] = run_min
extra = floor_capped - floor_mono
deep_mono = zD_here - floor_mono
mono_max_extra_m = 50.0
cap_allow = cap_here + mono_max_extra_m
deep_final = np.minimum(deep_mono, cap_allow)
floor_final = zD_here - deep_final

seq = floor_final[ds_order]
step_diff = np.diff(seq)
k_max = int(np.argmax(step_diff))
print("n=", n)
print("max step_diff", step_diff[k_max], "at ds_order position", k_max)
i1, i2 = ds_order[k_max], ds_order[k_max + 1]
for i in (i1, i2):
    print("idx", i, "cf", cf[i], "y", cy[i] + y0w, "x", cx[i] + x0w, "zD_here", zD_here[i], "upl", upl_here[i],
          "cap_here", cap_here[i], "deep_raw", deep_raw[i], "deep_capped", deep_capped[i], "floor_capped", floor_capped[i],
          "floor_mono", floor_mono[i], "deep_mono", deep_mono[i], "deep_final", deep_final[i], "floor_final", floor_final[i])
print()
print("trace around that area (ds_order positions k_max-5..k_max+5):")
for p in range(max(0, k_max - 5), min(len(ds_order), k_max + 6)):
    i = ds_order[p]
    print(" pos", p, "idx", i, "cf", round(cf[i], 4), "zD", round(zD_here[i], 1), "cap", round(cap_here[i], 1),
          "floor_capped", round(floor_capped[i], 1), "floor_mono", round(floor_mono[i], 1), "floor_final", round(floor_final[i], 1))
print()
print("overall stats: floor_capped min/max", floor_capped.min(), floor_capped.max())
print("cap_here min/max", cap_here.min(), cap_here.max())
print("zD_here min/max", zD_here.min(), zD_here.max())
rel_path = np.array([relief10[iy_[i], ix_[i]] for i in range(n)])
print("relief10 along path min/max", rel_path.min(), rel_path.max())
print("deep_raw min/max", deep_raw.min(), deep_raw.max())
print("cap_bound share", float((deep_raw > cap_here + 1e-6).sum()) / n)
print("step size km approx", feat["length_km_measured"] / n)
