"""agent_G2: D31 EMULATION 2 (read-only): the model's relief KEPT (s = 1) on the floored margin, the tail compressed per
cell by a knee, the group mean re-met by the shaped lift (lambda by bisection AFTER the knee)."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kal_torith"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
cls = P["cls"]
dom = np.load(LEM / "kal_torith_lem_domain.npy")
ug = F["upl_group"]; ut = F["upl_type"]
sel_full = dom & (ut == 2) & (ug == 40001)
ys, xs = np.nonzero(sel_full)
y0, y1, x0, x1 = ys.min() - 8, ys.max() + 9, xs.min() - 8, xs.max() + 9
S = (slice(y0, y1), slice(x0, x1))
m = sel_full[S]; cS = cls[S]
zr = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")[S].astype(np.float64)
zf = np.load(LEM / "kal_torith_lem.npy", mmap_mode="r")[S].astype(np.float64)
zs0 = F["z_start"][S].astype(np.float64)
tm = F["upl_mean"][S].astype(np.float64); tp = F["upl_peak"][S].astype(np.float64)
ceil0 = F["ceiling"][S].astype(np.float64)
plain = m & ~np.isin(cS, (4, 5, 6, 11)); hill = m & (cS == 6)
rise = np.maximum(tm - zs0, 0.0)
zu = zr[m]; zsu = zs0[m]; tmu = tm[m]; tpu = tp[m]; ru = rise[m]


def knee10(v, zsv, cap):
    k0 = zsv + 0.8 * (cap - zsv)
    span = np.maximum(cap - k0, 1e-3)
    return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)


def knee_gentle(v, t, cap):
    M = np.maximum(cap - t, 1e-3)
    return np.where(v > t, t + M * np.tanh((v - t) / M), v)


def fit(SC, kn, s=1.0):
    mg = np.maximum(np.maximum(tpu, tmu + SC) - tmu, 1e-3)
    capp = tmu + 1.4 * mg
    def g(lam):
        zl = zu + lam * ru
        zz = tmu + s * (zl - tmu)
        return knee10(zz, zsu, capp) if kn == "v10" else knee_gentle(zz, tmu, capp)
    lo, hi = -2.0, 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if g(mid).mean() < tmu.mean():
            lo = mid
        else:
            hi = mid
    return g(0.5 * (lo + hi)), 0.5 * (lo + hi), mg, capp


def solve_s(SC, share):
    lo_, hi_ = 0.0, 1.0
    zk, lam, mg, capp = fit(SC, "gentle", 1.0)
    if float((zk >= capp - 5.0).mean()) <= share:
        return 1.0
    for _ in range(22):
        mid = 0.5 * (lo_ + hi_)
        zk, lam, mg, capp = fit(SC, "gentle", mid)
        if float((zk >= capp - 5.0).mean()) > share:
            hi_ = mid
        else:
            lo_ = mid
    return lo_


import sys
rows = []
cases = ((0.0, "v10", 1.0), (150.0, "v10", 1.0), (150.0, "gentle", 1.0), (200.0, "gentle", 1.0), (250.0, "gentle", 1.0),
         (150.0, "gentle", 0.7), (150.0, "gentle", 0.5))
if len(sys.argv) > 1 and sys.argv[1] == "solve":
    cases = []
    for sh in (0.02, 0.03, 0.04):
        s_ = solve_s(150.0, sh)
        print("cap share", sh, "-> s", round(s_, 4), flush=True)
        cases.append((150.0, "gentle", s_))
for SC, kn, s in cases:
    zk, lam, mg, capp = fit(SC, kn, s)
    Z = zf.copy(); Z[m] = zk
    ce = np.maximum(np.where(np.isfinite(ceil0[m]), ceil0[m], -np.inf), capp)
    r5 = ndimage.maximum_filter(Z, 5) - ndimage.minimum_filter(Z, 5)
    ab = zk > tmu
    row = dict(floor=SC, knee=kn, s=s, lam=round(lam, 4), rel_err=round(abs(zk.mean() - tmu.mean()) / tmu.mean(), 5),
               within5_ceiling=round(float((zk >= ce - 5.0).mean()), 4), e99_after=round(float(np.percentile(((zk - tmu) / mg)[ab], 99)), 3),
               relief5_plain_p50=round(float(np.median(r5[plain])), 1), relief5_hill_p50=round(float(np.median(r5[hill])), 1),
               smooth_lt10_plain=round(float((r5[plain] < 10).mean()), 4),
               lift_m_p50_p90=[round(float(np.percentile(lam * ru, q)), 1) for q in (50, 90)])
    print(json.dumps(row), flush=True)
    rows.append(row)
(Path(__file__).parent / ("emu_kt1b_solve.json" if len(sys.argv) > 1 else "emu_kt1b.json")).write_text(json.dumps(rows, indent=1), encoding="utf-8")
