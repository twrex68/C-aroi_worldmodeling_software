"""agent C: NO DOUBLE COUNTING, every pair of a region's provinces inside the proof window. For each pair: the overlap
(both provinces' own memberships > M_MIN, region cells), the v16 field's peak rise there against the larger and the sum
of the two provinces' own peak targets (and against the bound over ALL the region's provinces), and the driver's
pre-carve and final raise there. The per-province memberships come from c1_rough_regions_v1.membership(return_parts)
(the region membership is exactly their maximum); the envelope and lobe factors are replicated from the v16 block and
validated against the field (target mean equality where no v15 hand-over applies).

    python overlap_pairs_v2.py <v16 field dir> <v16 lem dir> <region> <out.json> <slug> <part> <ref field dir> <y0> <x0> <h> <w>
(v2: any sheet and window; the all-sheet bindings)
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

AC = Path(__file__).resolve().parent
sys.path.insert(0, str(AC))
import measure_window as MW  # noqa: E402
from measure_window import RF, SC, LC_REACH_KM  # noqa: E402
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v1 as RR  # noqa: E402
import cearoi_sheet_geom_v2 as SG  # noqa: E402

fdir, ldir, region, outp = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
slug, PART, REFD = sys.argv[5], sys.argv[6], Path(sys.argv[7])
y0, x0, h, w = (int(v) for v in sys.argv[8:12])
MW.slug = slug
unit_noise_full = MW.unit_noise_full
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
Pp = np.load(RF / PART / f"{slug}_partition.npz"); cls_f = Pp["cls"]; lake_f = Pp["lake_id"] > 0
H, W = cls_f.shape
zr_f = np.load(RF / PART / f"{slug}_elev_feathered.npy").astype(np.float32)
F16 = np.load(fdir / f"{slug}_uplift_field.npz"); F15 = np.load(REFD / f"{slug}_uplift_field.npz")
RB = RR.load_bindings(AC / "rough_region_bindings_all_v1.json", slug)
reg = next(r for r in RB["regions"] if r["id"] == region); ri = [r["id"] for r in RB["regions"]].index(region) + 1
PV = RP.recompute(slug)
water_f = np.isin(cls_f, (0, 1, 2, 3)) | lake_f
Rv = RR.membership(slug, PV, reg, water_f, lake_f, RB["kinds"], return_parts=True)
by0, by1, bx0, bx1 = Rv["bbox"]
dy, dx = SG.sheet_geom(slug).mean_step_km(); px = 0.5 * (dy + dx)
lone_c = cls_f == 5; hill_c = cls_f == 6
lab_l, n_l = ndimage.label(lone_c, np.ones((3, 3), bool)); ltop = ndimage.maximum(zr_f, lab_l, np.arange(n_l + 1)).astype(np.float32)
lab_h, n_h = ndimage.label(hill_c, np.ones((3, 3), bool)); htop = ndimage.maximum(zr_f, lab_h, np.arange(n_h + 1)).astype(np.float32)
top = np.where(lone_c, ltop[lab_l], np.where(hill_c, htop[lab_h], 0.0)).astype(np.float32)
rpx = max(3, int(round(LC_REACH_KM / px)) | 1)
env = np.maximum(ndimage.gaussian_filter(ndimage.maximum_filter(top, size=rpx), 20.0 / px).astype(np.float32), zr_f)
sig = json.loads((fdir / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["uplands_v9"]["regions_v16"]["env_sigma_km"]
if sig > 0:
    supp = F16["region_m"] > RR.M_MIN
    num = ndimage.gaussian_filter(np.where(supp, env, 0.0).astype(np.float32), sig / px); den = ndimage.gaussian_filter(supp.astype(np.float32), sig / px)
    env = np.where(supp & (den > 1e-3), np.maximum(env, num / np.maximum(den, 1e-3)), env).astype(np.float32)
rel = np.maximum(env - zr_f, 0.0); g = np.clip(1.0 + 0.2 * unit_noise_full(H, W, px, 60.0, "region_lobes"), 0.5, 1.5)
wy0, wx0 = y0 - by0, x0 - bx0
cut = lambda a: a[wy0:wy0 + h, wx0:wx0 + w]  # noqa: E731
zr = zr_f[sw].astype(np.float64); relw = rel[sw].astype(np.float64); gw = g[sw].astype(np.float64)
fm = cut(Rv["fm"]).astype(np.float64) * cut(Rv["tf"]); fp = cut(Rv["fp"]).astype(np.float64) * cut(Rv["tf"])
up16 = F16["upl_peak"][sw].astype(np.float64); um16 = F16["upl_mean"][sw].astype(np.float64); zst = F16["z_start"][sw].astype(np.float64)
t16 = F16["upl_type"][sw]; g16 = F16["upl_group"][sw]; t15 = F15["upl_type"][sw]
regc = (t16 == 2) & (g16 == 40000 + ri)
z = np.load(ldir / f"{slug}_lem.npy").astype(np.float64); zs = np.load(ldir / f"{slug}_lem_start.npy").astype(np.float64)
parts = {pid: cut(mp).astype(np.float64) for pid, mp in Rv["parts"].items()}
mall = np.max(np.stack(list(parts.values())), axis=0)
# validation: the replicated region-only mean target equals the field where v15 did not hand over
tm_all = zr + mall * fm * relw * gw
chk = regc & (t15 != 2)
rep = dict(field=str(fdir), lem=str(ldir), region=region, window=[y0, x0, h, w],
           replica_mean_target_max_abs_diff_m=float(np.abs(tm_all.astype(np.float32) - um16.astype(np.float32))[chk].max()) if chk.any() else None, pairs={})


def peak(mm):
    return zr + np.maximum(mm * fp * relw * gw, 30.0 * mm)


floor_ = np.maximum(zst + 1.0, 0.0)
for a, b in itertools.combinations(reg["provinces"], 2):
    ma, mb = parts[a], parts[b]
    o = (ma > RR.M_MIN) & (mb > RR.M_MIN) & regc
    if not o.any():
        rep["pairs"][f"{a}+{b}"] = dict(overlap_px=0)
        continue
    pa, pb = peak(ma), peak(mb)
    imax = np.maximum(pa, pb); isum = zr + np.maximum((ma + mb) * fp * relw * gw, 30.0 * (ma + mb))
    bpair = np.maximum(np.maximum(imax, zr + np.maximum(ma, mb) * fm * relw * gw + 1.0), floor_)
    ball = np.maximum(np.maximum(peak(mall), tm_all + 1.0), floor_)
    third = (np.maximum(ma, mb) < mall - 1e-6)
    rep["pairs"][f"{a}+{b}"] = dict(
        overlap_px=int(o.sum()),
        field_peak_rise_max_m=round(float((up16 - zr)[o].max()), 1), max_individual_peak_rise_max_m=round(float((imax - zr)[o].max()), 1),
        sum_individual_peak_rise_max_m=round(float((isum - zr)[o].max()), 1),
        field_peak_gt_pair_bound_px=int(((up16 - bpair) > 1e-3)[o].sum()), of_which_a_third_province_nearest=int((((up16 - bpair) > 1e-3) & third)[o].sum()),
        field_peak_gt_all_province_bound_px=int(((up16 - ball) > 1e-3)[o].sum()),
        field_peak_gt_all_province_bound_with_v15_handover_px=int((((up16 - ball) > 1e-3) & (t15 == 2))[o].sum()),
        precarve_raise_max_m=round(float((zs - zr)[o].max()), 1), final_raise_max_m=round(float((z - zr)[o].max()), 1),
        precarve_le_field_peak_share=round(float((zs[o] <= up16[o] + 1e-3).mean()), 4), final_le_field_peak_share=round(float((z[o] <= up16[o] + 1e-3).mean()), 4))
    print(a, b, rep["pairs"][f"{a}+{b}"], flush=True)
# region-wide: the field peak never exceeds the larger of (the all-province bound, v15's own peak target) -- the hand-over
# is a convex blend, never a sum
up15 = F15["upl_peak"][sw].astype(np.float64)
ball_w = np.maximum(np.maximum(peak(mall), tm_all + 1.0), floor_)
lim = np.where(t15 == 2, np.maximum(ball_w, up15), ball_w)
rep["region_cells_field_peak_minus_max(all-province bound, v15 peak)_max_m"] = round(float((up16 - lim)[regc].max()), 4)
rep["region_cells_field_peak_gt_that_px"] = int(((up16 - lim) > 1e-3)[regc].sum())
hand = regc & (t15 == 2) & ((up16 - ball_w) > 1e-3)
rep["v15_handover_cells_above_region_bound"] = dict(px=int(hand.sum()), excess_m_p50_max=[round(float(np.median((up16 - ball_w)[hand])), 1), round(float((up16 - ball_w)[hand].max()), 1)] if hand.any() else None)
print({k: v for k, v in rep.items() if k != "pairs"})
outp.write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("replica check (max |mean target diff| m):", rep["replica_mean_target_max_abs_diff_m"])
