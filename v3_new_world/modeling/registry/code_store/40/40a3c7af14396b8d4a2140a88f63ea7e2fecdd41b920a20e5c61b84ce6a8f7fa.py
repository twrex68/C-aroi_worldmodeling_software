"""agent_G2: D30 EMULATION on the full-sheet v30 rollout arrays (read-only): the texture-preserving envelope fit on
the floored range components. v30's rescale + soft ceiling (cls 4) + clamp reproduced first (checked against the saved
final surface), then the split fit g = g_lo + g_hi (masked Gaussian low-pass), r_hi = max(r_lo, R), r_lo by bisection."""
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
P = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
cls = P["cls"]
dom = np.load(LEM / "kal_torith_lem_domain.npy")
zraw = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")
zst = np.load(LEM / "kal_torith_lem_start.npy", mmap_mode="r")
zfin = np.load(LEM / "kal_torith_lem.npy", mmap_mode="r")
ceilF = F["ceiling"]
rep = json.loads((LEM / "report.json").read_text(encoding="utf-8"))
resc = {r["comp"]: r for r in rep["rescale"]}
DY, DX = 0.9, 0.5557   # the sheet mean steps (nt.mean_step_km)
step = 0.7279
lab_r, n_r = ndimage.label(cls == 4, np.ones((3, 3), bool))
objs = ndimage.find_objects(lab_r)
LO_KM = float(sys.argv[1]) if len(sys.argv) > 1 else 12.0
R_TEX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.40
ISO = (sys.argv[3] if len(sys.argv) > 3 else "axis") == "axis"
comps = [int(c) for c in sys.argv[4].split(",")] if len(sys.argv) > 4 else [32, 33, 8, 77, 2, 43, 60]
BANDS = ((2, 6), (6, 15), (15, 40))


def knee4(v, c, s):
    band = np.clip(0.15 * (c - s), 1.0, 600.0)
    k0 = c - band
    return np.where(v > k0, k0 + band * np.tanh((v - k0) / band), v)


out = []
for i in comps:
    sl = objs[i - 1]
    pad = 40
    S = (slice(max(0, sl[0].start - pad), sl[0].stop + pad), slice(max(0, sl[1].start - pad), sl[1].stop + pad))
    m = (lab_r[S] == i) & dom[S]
    zi = np.asarray(zraw[S]).astype(np.float64)
    zs = np.asarray(zst[S]).astype(np.float64)
    ce = ceilF[S].astype(np.float64)
    zf = np.asarray(zfin[S]).astype(np.float64)
    target = float(np.median(ce[m][np.isfinite(ce[m])])); bl = float(zs[m].min()); ach = float(np.percentile(zi[m], 99))
    q = (target - bl) / max(ach - bl, 1.0)
    r30 = float(np.clip(q, 0.2, 5.0))
    g = np.where(m, np.maximum(zi - bl, 0.0), 0.0); neg = np.minimum(zi - bl, 0.0)
    z30 = zf.copy()
    z30[m] = bl + g[m] * r30 + neg[m]
    z30[m] = knee4(z30[m], ce[m], zs[m]); z30[m] = np.minimum(z30[m], ce[m])
    rec = resc.get(i, {})
    chk = dict(envelope=(round(target), rec.get("envelope")), base=(round(bl), rec.get("base")), p99=(round(ach), rec.get("p99_free")),
               scale=(round(r30, 3), rec.get("scale")), emu_vs_saved_max_abs=round(float(np.abs(z30[m] - zf[m]).max()), 3),
               emu_vs_saved_eq_share=round(float((np.abs(z30[m] - zf[m]) < 1e-3).mean()), 4))
    sig = (LO_KM / DY, LO_KM / DX) if ISO else (LO_KM / step, LO_KM / step)
    den = ndimage.gaussian_filter(m.astype(np.float64), sig, mode="constant")
    glo = np.where(m, ndimage.gaussian_filter(g, sig, mode="constant") / np.maximum(den, 1e-12), 0.0)
    ghi = np.where(m, g - glo, 0.0)
    T = target - bl

    def p99c(rl):
        return float(np.percentile((rl * glo + max(rl, R_TEX) * ghi)[m], 99))
    mode = "split"
    if p99c(0.0) > T:
        rl = rh = q; mode = "plain_unfloored"
        comp = q * g
    else:
        lo_, hi_ = 0.0, 5.0
        for _ in range(60):
            mid = 0.5 * (lo_ + hi_)
            if p99c(mid) > T:
                hi_ = mid
            else:
                lo_ = mid
        rl = lo_; rh = max(rl, R_TEX)
        comp = rl * glo + rh * ghi
    z31 = zf.copy()
    z31[m] = bl + comp[m] + neg[m]
    pre31 = z31[m].copy()
    z31[m] = knee4(z31[m], ce[m], zs[m]); z31[m] = np.minimum(z31[m], ce[m])
    fin = np.isfinite(ce) & m
    at30 = float((z30[fin] >= ce[fin] - 5.0).mean()); at31 = float((z31[fin] >= ce[fin] - 5.0).mean())
    over30 = float((bl + g[m] * r30 + neg[m] >= ce[m] - 5.0).mean()); over31 = float((pre31 >= ce[m] - 5.0).mean())
    b30 = F5.band_rms(z30, step, BANDS, m); b31 = F5.band_rms(z31, step, BANDS, m); braw = F5.band_rms(zi, step, BANDS, m)
    gpos = m & (g > 0)
    row = dict(comp=i, px=int(m.sum()), check_v30=chk, q=round(q, 4), mode=mode, r_lo=round(rl, 4), r_hi=round(rh, 4),
               comp_neg_share=round(float((comp[gpos] < 0).mean()), 4), comp_min_m=round(float(comp[m].min()), 1),
               comp_p1_m=round(float(np.percentile(comp[m], 1)), 1), g0_share=round(float((g[m] <= 0).mean()), 4),
               z31_below_base_share=round(float((z31[m] < bl - 0.5).mean()), 4), z31_min=round(float(z31[m].min()), 1),
               composite_p99_over_T=round(float(np.percentile(comp[m], 99)) / T, 4),
               ghi_p99_m=round(float(np.percentile(ghi[m], 99)), 1), glo_p99_m=round(float(np.percentile(glo[m], 99)), 1),
               at_ceiling_v30=round(at30, 4), at_ceiling_v31=round(at31, 4), prefit_over_ceiling_m5_v30=round(over30, 4), prefit_v31=round(over31, 4),
               bands_v30={k: round(v, 1) for k, v in b30.items()}, bands_v31={k: round(v, 1) for k, v in b31.items()},
               bands_raw={k: round(v, 1) for k, v in braw.items()},
               band_ratio_v31_v30={k: round(b31[k] / max(b30[k], 1e-9), 2) for k in b30},
               mean_m=(round(float(z30[m].mean()), 1), round(float(z31[m].mean()), 1)),
               hyps_mean_minus_base_over_T=(round((float(z30[m].mean()) - bl) / T, 3), round((float(z31[m].mean()) - bl) / T, 3), round((float(zi[m].mean()) - bl) / (ach - bl), 3)),
               bands_over_alps_v31={k: round(b31[k] / {'2-6km': 139.73, '6-15km': 185.63, '15-40km': 196.27}[k], 2) for k in b31})
    print(json.dumps(row), flush=True)
    out.append(row)
(Path(__file__).parent / f"emu_part1_lo{int(LO_KM)}_r{int(R_TEX * 100)}_{'axis' if ISO else 'scalar'}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
