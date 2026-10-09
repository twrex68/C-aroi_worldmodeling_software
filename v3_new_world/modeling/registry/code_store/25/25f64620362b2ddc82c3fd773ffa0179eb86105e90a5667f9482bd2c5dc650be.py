"""agent_G2: D31 EMULATION 4 (read-only, full-sheet v30 rollout arrays): the model's LOCAL relief kept on the ruled mean
field: d = z_model - upl_mean, hp = d - masked lowpass(d, L km) over the group, z = tm + g(c + s hp), g = identity below the
mean and the rational soft cap M x / (M + x) above it (M = 1.4 (tp' - tm), tp' = max(tp, tm + 150)), c by bisection so the
group mean is met. Residual vs the target by rise bins, relief, cap shares.
    python emu_kt1e.py L_KM[,L2...] s"""
import json
import sys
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
DY, DX = 0.9, 0.5557
tpw = np.maximum(tp, tm + 150.0); M = 1.4 * (tpw - tm); cap = tm + M
rise = tm - zs0
d = np.where(m, zr - tm, 0.0)
for L in [float(v) for v in sys.argv[1].split(",")]:
    sig = (L / DY, L / DX)
    den = ndimage.gaussian_filter(m.astype(np.float64), sig, mode="constant")
    dlo = np.where(m, ndimage.gaussian_filter(d, sig, mode="constant") / np.maximum(den, 1e-12), 0.0)
    hp = np.where(m, d - dlo, 0.0)
    for s in [float(v) for v in sys.argv[2].split(",")]:
        def zfit(c):
            x = c + s * hp[m]
            return tm[m] + np.where(x > 0, M[m] * np.maximum(x, 0) / (M[m] + np.maximum(x, 0)), x)
        lo, hi = -500.0, 500.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if zfit(mid).mean() < tm[m].mean():
                lo = mid
            else:
                hi = mid
        c = 0.5 * (lo + hi); zk = zfit(c)
        Z = zf.copy(); Z[m] = zk
        r5 = ndimage.maximum_filter(Z, 5) - ndimage.minimum_filter(Z, 5)
        n9 = 13
        r9 = ndimage.maximum_filter(Z, n9) - ndimage.minimum_filter(Z, n9)
        res = zk - tm[m]; ri = rise[m]
        bins = {}
        for a_, b_ in ((-1e9, 5), (5, 20), (20, 50), (50, 150), (150, 1e9)):
            k = (ri >= a_) & (ri < b_)
            bins[f"{a_:g}..{b_:g}"] = [round(float(np.percentile(res[k], q)), 0) for q in (10, 50, 90)]
        at = zk >= cap[m] - 5.0
        print(json.dumps(dict(L=L, s=s, c=round(c, 1), rel_err=round(abs(zk.mean() - tm[m].mean()) / tm[m].mean(), 5),
                              within5_cap_all=round(float(at.mean()), 4), within5_cap_hills=round(float(at[hill[m]].mean()), 4),
                              above_ruled_peak=round(float((zk > tp[m] + 0.01).mean()), 3),
                              relief5_plain_p50=round(float(np.median(r5[plain])), 1), relief5_hill_p50=round(float(np.median(r5[hill])), 1),
                              relief9km_plain_p50=round(float(np.median(r9[plain])), 1), smooth_plain=round(float((r5[plain] < 10).mean()), 4),
                              resid_by_rise=bins)), flush=True)
