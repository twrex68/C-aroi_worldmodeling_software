"""agent_E scratch: KE-2 on the full Kethara baseline -- the LOCAL fit (64-cell blocks, ~110 km) of v29 (the baseline final) and
of v30 'symmetric' emulated with the full group's constants (lambda 1.073, s 0.222; the knee at v21's cap), and the 5-cell
relief p50 of the group; which blocks miss the target mean by > 10%."""
import json
import numpy as np
from scipy import ndimage
RF = r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1"
L = RF + "/mountain_lem_20260927_v1_kethara"
F = np.load(RF + "/uplift_field_20260927_v1_kethara/kethara_uplift_field.npz")
dom = np.load(L + "/kethara_lem_domain.npy")
m = dom & (F["upl_type"] == 2) & (F["upl_group"] == 40001)
ys, xs = np.nonzero(m)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
s = (slice(y0, y1), slice(x0, x1)); mm = m[s]
raw = np.load(L + "/kethara_lem_raw.npy", mmap_mode="r")[s].astype(np.float64); fin = np.load(L + "/kethara_lem.npy", mmap_mode="r")[s].astype(np.float64)
zs = F["z_start"][s].astype(np.float64); tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64)
zr = np.load(RF + "/partition_20260924_v17d_kethara/kethara_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
rise = np.maximum(tm - zs, 0.0)
lam = (tm[mm].mean() - raw[mm].mean()) / rise[mm].mean()
zl = raw + lam * rise
mg = np.maximum(tp - tm, 1e-3); ab = mm & (zl > tm)
e = float(np.percentile(((zl - tm) / mg)[ab], 99)); sc = min(1.0, 1.0 / e)
cap = tm + 1.4 * (tp - tm)
k0 = zs + 0.8 * (cap - zs); span = np.maximum(cap - k0, 1e-3)
v = tm + sc * (zl - tm)
z30 = np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)
z30 = np.where(mm, z30, fin)
B = 64
def blocks(z):
    out = []
    for by in range(0, mm.shape[0], B):
        for bx in range(0, mm.shape[1], B):
            b = mm[by:by + B, bx:bx + B]
            if b.sum() < 0.5 * B * B:
                continue
            t_ = tm[by:by + B, bx:bx + B][b].mean()
            out.append((z[by:by + B, bx:bx + B][b].mean() - t_) / t_)
    return np.array(out)
def r5(z):
    return ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
res = dict(lam=round(lam, 4), s=round(sc, 4))
for nm, z in (("record", zr), ("model_raw", raw), ("v29_baseline", fin), ("v30_symmetric", z30)):
    b = blocks(z)
    res[nm] = dict(blocks=int(b.size), block_err_p10_p50_p90=[round(float(np.percentile(b, q)), 3) for q in (10, 50, 90)],
                   blocks_abs_gt_10pct=round(float((np.abs(b) > 0.10).mean()), 3), relief5_p50=round(float(np.median(r5(z)[mm])), 1),
                   within5_field_peak=round(float((z[mm] >= tp[mm] - 5.0).mean()), 4))
print(json.dumps(res, indent=1))
