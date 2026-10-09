"""agent_G2: D31 EMULATION 3 (read-only): the keep fit with the cap share bounded over the group AND over its hill (cls 6)
cells. Full-sheet v30 rollout arrays; floor 150 m; soft cap tm + 1.4 (tp' - tm)."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kal_torith"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
cls = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")["cls"]
dom = np.load(LEM / "kal_torith_lem_domain.npy")
ug = F["upl_group"]; ut = F["upl_type"]
sel = dom & (ut == 2) & (ug == 40001)
ys, xs = np.nonzero(sel)
S = (slice(ys.min() - 8, ys.max() + 9), slice(xs.min() - 8, xs.max() + 9))
m = sel[S]; cS = cls[S]
zr = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")[S].astype(np.float64)
zf = np.load(LEM / "kal_torith_lem.npy", mmap_mode="r")[S].astype(np.float64)
zs0 = F["z_start"][S].astype(np.float64); tm = F["upl_mean"][S].astype(np.float64); tp = F["upl_peak"][S].astype(np.float64)
plain = m & ~np.isin(cS, (4, 5, 6, 11)); hill = m & (cS == 6)
zu = zr[m]; zsu = zs0[m]; tmu = tm[m]; hu = hill[m]
tpw = np.maximum(tp[m], tmu + 150.0)
rise = np.maximum(tmu - zsu, 0.0); M = 1.4 * (tpw - tmu); cap = tmu + M


KN = "tanh"
def fit(s, lam):
    v = tmu + s * (zu + lam * rise - tmu)
    d_ = np.maximum(v - tmu, 0.0)
    c_ = M * np.tanh(d_ / M) if KN == "tanh" else (M * (1 - np.exp(-d_ / M)) if KN == "exp" else M * d_ / (M + d_))
    return np.where(v > tmu, tmu + c_, v)


def lam_for(s):
    lo, hi = 0.7047, 1.7047
    while fit(s, hi).mean() < tmu.mean():
        lo, hi = hi, hi + 2 * (hi - lo)
    for _ in range(48):
        mid = 0.5 * (lo + hi)
        if fit(s, mid).mean() < tmu.mean():
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def shares(s):
    z = fit(s, lam_for(s)); at = z >= cap - 5.0
    return float(at.mean()), float(at[hu].mean()), z


import sys
KN = sys.argv[1]
for s in [float(x) for x in sys.argv[2].split(",")]:
    a, h, z = shares(s)
    Z = zf.copy(); Z[m] = z
    r5 = ndimage.maximum_filter(Z, 5) - ndimage.minimum_filter(Z, 5)
    print(json.dumps(dict(kn=KN, s=s, share_all=round(a, 4), share_hills=round(h, 4), relief5_plain_p50=round(float(np.median(r5[plain])), 1),
                          relief5_hill_p50=round(float(np.median(r5[hill])), 1),
                          hill_mean_rel_err=round(abs(z[hu].mean() - tmu[hu].mean()) / tmu[hu].mean(), 4))), flush=True)
