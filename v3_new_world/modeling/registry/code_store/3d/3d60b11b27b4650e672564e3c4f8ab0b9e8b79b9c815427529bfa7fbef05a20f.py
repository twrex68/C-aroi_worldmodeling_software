"""agent_G2: D31 EMULATION on the full-sheet v30 rollout arrays (read-only): KT-1 (group 40001) under candidate fits.
The final region surface = knee(fit, record start, cap) (v30 + v21: the fallback group's zb = knee(zfb30, zsu, capp));
the other cells from v30's final surface (for the 5-cell relief at the region edge)."""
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
step = 0.7279
plain = m & ~np.isin(cS, (4, 5, 6, 11)); hill = m & (cS == 6)
rise = np.maximum(tm - zs0, 0.0)
lam = (tm[m].mean() - zr[m].mean()) / rise[m].mean()
zl = np.where(m, zr + lam * rise, 0.0)
d = np.where(m, zl - tm, 0.0)
print("lam", round(lam, 4), "mean d", round(float(d[m].mean()), 6))


def knee(v, zsv, cap):
    k0 = zsv + 0.8 * (cap - zsv)
    span = np.maximum(cap - k0, 1e-3)
    return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)


def lowpass(v, sig_km):
    sg = max(1.0, sig_km / step)
    num = ndimage.gaussian_filter(np.where(m, v, 0.0), sg)
    den = ndimage.gaussian_filter(m.astype(np.float64), sg)
    return np.where(m, num / np.maximum(den, 1e-9), 0.0)


def measure(name, zfit, capm):
    capp = tm + 1.4 * capm
    zk = np.where(m, knee(zfit, zs0, capp), zf)
    ce = np.maximum(np.where(np.isfinite(ceil0), ceil0, -np.inf), capp)
    r5 = ndimage.maximum_filter(zk, 5) - ndimage.minimum_filter(zk, 5)
    mg = np.maximum(capm, 1e-3); ab = m & (zk > tm)
    row = dict(case=name, rel_err=round(abs(zk[m].mean() - tm[m].mean()) / tm[m].mean(), 5),
               within5_ceiling=round(float((zk[m] >= ce[m] - 5.0).mean()), 4), within5_cap=round(float((zk[m] >= capp[m] - 5.0).mean()), 4),
               e99_after=round(float(np.percentile(((zk - tm) / mg)[ab], 99)), 3),
               relief5_plain_p50=round(float(np.median(r5[plain])), 1), relief5_hill_p50=round(float(np.median(r5[hill])), 1),
               relief5_plain_p90=round(float(np.percentile(r5[plain], 90)), 1),
               smooth_lt10_plain=round(float((r5[plain] < 10).mean()), 4))
    print(json.dumps(row), flush=True)
    return row


r5raw = ndimage.maximum_filter(np.where(m, zr, zf), 5) - ndimage.minimum_filter(np.where(m, zr, zf), 5)
print("raw model 5-cell relief p50 plain", round(float(np.median(r5raw[plain])), 1), "hill", round(float(np.median(r5raw[hill])), 1))
rows = []
# A: v30
mg0 = np.maximum(tp - tm, 1e-3); ab = m & (zl > tm)
e99 = float(np.percentile((d / mg0)[ab], 99)); s = min(1.0, 1.0 / e99)
rows.append(measure(f"A v30 s={s:.4f}", tm + s * d, mg0))
for SC in (150.0,):
    mgF = np.maximum(np.maximum(tp, tm + SC) - tm, 1e-3)
    e99 = float(np.percentile((d / mgF)[ab], 99)); s = min(1.0, 1.0 / e99)
    rows.append(measure(f"B floor{SC:.0f} s={s:.4f}", tm + s * d, mgF))
    abp = ab & plain
    e99p = float(np.percentile((d / mgF)[abp], 99)); sp = min(1.0, 1.0 / e99p)
    rows.append(measure(f"C floor{SC:.0f}+plain-e99 s={sp:.4f}", tm + sp * d, mgF))
    rows.append(measure(f"s=1 floor{SC:.0f}", tm + d, mgF))
    for LO in (6.0, 12.0):
        dlo = lowpass(d, LO); dhi = np.where(m, d - dlo, 0.0)
        print(f"split {LO} km: hi p99 over above {np.percentile(dhi[ab], 99):.1f} m, lo p99 {np.percentile(dlo[ab], 99):.1f}; "
              f"std hi {dhi[m].std():.1f} lo {dlo[m].std():.1f}")
        for RH in (0.4, 0.7, 1.0):
            def comp(rl):
                return rl * dlo + max(rl, RH) * dhi
            # bisection: p99 over above-mean (of the composite) of comp / mgF == 1
            def f(rl):
                c = comp(rl); a_ = m & (c > 0)
                return float(np.percentile((c / mgF)[a_], 99)) - 1.0
            if f(0.0) > 0:
                rl = None
                # fallback: r_hi solved with r_lo = 0
                lo_, hi_ = 0.0, RH
                for _ in range(40):
                    mid = 0.5 * (lo_ + hi_)
                    c = mid * dhi; a_ = m & (c > 0)
                    if float(np.percentile((c / mgF)[a_], 99)) > 1.0:
                        hi_ = mid
                    else:
                        lo_ = mid
                rows.append(measure(f"D split{LO:.0f} rh{RH} r_lo=0 overshoots -> r_hi solved {lo_:.4f}", tm + lo_ * dhi, mgF))
                continue
            lo_, hi_ = 0.0, 5.0
            for _ in range(50):
                mid = 0.5 * (lo_ + hi_)
                if f(mid) > 0:
                    hi_ = mid
                else:
                    lo_ = mid
            rl = lo_
            c = comp(rl)
            c = c - c[m].mean()      # the mean kept
            rows.append(measure(f"D split{LO:.0f} rh{RH} r_lo={rl:.4f}", tm + c, mgF))
(Path(__file__).parent / "emu_kt1.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
