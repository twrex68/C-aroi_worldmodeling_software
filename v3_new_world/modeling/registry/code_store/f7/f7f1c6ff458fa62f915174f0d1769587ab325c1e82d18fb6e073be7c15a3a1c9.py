"""agent_E scratch: the r_g spread on Kethara's full baseline, v29 (the fallback groups at their clipped r_g) vs v30 (at 1):
the scale the NEIGHBOURING groups' cells take (types 1, 3 and non-fallback 2)."""
import json
import numpy as np
from scipy import ndimage
import cearoi_native_geom_v1 as G
RF = r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf1"
F = np.load(RF + "/uplift_field_20260927_v1_kethara/kethara_uplift_field.npz")
dom = np.load(RF + "/mountain_lem_20260927_v1_kethara/kethara_lem_domain.npy")
raw = np.load(RF + "/mountain_lem_20260927_v1_kethara/kethara_lem_raw.npy", mmap_mode="r")
ut = F["upl_type"]; ug = F["upl_group"]; U = dom & (ut > 0)
gid = ug[U]; tyu = ut[U]; zu = raw[U].astype(np.float64); zsu = F["z_start"][U].astype(np.float64); tm = F["upl_mean"][U].astype(np.float64); tp = F["upl_peak"][U].astype(np.float64)
tm = np.where(tyu == 1, np.minimum(tm * 1.10, 0.97 * tp), tm)
order_ = np.argsort(gid, kind="stable"); gs_, st_, ct_ = np.unique(gid[order_], return_index=True, return_counts=True)
r_g = np.ones(gs_.size)
for j, (s0, c0) in enumerate(zip(st_, ct_)):
    idx = order_[s0:s0 + c0]
    if tyu[idx[0]] == 4:
        continue
    if tyu[idx[0]] == 3:
        base = float(np.percentile(zsu[idx], 5)); ach = float(np.percentile(zu[idx], 99)); r_g[j] = (float(tp[idx].max()) - base) / max(ach - base, 1.0)
    else:
        r_g[j] = (tm[idx].mean() - zsu[idx].mean()) / max(zu[idx].mean() - zsu[idx].mean(), 1.0)
fb = np.array([tyu[order_[s0]] == 2 and r_g[j] > 3.0 for j, s0 in enumerate(st_)])
nt = G.NativeTransform.from_json(RF + "/c1/refit_drymatched_20260918/kethara/candidate_transform.json")
sg = max(1.0, 15.0 / float(np.mean(nt.mean_step_km())))
den = ndimage.gaussian_filter(U.astype(np.float32), sg)
def spread(v):
    rc = np.zeros(U.shape, np.float32); rc[U] = v[np.searchsorted(gs_, gid)]
    return np.where(den > 1e-6, ndimage.gaussian_filter(rc, sg) / np.maximum(den, 1e-6), 1.0)[U]
r29 = np.clip(r_g, 0.02, 20.0); r30 = r29.copy(); r30[fb] = 1.0
a, b = spread(r29), spread(r30)
fbc = fb[np.searchsorted(gs_, gid)]
out = {"fallback_groups": [int(g) for g in gs_[fb]]}
for t in (1, 2, 3):
    m = (~fbc) & (tyu == t)
    d = np.abs(a - b)[m]; ch = d > 1e-6
    own = r29[np.searchsorted(gs_, gid)][m]
    out[f"type{t}"] = dict(cells=int(m.sum()), changed=int(ch.sum()), rs_v29_p50_p99_max_of_changed=[round(float(np.percentile(a[m][ch], q)), 3) for q in (50, 99)] + [round(float(a[m][ch].max()), 3)] if ch.any() else None,
                           rs_v30_p50_p99_max_of_changed=[round(float(np.percentile(b[m][ch], q)), 3) for q in (50, 99)] + [round(float(b[m][ch].max()), 3)] if ch.any() else None,
                           changed_by_gt_0p05=int((d > 0.05).sum()), own_r_g_p50=round(float(np.median(own[ch])), 3) if ch.any() else None)
print(json.dumps(out, indent=1))
