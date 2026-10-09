"""agent_E scratch: an OPTION beyond v30 (not implemented): the fallback on the model's LOCAL relief only -- d = z_l - tm, its
masked 20-km mean removed (the regional erosion deficit follows the target), the rest scaled to the margin; KE-2 full group."""
import json
import numpy as np
from scipy import ndimage
import cearoi_native_geom_v1 as G
RF = r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1"
L = RF + "/mountain_lem_20260927_v1_kethara"
F = np.load(RF + "/uplift_field_20260927_v1_kethara/kethara_uplift_field.npz")
dom = np.load(L + "/kethara_lem_domain.npy")
m = dom & (F["upl_type"] == 2) & (F["upl_group"] == 40001)
ys, xs = np.nonzero(m); s = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); mm = m[s]
raw = np.load(L + "/kethara_lem_raw.npy", mmap_mode="r")[s].astype(np.float64)
zs = F["z_start"][s].astype(np.float64); tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64)
step = float(np.mean(G.NativeTransform.from_json(RF + "/c1/refit_drymatched_20260918/kethara/candidate_transform.json").mean_step_km()))
rise = np.maximum(tm - zs, 0.0); lam = (tm[mm].mean() - raw[mm].mean()) / rise[mm].mean()
d = np.where(mm, raw + lam * rise - tm, 0.0)
mg = np.maximum(tp - tm, 1e-3); cap = tm + 1.4 * (tp - tm)
def knee(v):
    k0 = zs + 0.8 * (cap - zs); span = np.maximum(cap - k0, 1e-3)
    return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)
out = {}
for km in (10.0, 20.0, 40.0):
    sg = km / step
    dl = ndimage.gaussian_filter(d, sg) / np.maximum(ndimage.gaussian_filter(mm.astype(np.float64), sg), 1e-6)
    hp = d - dl
    ab = mm & (hp > 0)
    e = float(np.percentile((hp / mg)[ab], 99)); sc = min(1.0, 1.0 / e)
    z = knee(tm + sc * hp)
    B = 64; bl = []
    for by in range(0, mm.shape[0], B):
        for bx in range(0, mm.shape[1], B):
            b = mm[by:by + B, bx:bx + B]
            if b.sum() >= 0.5 * B * B:
                t_ = tm[by:by + B, bx:bx + B][b].mean(); bl.append((z[by:by + B, bx:bx + B][b].mean() - t_) / t_)
    bl = np.array(bl)
    r5 = ndimage.maximum_filter(np.where(mm, z, tm), 5) - ndimage.minimum_filter(np.where(mm, z, tm), 5)
    out[f"hp_{int(km)}km"] = dict(e99=round(e, 2), s=round(sc, 3), rel_err=round(abs(float(z[mm].mean()) - float(tm[mm].mean())) / float(tm[mm].mean()), 4),
                                  within5_cap=round(float((z[mm] >= cap[mm] - 5).mean()), 4), within5_peak=round(float((z[mm] >= tp[mm] - 5).mean()), 4),
                                  block_err_p10_p50_p90=[round(float(np.percentile(bl, q)), 3) for q in (10, 50, 90)], blocks_abs_gt_10pct=round(float((np.abs(bl) > 0.1).mean()), 3),
                                  relief5_p50=round(float(np.median(r5[mm])), 1))
print(json.dumps(out, indent=1))
