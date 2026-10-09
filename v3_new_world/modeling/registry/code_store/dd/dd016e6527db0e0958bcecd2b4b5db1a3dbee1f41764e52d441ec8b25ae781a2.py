"""agent_E scratch (v30 design): the KE-2 group fit emulated on Kethara's full baseline arrays (group-constant factors), the
fit variants for a group whose mean-fit scale r_g > 3:
  A  the lift (shaped) + v21's p99 step + v21's two multiplicative adj passes about the start (the spec read literally)
  A0 the lift (constant) + v21 as A
  B  the lift (shaped) + v21's p99 step, the mean re-met by two SHAPED additive re-lifts, the knee at v21's cap
  C  the lift (shaped), then the whole relief around the target scaled to the margin: z = tm + s (z - tm), s = min(1, 1/e99)
     (both sides, the mean kept), the knee at v21's cap
The 2-D measures on the KE-2 interior window 2859 2723 400 x 400 (5-cell relief of the region cells and hills vs the record)."""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kethara"
F = np.load(RF / "uplift_field_20260927_v1_kethara" / "kethara_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_partition.npz")
dom = np.load(LEM / "kethara_lem_domain.npy")
m = dom & (F["upl_type"] == 2) & (F["upl_group"] == 40001)
raw = np.load(LEM / "kethara_lem_raw.npy", mmap_mode="r"); fin = np.load(LEM / "kethara_lem.npy", mmap_mode="r")
zrec_f = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_elev_feathered.npy", mmap_mode="r")
K = 1.4
zu = raw[m].astype(np.float64); zsu = F["z_start"][m].astype(np.float64); tm = F["upl_mean"][m].astype(np.float64); tp = F["upl_peak"][m].astype(np.float64)
mg = np.maximum(tp - tm, 1e-3); capp = tm + K * (tp - tm)
rise = np.maximum(tm - zsu, 0.0)


def knee(v, zsv, cap):
    k0 = zsv + 0.8 * (cap - zsv)
    span = np.maximum(cap - k0, 1e-3)
    return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)


def e99(z):
    ab = z > tm
    return float(np.percentile(((z - tm) / mg)[ab], 99)) if ab.any() else 0.0


def lift_shaped(z):
    lam = (tm.mean() - z.mean()) / max(rise.mean(), 1e-6)
    return z + lam * rise, lam


def fitA(z0):
    z = z0.copy(); e = e99(z); f = 1.0 / e if e > 1 else 1.0
    z = np.where(z > tm, tm + (z - tm) * f, z)
    for _ in range(2):
        b_ = zsu.mean(); adj = float(np.clip((tm.mean() - b_) / max(z.mean() - b_, 1.0), 0.5, 2.0))
        z = knee(zsu + np.maximum(z - zsu, 0.0) * adj + np.minimum(z - zsu, 0.0), zsu, capp)
    return z


def fitB(z0):
    z = z0.copy(); e = e99(z); f = 1.0 / e if e > 1 else 1.0
    z = np.where(z > tm, tm + (z - tm) * f, z)
    for _ in range(2):
        z, _ = lift_shaped(z)
        z = knee(z, zsu, capp)
    return z


def fitC(z0):
    e = e99(z0); s = min(1.0, 1.0 / e) if e > 0 else 1.0
    z = tm + s * (z0 - tm)
    return knee(z, zsu, capp), s


def stats(z):
    ab = z > tm
    return dict(rel_err=round(abs(float(z.mean()) - float(tm.mean())) / float(tm.mean()), 4), e99=round(e99(z), 3),
                within5_cap=round(float((z >= capp - 5.0).mean()), 4), within5_field_peak=round(float((z >= tp - 5.0).mean()), 4))


zl, lam = lift_shaped(zu)
zc = zu + (tm.mean() - zu.mean())
res = dict(lam=round(lam, 4), constant_lift_m=round(float(tm.mean() - zu.mean()), 1), e99_after_lift_shaped=round(e99(zl), 2), e99_after_lift_constant=round(e99(zc), 2))
zA = fitA(zl); zA0 = fitA(zc); zB = fitB(zl); zCv, sC = fitC(zl)
res["A_shaped_v21"] = stats(zA); res["A0_constant_v21"] = stats(zA0); res["B_shaped_relift"] = stats(zB); res["C_shaped_symmetric"] = dict(s=round(sC, 4), **stats(zCv))
res["baseline_v27"] = stats(fin[m].astype(np.float64))
# the 2-D window: relief of each variant (the group arrays placed back on the sheet)
y0, x0, S = 2859, 2723, 400
sw = (slice(y0, y0 + S), slice(x0, x0 + S))
mw = m[sw]
cls = P["cls"][sw]
ys, xs = np.nonzero(m)
inw = (ys >= y0) & (ys < y0 + S) & (xs >= x0) & (xs < x0 + S)


def place(v):
    a = np.array(fin[sw], np.float64)
    a[ys[inw] - y0, xs[inw] - x0] = v[inw]
    return a


def r5(a):
    return ndimage.maximum_filter(a, 5) - ndimage.minimum_filter(a, 5)


hl = mw & (cls == 6)
for nm, v in (("record", None), ("model_raw", zu), ("baseline_v27", fin[m].astype(np.float64)), ("A_shaped_v21", zA), ("A0_constant_v21", zA0), ("B_shaped_relift", zB), ("C_shaped_symmetric", zCv)):
    a = np.array(zrec_f[sw], np.float64) if v is None else place(v)
    rr = r5(a)
    res.setdefault("window_relief5_p10_p50_p90", {})[nm] = dict(cells=[round(float(np.percentile(rr[mw], q)), 1) for q in (10, 50, 90)],
                                                                 hills_p50=round(float(np.median(rr[hl])), 1), smooth_lt10=round(float((rr[mw] < 10).mean()), 4))
print(json.dumps(res, indent=1))
(Path(__file__).resolve().parent / "runs" / "emulate_v30.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
