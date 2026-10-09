"""agent_G2: D30 EMULATION 2 (read-only, full-sheet v30 rollout arrays): NON-NEGATIVE texture splits.
The spec's additive split (Gaussian mean low-pass) drives 36% of comp 32's cells below the component base (min -3.2 km)
at (12 km, 0.40): the valley depth below the local mean is kept at r_hi while the mean is scaled to r_lo. Variants:
  add   : the spec (for reference)
  clip  : the spec, composite >= 0 (cells at the base)
  pos   : positive texture only: r_lo g + (r_hi - r_lo) max(g - g_lo, 0)
  env   : the SUBENVELOPE split: g_lo = min(gauss(minfilter(g, LO km), LO/2 km), g) (the valley-floor surface), g_hi = g - g_lo >= 0
    python emu_part1b.py VARIANT LO_KM R_TEX comps"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import cearoi_f5_metrics_v1 as F5  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
LEM = RF / "mountain_lem_20260927_v1_kal_torith"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
cls = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")["cls"]
dom = np.load(LEM / "kal_torith_lem_domain.npy")
zraw = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")
zst = np.load(LEM / "kal_torith_lem_start.npy", mmap_mode="r")
zfin = np.load(LEM / "kal_torith_lem.npy", mmap_mode="r")
ceilF = F["ceiling"]
DY, DX, step = 0.9, 0.5557, 0.7279
lab_r, n_r = ndimage.label(cls == 4, np.ones((3, 3), bool))
objs = ndimage.find_objects(lab_r)
VAR = sys.argv[1]; LO_KM = float(sys.argv[2]); R_TEX = float(sys.argv[3])
comps = [int(c) for c in sys.argv[4].split(",")] if len(sys.argv) > 4 else [32]
BANDS = ((2, 6), (6, 15), (15, 40)); ALPS = {"2-6km": 139.73, "6-15km": 185.63, "15-40km": 196.27}


def knee4(v, c, s):
    band = np.clip(0.15 * (c - s), 1.0, 600.0)
    k0 = c - band
    return np.where(v > k0, k0 + band * np.tanh((v - k0) / band), v)


for i in comps:
    sl = objs[i - 1]; pad = 40
    S = (slice(max(0, sl[0].start - pad), sl[0].stop + pad), slice(max(0, sl[1].start - pad), sl[1].stop + pad))
    m = (lab_r[S] == i) & dom[S]
    zi = np.asarray(zraw[S]).astype(np.float64); zs = np.asarray(zst[S]).astype(np.float64)
    ce = ceilF[S].astype(np.float64); zf = np.asarray(zfin[S]).astype(np.float64)
    target = float(np.median(ce[m])); bl = float(zs[m].min()); ach = float(np.percentile(zi[m], 99))
    q = (target - bl) / max(ach - bl, 1.0); T = target - bl
    g = np.where(m, np.maximum(zi - bl, 0.0), 0.0); neg = np.minimum(zi - bl, 0.0)
    sig = (LO_KM / DY, LO_KM / DX)
    if VAR in ("add", "clip", "pos", "soft", "soft2"):
        den = ndimage.gaussian_filter(m.astype(np.float64), sig, mode="constant")
        glo = np.where(m, ndimage.gaussian_filter(g, sig, mode="constant") / np.maximum(den, 1e-12), 0.0)
    else:   # env: the valley-floor surface
        fy, fx = max(3, int(round(LO_KM / DY)) | 1), max(3, int(round(LO_KM / DX)) | 1)
        big = np.where(m, g, np.inf)
        mn = ndimage.minimum_filter(big, size=(fy, fx), mode="constant", cval=np.inf)
        mn = np.where(np.isfinite(mn), mn, 0.0)
        sg2 = (0.5 * LO_KM / DY, 0.5 * LO_KM / DX)
        den = ndimage.gaussian_filter(m.astype(np.float64), sg2, mode="constant")
        sm = ndimage.gaussian_filter(np.where(m, mn, 0.0), sg2, mode="constant") / np.maximum(den, 1e-12)
        glo = np.where(m, np.minimum(sm, g), 0.0)
    ghi = np.where(m, g - glo, 0.0)

    def compf(rl):
        rh = max(rl, R_TEX)
        if VAR == "add":
            return rl * glo + rh * ghi
        if VAR == "clip":
            return np.maximum(rl * glo + rh * ghi, 0.0)
        if VAR == "pos":
            return rl * g + (rh - rl) * np.maximum(ghi, 0.0)
        if VAR == "soft":
            b_ = rl * glo
            x_ = rh * ghi / np.maximum(b_, 1e-6)
            return np.where(x_ >= 0.0, b_ + rh * ghi, b_ * np.exp(np.minimum(x_, 0.0)))
        if VAR == "soft2":     # the linear fit rl g, the extra valley deepening (rh - rl)(-ghi) softened: a exp(-e / a)
            a_ = rl * g
            e_ = (rh - rl) * np.maximum(-ghi, 0.0)
            return np.where(ghi >= 0.0, a_ + (rh - rl) * ghi, a_ * np.exp(-e_ / np.maximum(a_, 1e-6)))
        return rl * glo + rh * ghi
    mode = "split"
    if float(np.percentile(compf(0.0)[m], 99)) > T:
        rl = rh = q; comp = q * g; mode = "plain_unfloored"
    else:
        lo_, hi_ = 0.0, 5.0
        for _ in range(50):
            mid = 0.5 * (lo_ + hi_)
            if float(np.percentile(compf(mid)[m], 99)) > T:
                hi_ = mid
            else:
                lo_ = mid
        rl = lo_; rh = max(rl, R_TEX); comp = compf(rl)
    r30 = float(np.clip(q, 0.2, 5.0))
    z30 = zf.copy()
    z31 = zf.copy(); z31[m] = bl + comp[m] + neg[m]
    z31[m] = knee4(z31[m], ce[m], zs[m]); z31[m] = np.minimum(z31[m], ce[m])
    r5 = ndimage.maximum_filter(z31, 5) - ndimage.minimum_filter(z31, 5)
    r5o = ndimage.maximum_filter(z30, 5) - ndimage.minimum_filter(z30, 5)
    b31 = F5.band_rms(z31, step, BANDS, m); b30 = F5.band_rms(z30, step, BANDS, m)
    row = dict(var=VAR, lo=LO_KM, rtex=R_TEX, comp=i, mode=mode, q=round(q, 4), r_lo=round(rl, 4), r_hi=round(rh, 4),
               at_ceiling=round(float((z31[m] >= ce[m] - 5.0).mean()), 4), below_base=round(float((z31[m] < bl - 0.5).mean()), 4),
               at_base=round(float((np.abs(z31[m] - bl) < 0.5).mean()), 4), near_base_50m=round(float((z31[m] < bl + 50.0).mean()), 4), zmin=round(float(z31[m].min()), 1),
               smooth5_lt10=(round(float((r5o[m] < 10).mean()), 4), round(float((r5[m] < 10).mean()), 4)),
               relief5_p50=(round(float(np.median(r5o[m])), 1), round(float(np.median(r5[m])), 1)),
               hyps=(round((float(z30[m].mean()) - bl) / T, 3), round((float(z31[m].mean()) - bl) / T, 3), round((float(zi[m].mean()) - bl) / (ach - bl), 3)),
               bands_over_alps=({k: round(b30[k] / ALPS[k], 2) for k in b30}, {k: round(b31[k] / ALPS[k], 2) for k in b31}),
               mean_m=(round(float(z30[m].mean())), round(float(z31[m].mean()))))
    print(json.dumps(row), flush=True)
