"""agent C (S12, 2026-09-26), v2 of measure_window.py: any sheet (--slug, --part, --ref-label, --kmpx); JSON keys keep the
names "v15" (= the reference field's run) and "v16". Measure and plate the Stage C v16 region proof on one window.

    python measure_window.py --v16-field D --v15-field D --v16-lem D --v15-lem D --window y0 x0 h w
        --region ET-1 --pair ET-RC37 ET-RC01 --section row:Y:X0:X1 --section col:X:Y0:Y1 ... --tag NAME

Writes <tag>_measure.json and the plates <tag>_plate_{fields,raise,carved,sections}.png in this folder.
Every number is computed here from the arrays; the reproduced region membership and targets are validated against the
v16 field before they are used (replication check).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

SC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SC)); sys.path.insert(0, str(SC / "_s12_patchers" / "scratch_2026-09-25")); sys.path.insert(0, str(SC / "_s12_patchers" / "scratch_2026-09-26"))
import c1_rough_provinces_v1 as RP  # noqa: E402
import c1_rough_regions_v1 as RR  # noqa: E402
import cearoi_erosion_v6 as E5  # noqa: E402
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402
import cearoi_noise_v1 as NZ  # noqa: E402
import cearoi_sheet_geom_v2 as SG  # noqa: E402
from render_phys import phys, tint_shade  # noqa: E402
import texture_coherence_probe as TCP  # noqa: E402

AC = Path(__file__).resolve().parent
RF = SC.parent / "intermediates/rf1"
slug = "ela_tarem"
PART = "partition_20260925_v17e_ela_tarem"
REF = "v15"
LC_REACH_KM = 60.0
KMPX = 1.6


def font(sz):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def pct(a, q=(10, 50, 90)):
    a = np.asarray(a)
    return [round(float(v), 1) for v in np.percentile(a, q)] if a.size else None


def ramp(v, lo, hi):
    t = np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1)
    k = [(0.0, (48, 18, 59)), (0.2, (70, 100, 220)), (0.4, (40, 180, 200)), (0.6, (120, 220, 90)), (0.8, (250, 190, 40)), (1.0, (180, 20, 10))]
    xs = [a for a, _ in k]
    out = np.stack([np.interp(t, xs, [c[i] for _, c in k]) for i in range(3)], -1)
    return out.astype(np.uint8)


def rows_geom(y0, x0, H, W):
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    lat = c0 + cy * (np.arange(H) + y0) + cx * (x0 + W / 2.0)
    g = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat[:, None])
    sy = np.hypot(np.asarray(g["gyy"], np.float64), np.asarray(g["gxy"], np.float64))[:, 0]
    sx = np.hypot(np.asarray(g["gyx"], np.float64), np.asarray(g["gxx"], np.float64))[:, 0]
    return sy, sx


def grad_mkm(z, sy, sx):
    gy = np.gradient(z.astype(np.float64), axis=0) / sy[:, None]
    gx = np.gradient(z.astype(np.float64), axis=1) / sx[:, None]
    return np.hypot(gy, gx)          # m per km


def unit_noise_full(H, W, px, scale_km, *keys, octaves=3):
    f_ = NZ.value_noise((H, W), max(2.0, scale_km / px), slug, "uplift_field_v9", *keys, octaves=octaves).astype(np.float32)
    return np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v16-field", required=True); ap.add_argument("--v15-field", required=True)
    ap.add_argument("--v16-lem", required=True); ap.add_argument("--v15-lem", required=True)
    ap.add_argument("--window", nargs=4, type=int, required=True)
    ap.add_argument("--bindings", default=str(AC / "rough_region_bindings_et_v1.json"))
    ap.add_argument("--region", required=True); ap.add_argument("--pair", nargs=2, required=True)
    ap.add_argument("--section", action="append", default=[])
    ap.add_argument("--tag", required=True)
    ap.add_argument("--slug", default="ela_tarem"); ap.add_argument("--part", default="partition_20260925_v17e_ela_tarem"); ap.add_argument("--ref-label", default="v15")
    ap.add_argument("--kmpx", type=float, default=1.6)
    ap.add_argument("--edge-km", type=float, default=40.0)
    a = ap.parse_args()
    global slug, PART, REF, KMPX
    slug, PART, REF, KMPX = a.slug, a.part, a.ref_label, a.kmpx
    y0, x0, h, w = a.window
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    rep = dict(slug=slug, reference_label=REF, window=[y0, x0, h, w], v16_field=a.v16_field, v15_field=a.v15_field, v16_lem=a.v16_lem, v15_lem=a.v15_lem, region=a.region, pair=a.pair)
    Pp = np.load(RF / PART / f"{slug}_partition.npz"); cls_f = Pp["cls"]; lake_f = Pp["lake_id"] > 0
    H, W = cls_f.shape
    zr_f = np.load(RF / PART / f"{slug}_elev_feathered.npy").astype(np.float32)
    F16 = np.load(Path(a.v16_field) / f"{slug}_uplift_field.npz"); F15 = np.load(Path(a.v15_field) / f"{slug}_uplift_field.npz")
    cls = cls_f[sw]; zr = zr_f[sw].astype(np.float64)
    water = np.isin(cls, (0, 1, 2, 3)) | lake_f[sw]
    rm = F16["region_m"][sw]; rid = F16["region_id"][sw]
    t16, g16f = F16["upl_type"][sw], F16["upl_group"][sw]
    t15 = F15["upl_type"][sw]
    um16, up16 = F16["upl_mean"][sw].astype(np.float64), F16["upl_peak"][sw].astype(np.float64)
    runs = {}
    for k, d in (("v15", a.v15_lem), ("v16", a.v16_lem)):
        d = Path(d)
        runs[k] = dict(z=np.load(d / f"{slug}_lem.npy").astype(np.float64), zs=np.load(d / f"{slug}_lem_start.npy").astype(np.float64),
                       dom=np.load(d / f"{slug}_lem_domain.npy"), rep=json.loads((d / "report.json").read_text(encoding="utf-8")))
    sy, sx = rows_geom(y0, x0, h, w)
    cellkm2 = np.repeat((sy * sx)[:, None], w, axis=1)   # per-row cell area (km2)
    # ---- (0) replication of the region membership and targets (validation of this script against the v16 field)
    RB = RR.load_bindings(a.bindings, slug)
    reg = next(r for r in RB["regions"] if r["id"] == a.region)
    ri = [r["id"] for r in RB["regions"]].index(a.region) + 1
    PV = RP.recompute(slug)
    water_f = np.isin(cls_f, (0, 1, 2, 3)) | lake_f
    Rv = RR.membership(slug, PV, reg, water_f, lake_f, RB["kinds"], return_parts=True)
    (by0, by1, bx0, bx1), m_full, m_per = Rv["bbox"], Rv["m"], Rv["parts"]
    # full-sheet replica of the envelope and the lobe noise (v16 block), for the region-only targets
    dy, dx = SG.sheet_geom(slug).mean_step_km(); px = 0.5 * (dy + dx)
    lone_c = cls_f == 5; hill_c = cls_f == 6
    lab_l, n_l = ndimage.label(lone_c, np.ones((3, 3), bool))
    ltop = ndimage.maximum(zr_f, lab_l, np.arange(n_l + 1)).astype(np.float32)
    lab_h, n_h = ndimage.label(hill_c, np.ones((3, 3), bool))
    htop = ndimage.maximum(zr_f, lab_h, np.arange(n_h + 1)).astype(np.float32)
    top = np.where(lone_c, ltop[lab_l], np.where(hill_c, htop[lab_h], 0.0)).astype(np.float32)
    rpx = max(3, int(round(LC_REACH_KM / px)) | 1)
    env = ndimage.gaussian_filter(ndimage.maximum_filter(top, size=rpx), 20.0 / px).astype(np.float32)
    env = np.maximum(env, zr_f)
    env_sig = json.loads((Path(a.v16_field) / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["uplands_v9"]["regions_v16"]["env_sigma_km"]
    if env_sig > 0:
        supp = F16["region_m"] > RR.M_MIN
        num = ndimage.gaussian_filter(np.where(supp, env, 0.0).astype(np.float32), env_sig / px)
        den = ndimage.gaussian_filter(supp.astype(np.float32), env_sig / px)
        env = np.where(supp & (den > 1e-3), np.maximum(env, num / np.maximum(den, 1e-3)), env).astype(np.float32)
        del num, den, supp
    rel = np.maximum(env - zr_f, 0.0)
    g = np.clip(1.0 + 0.2 * unit_noise_full(H, W, px, 60.0, "region_lobes"), 0.5, 1.5)
    del top, env
    # region-only targets in the region bbox, from the region's own membership and per province
    fm = np.zeros((by1 - by0, bx1 - bx0), np.float32); fp = np.zeros_like(fm)
    fm[:] = Rv["fm"]; fp[:] = Rv["fp"]; tf = Rv["tf"]
    zb = zr_f[by0:by1, bx0:bx1]; relb = rel[by0:by1, bx0:bx1]; gb = g[by0:by1, bx0:bx1]
    tm_reg = zb + Rv["m"] * fm * relb * gb * tf
    rm_f = F16["region_m"][by0:by1, bx0:bx1]; rid_f = F16["region_id"][by0:by1, bx0:bx1]
    ut_f = F16["upl_type"][by0:by1, bx0:bx1]; ug_f = F16["upl_group"][by0:by1, bx0:bx1]
    own = (rid_f == ri) & (ut_f == 2) & (ug_f == 40000 + ri)
    no_hand = own & (F15["upl_type"][by0:by1, bx0:bx1] != 2)
    rep["replica_target_mean_equals_field_where_no_v15_handover"] = bool(np.array_equal(tm_reg.astype(np.float32)[no_hand], F16["upl_mean"][by0:by1, bx0:bx1][no_hand]))
    rep["replica_membership_equals_field_where_region_owns"] = bool(np.array_equal(Rv["m"][rid_f == ri], rm_f[rid_f == ri]))
    # ---- (1) max, not sum: the region membership against its provinces'
    mx_per = np.max(np.stack(list(m_per.values())), axis=0)
    rep["membership_equals_max_over_provinces"] = dict(max_abs_diff=float(np.abs(m_full - mx_per).max()), sum_would_exceed_1_px=int((np.sum(np.stack(list(m_per.values())), axis=0) > 1.0 + 1e-6).sum()))
    # the overlap of the pair (both province memberships > M_MIN), inside the window
    wy0, wy1, wx0, wx1 = y0 - by0, y0 - by0 + h, x0 - bx0, x0 - bx0 + w
    pa, pb = a.pair
    ma = m_per[pa][wy0:wy1, wx0:wx1]; mb = m_per[pb][wy0:wy1, wx0:wx1]
    ovl = (ma > RR.M_MIN) & (mb > RR.M_MIN) & ~water
    fm_w, fp_w = fm[wy0:wy1, wx0:wx1], fp[wy0:wy1, wx0:wx1] * 1.0
    tf_w = tf[wy0:wy1, wx0:wx1].astype(np.float64)
    fm_w = fm_w * tf_w; fp_w = fp_w * tf_w
    rel_w, g_w = rel[sw].astype(np.float64), g[sw].astype(np.float64)
    tpa = zr + np.maximum(ma * fp_w * rel_w * g_w, 30.0 * ma); tpb = zr + np.maximum(mb * fp_w * rel_w * g_w, 30.0 * mb)
    tma = zr + ma * fm_w * rel_w * g_w; tmb = zr + mb * fm_w * rel_w * g_w
    tsum = zr + (ma + mb) * fp_w * rel_w * g_w
    regc = (t16 == 2) & (g16f == 40000 + ri)
    o2 = ovl & regc
    ov = dict(px=int(ovl.sum()), km2=round(float(cellkm2[ovl].sum())), region_cells=int(o2.sum()))
    if o2.any():
        imax = np.maximum(tpa, tpb)
        # v16's peak also never sits below its mean + 1 m or the cell's start + 1 m (l3_uplift_field_v16: the knee's headroom)
        bound = np.maximum(np.maximum(imax, np.maximum(tma, tmb) + 1.0), F16["z_start"][sw].astype(np.float64) + 1.0)
        exc = (up16 - bound)[o2]
        ov.update(field_peak_gt_bound_px=int((exc > 1e-3).sum()), field_peak_minus_bound_max_m=round(float(exc.max()), 4),
                  bound_definition="max(max of the two provinces' own peak targets, their mean target + 1 m, the start + 1 m)")
        # the same bound over ALL the region's provinces (a third province can be the nearest in the pair's overlap)
        mall = np.max(np.stack([mp_[wy0:wy1, wx0:wx1] for mp_ in m_per.values()]), axis=0).astype(np.float64)
        tpall = zr + np.maximum(mall * fp_w * rel_w * g_w, 30.0 * mall); tmall = zr + mall * fm_w * rel_w * g_w
        bound_all = np.maximum(np.maximum(tpall, tmall + 1.0), F16["z_start"][sw].astype(np.float64) + 1.0)
        exa = (up16 - bound_all)[o2]
        third = (np.maximum(ma, mb) < mall - 1e-6) & o2
        ov.update(field_peak_gt_bound_all_provinces_px=int((exa > 1e-3).sum()), field_peak_minus_bound_all_max_m=round(float(exa.max()), 4),
                  overlap_cells_where_a_third_province_is_nearest=int(third.sum()))
        ov.update(field_peak_rise_max_m=round(float((up16 - zr)[o2].max()), 1), max_of_individual_peak_rise_max_m=round(float((imax - zr)[o2].max()), 1),
                  sum_of_individual_peak_rise_max_m=round(float((tsum - zr)[o2].max()), 1),
                  field_peak_le_max_individual_px_share=round(float((up16[o2] <= imax[o2] + 1e-3).mean()), 4),
                  field_peak_gt_max_individual_px=int((up16[o2] > imax[o2] + 1e-3).sum()),
                  field_peak_gt_max_individual_has_v15_handover=int(((up16 > imax + 1e-3) & o2 & (t15 == 2)).sum()),
                  field_mean_le_max_individual_share=round(float((um16[o2] <= np.maximum(tma, tmb)[o2] + 1e-3).mean()), 4))
        for k in ("v15", "v16"):
            r_ = runs[k]
            ov[f"{k}_precarve_raise_max_m"] = round(float((r_["zs"] - zr)[o2].max()), 1)
            ov[f"{k}_final_raise_max_m"] = round(float((r_["z"] - zr)[o2].max()), 1)
            ov[f"{k}_final_raise_p50_m"] = round(float(np.median((r_["z"] - zr)[o2])), 1)
        ov["v16_precarve_le_field_peak_share"] = round(float((runs["v16"]["zs"][o2] <= up16[o2] + 1e-3).mean()), 4)
        ov["v16_final_le_field_peak_share"] = round(float((runs["v16"]["z"][o2] <= up16[o2] + 1e-3).mean()), 4)
    rep["overlap_pair"] = ov
    # ---- (2) raised area in the window
    up15 = t15 == 2; reg16 = (t16 == 2) & (g16f >= 40000)
    up16a = t16 == 2
    rep["raised_area"] = dict(v15_lone_cluster_km2=round(float(cellkm2[up15].sum())), v16_region_cells_km2=round(float(cellkm2[reg16].sum())),
                              v16_all_type2_km2=round(float(cellkm2[up16a].sum())), v16_membership_gt_mmin_land_km2=round(float(cellkm2[(rm > RR.M_MIN) & ~water].sum())),
                              v16_membership_ge_0p5_land_km2=round(float(cellkm2[(rm >= 0.5) & ~water].sum())),
                              v16_new_upland_km2=round(float(cellkm2[reg16 & ~up15].sum())), v15_upland_not_in_v16_km2=round(float(cellkm2[up15 & ~up16a].sum())),
                              window_land_km2=round(float(cellkm2[~water].sum())),
                              by_class_v16_region_px={int(c): int((reg16 & (cls == c)).sum()) for c in (6, 8, 9, 12)})
    # ---- (3) the fringe: rings / walls
    fr = reg16 & (rm > RR.M_MIN) & (rm < 0.99)
    rise_start = {k: runs[k]["zs"] - zr for k in runs}
    tgt_rise = up16 - zr
    gstart = {k: grad_mkm(rise_start[k], sy, sx) for k in runs}
    gtgt = grad_mkm(np.where(t16 == 2, tgt_rise, 0.0), sy, sx)
    fin_s = {k: grad_mkm(ndimage.gaussian_filter(runs[k]["z"] - zr, 3.0), sy, sx) for k in runs}
    TH = (50.0, 100.0)
    fringe = dict(definition="v16 region cells with 0.01 < membership < 0.99", px=int(fr.sum()), km2=round(float(cellkm2[fr].sum())),
                  thresholds_m_per_km=TH, raise_field="pre-carve start minus record (the driver's lem_start - record)")
    if fr.any():
        fringe.update({f"precarve_raise_grad_share_gt_{int(t)}": round(float((gstart['v16'][fr] > t).mean()), 4) for t in TH})
        fringe.update({f"target_peak_rise_grad_share_gt_{int(t)}": round(float((gtgt[fr] > t).mean()), 4) for t in TH})
        fringe.update({f"final_raise_smoothed3px_grad_share_gt_{int(t)}": round(float((fin_s['v16'][fr] > t).mean()), 4) for t in TH})
        fringe["precarve_raise_grad_m_per_km_p50_p90_p99"] = pct(gstart["v16"][fr], (50, 90, 99))
    rep["fringe_v16"] = fringe
    # the same statistic on each run's own upland EDGE BAND (upland cells within edge_km of non-upland land + 10 km outside)
    eb = {}
    for k, upm in (("v15", up15), ("v16", up16a)):
        # the RECEIVING PLAIN: land that is neither upland, mountain stamp, margin nor any Stage D domain cell (held)
        land_non = ~upm & ~water & ~np.isin(cls, (4, 5, 11)) & ~runs[k]["dom"]
        d_in = ndimage.distance_transform_edt(~land_non, sampling=(float(np.mean(sy)), float(np.mean(sx))))
        d_out = ndimage.distance_transform_edt(~upm, sampling=(float(np.mean(sy)), float(np.mean(sx))))
        band = (upm & (d_in <= a.edge_km)) | (land_non & (d_out <= 10.0))
        edge_cells = upm & ndimage.binary_dilation(land_non, np.ones((3, 3), bool))
        e = dict(band_px=int(band.sum()))
        if band.any():
            e.update({f"precarve_raise_grad_share_gt_{int(t)}": round(float((gstart[k][band] > t).mean()), 4) for t in TH})
            e.update({f"final_raise_smoothed3px_grad_share_gt_{int(t)}": round(float((fin_s[k][band] > t).mean()), 4) for t in TH})
        if edge_cells.any():
            e["outer_edge_precarve_raise_m_p50_p90_max"] = pct(rise_start[k][edge_cells], (50, 90, 100))
            e["outer_edge_final_raise_m_p50_p90_max"] = pct((runs[k]["z"] - zr)[edge_cells], (50, 90, 100))
            e["outer_edge_px"] = int(edge_cells.sum())
        eb[k] = e
    rep["edge_band"] = dict(definition=f"upland cells within {a.edge_km} km of the receiving plain (land that is not upland, not a range/lone/margin stamp and held in Stage D), and that plain within 10 km outside; 'outer edge' = upland cells touching the receiving plain (the step a wall would make)", **eb)
    # per fit group in the window: the final mean against the target mean
    grp = {}
    for k, F_ in (("v15", F15), ("v16", F16)):
        t_ = F_["upl_type"][sw]; g_ = F_["upl_group"][sw]; um_ = F_["upl_mean"][sw].astype(np.float64)
        dm_ = runs[k]["dom"]
        for gid in np.unique(g_[(t_ == 2) & dm_]):
            mk = (g_ == gid) & (t_ == 2) & dm_
            grp[f"{k}:{int(gid)}"] = dict(px=int(mk.sum()), target_mean_m=round(float(um_[mk].mean()), 1), final_mean_m=round(float(runs[k]["z"][mk].mean()), 1),
                                          record_mean_m=round(float(zr[mk].mean()), 1), rel_err=round(float(abs(runs[k]["z"][mk].mean() - um_[mk].mean()) / max(um_[mk].mean(), 1.0)), 4))
    rep["fit_groups_in_window"] = grp
    # ---- (4) plain corridors: membership 0 and held in both runs
    held = ~runs["v15"]["dom"] & ~runs["v16"]["dom"]
    m0 = (rm == 0.0)
    pc = m0 & held
    dom_m0 = m0 & (runs["v15"]["dom"] | runs["v16"]["dom"])
    rep["membership0"] = dict(held_both_px=int(pc.sum()), held_both_bit_exact=bool(np.array_equal(runs["v15"]["z"][pc], runs["v16"]["z"][pc])),
                              held_both_start_bit_exact=bool(np.array_equal(runs["v15"]["zs"][pc], runs["v16"]["zs"][pc])),
                              in_a_domain_px=int(dom_m0.sum()),
                              in_a_domain_bit_exact_px=int((runs["v15"]["z"][dom_m0] == runs["v16"]["z"][dom_m0]).sum()),
                              in_a_domain_max_abs_diff_m=round(float(np.abs(runs["v15"]["z"] - runs["v16"]["z"])[dom_m0].max()), 2) if dom_m0.any() else None,
                              in_a_domain_by_class={int(c): int((dom_m0 & (cls == c)).sum()) for c in np.unique(cls[dom_m0])} if dom_m0.any() else {},
                              plain_cls12_m0_px=int((m0 & (cls == 12)).sum()),
                              plain_cls12_m0_bit_exact=bool(np.array_equal(runs["v15"]["z"][m0 & (cls == 12) & held], runs["v16"]["z"][m0 & (cls == 12) & held])))
    # ---- (5) texture coherence (the probe's own functions, on each run's window array)
    size = min(h, w) - 20
    site = [("window", y0 + h // 2, x0 + w // 2)]
    tex = {}
    for k in ("v15", "v16"):
        b, s = TCP.build_crops(str(Path(getattr(a, f"{k}_lem")) / f"{slug}_lem.npy"), slug, site, size=size, origin=(y0, x0))
        tex[k] = b["window"]
    tex["etopo_at_build_spacing_km"] = round(s, 3)
    tex["etopo"] = TCP.etopo(s)
    rep["texture_coherence"] = tex
    # ---- (6) the driver reports
    for k in runs:
        R_ = runs[k]["rep"]
        rep[f"driver_{k}"] = dict(gates=R_.get("gates"), all_green=R_.get("all_green"), uplands_v10=R_.get("uplands_v10"), upland_carve=R_.get("upland_carve_v12"),
                                  transient=R_.get("upland_transient_v12"), domain_px=R_.get("domain_px"), tiles=R_.get("tiles"), steps=R_.get("steps"), seconds=R_.get("seconds"))
    # upland relief in the region cells: final minus pre-carve (carving) and 10 km local relief
    for k in runs:
        z = runs[k]["z"]
        n10 = max(3, int(round(10.0 / float(np.mean(sx)))))
        rl = ndimage.maximum_filter(z, n10) - ndimage.minimum_filter(z, n10)
        mk = reg16 if k == "v16" else up15
        rep.setdefault("upland_stats", {})[k] = dict(cells=int(mk.sum()), final_mean_m=round(float(z[mk].mean()), 1), record_mean_m=round(float(zr[mk].mean()), 1),
                                                     final_raise_p10_50_90=pct((z - zr)[mk]), relief10km_p10_50_90=pct(rl[mk]),
                                                     carved_m_p50_p90=pct(np.maximum(runs[k]["zs"] - z, 0.0)[mk], (50, 90)))
        rep["upland_stats"][k + "_on_v16_region_cells"] = dict(final_raise_p10_50_90=pct((z - zr)[reg16]), relief10km_p10_50_90=pct(rl[reg16]))
    (AC / f"{a.tag}_measure.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k not in ("texture_coherence",)}, indent=1)[:6000])
    print(json.dumps(rep["texture_coherence"], indent=0)[:2500])
    # ---------------- plates ----------------
    f14, f18 = font(14), font(18)

    def P(arr_rgb_or_z, is_rgb=False):
        return arr_rgb_or_z

    def to_phys_rgb(rgb):
        chans = []
        for c in range(3):
            zp, wp, inside = phys(rgb[..., c].astype(np.float64), water, slug, y0, x0, KMPX)
            chans.append(zp)
        im = np.clip(np.stack(chans, -1), 0, 255).astype(np.uint8)
        im[~inside] = (230, 230, 230)
        return im

    def to_phys_tint(z):
        zp, wp, inside = phys(z, water, slug, y0, x0, KMPX)
        im = tint_shade(zp, wp, KMPX); im[~inside] = (230, 230, 230)
        return im

    # membership plate
    mrgb = ramp(rm.astype(np.float64), 0.0, 1.0); mrgb[water] = (120, 160, 205)
    cores = PV["core"][sw]
    core_edge = cores & ~ndimage.binary_erosion(cores)
    mrgb[core_edge] = (255, 255, 255)
    bnd = (rid != np.roll(rid, 1, 0)) | (rid != np.roll(rid, 1, 1))
    mrgb[bnd & (rm > RR.M_MIN)] = (0, 0, 0)
    urgb = np.full((h, w, 3), 240, np.uint8)
    urgb[up15 & ~reg16] = (120, 150, 230); urgb[reg16 & ~up15] = (240, 150, 60); urgb[reg16 & up15] = (150, 90, 150)
    urgb[np.isin(cls, (4,))] = (90, 90, 90); urgb[cls == 5] = (140, 80, 50); urgb[water] = (120, 160, 205)
    trgb = ramp(np.where(t16 == 2, up16 - zr, 0.0), 0, 2500); trgb[water] = (120, 160, 205)
    t15rgb = ramp(np.where(t15 == 2, F15["upl_peak"][sw].astype(np.float64) - zr, 0.0), 0, 2500); t15rgb[water] = (120, 160, 205)
    panels = [("v16 membership (0 purple .. 1 red); cores white, region boundary black", to_phys_rgb(mrgb)),
              (f"uplands: {REF} only blue, v16 only orange, both purple; lones brown", to_phys_rgb(urgb)),
              (f"{REF} target peak rise (upl_peak - record), 0..2500 m", to_phys_rgb(t15rgb)),
              ("v16 target peak rise (upl_peak - record), 0..2500 m", to_phys_rgb(trgb))]

    def save_panels(panels, fn, title, secs=None):
        Wp, Hp = panels[0][1].shape[1], panels[0][1].shape[0]
        ncol = 2 if len(panels) == 4 else len(panels)
        nrow = (len(panels) + ncol - 1) // ncol
        cv = Image.new("RGB", (ncol * (Wp + 10) + 10, nrow * (Hp + 30) + 50), (250, 250, 250)); dr = ImageDraw.Draw(cv)
        dr.text((10, 8), title, font=f18, fill=(0, 0, 0))
        for i, (lab_, im) in enumerate(panels):
            r_, c_ = divmod(i, ncol); X, Y = 10 + c_ * (Wp + 10), 50 + r_ * (Hp + 30)
            pim = Image.fromarray(im)
            if secs:
                d2 = ImageDraw.Draw(pim)
                for (kind, v, lo, hi, nm) in secs:
                    pts = [(yy, v) for yy in (lo, hi)] if kind == "col" else [(v, xx) for xx in (lo, hi)]
                    ppts = []
                    for (yy, xx) in pts:
                        zy, zx = phys_pt(yy - y0, xx - x0)
                        ppts.append((zx, zy))
                    d2.line(ppts, fill=(0, 0, 0), width=2); d2.text((ppts[0][0] + 3, ppts[0][1] + 3), nm, font=f14, fill=(0, 0, 0))
            cv.paste(pim, (X, Y + 20)); dr.text((X, Y), lab_, font=f14, fill=(0, 0, 0))
        cv.save(fn)

    # native -> physical plate coordinates (the phys() mapping)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    syv = float(np.median(sy)); sxmax = float(sx.max())
    Wo = int(w * sxmax / KMPX)

    def phys_pt(yy, xx):
        yo = (yy + 0.5) * syv / KMPX - 0.5
        sxr = float(np.interp(yy, np.arange(h), sx))
        xo = (xx - w / 2.0 + 0.5) * sxr / KMPX + Wo / 2.0 - 0.5
        return yo, xo
    secs = []
    for s_ in a.section:
        kind, v, lo, hi = s_.split(":")
        secs.append((kind, int(v), int(lo), int(hi), f"{kind[0].upper()}{v}"))
    save_panels(panels, AC / f"{a.tag}_plate_fields.png", f"{slug} window {y0},{x0} {h}x{w} (native), physical {KMPX} km/px: Stage C {REF} vs v16 ({a.region} and neighbours)", secs)
    rmax = 2500.0
    save_panels([(f"{REF} pre-carve raise (driver start - record), 0..2500 m", to_phys_rgb(ramp(np.where(water, 0, rise_start['v15']), 0, rmax))),
                 ("v16 pre-carve raise (driver start - record), 0..2500 m", to_phys_rgb(ramp(np.where(water, 0, rise_start['v16']), 0, rmax)))],
                AC / f"{a.tag}_plate_raise.png", f"the pre-carve raise of the transient uplands (driver v18 lem_start - record): {REF} | v16", secs)
    save_panels([(f"{REF} field -> driver v18 (carved, final)", to_phys_tint(runs["v15"]["z"])), ("v16 field -> driver v18 (carved, final)", to_phys_tint(runs["v16"]["z"]))],
                AC / f"{a.tag}_plate_carved.png", f"carved result, same window, same driver v18 arguments (chain P3 / Q4 Stage D + --workers 2 --window): {REF} | v16", secs)
    # cross-sections
    Wc, Hc = 1400, 330
    cv = Image.new("RGB", (Wc, (Hc + 20) * len(secs) + 40), (255, 255, 255)); dr = ImageDraw.Draw(cv)
    dr.text((10, 8), f"cross-sections: record grey, {REF} final blue, v16 pre-carve start orange, v16 final red, v16 target peak dotted red; membership green (right axis 0..1)", font=f14, fill=(0, 0, 0))
    secrep = {}
    for i, (kind, v, lo, hi, nm) in enumerate(secs):
        if kind == "row":
            yy = v - y0; xs_ = np.arange(lo - x0, hi - x0); ys_ = np.full(xs_.shape, yy)
            dist = np.concatenate([[0.0], np.cumsum(np.full(xs_.size - 1, sx[yy]))])
        else:
            xx = v - x0; ys_ = np.arange(lo - y0, hi - y0); xs_ = np.full(ys_.shape, xx)
            dist = np.concatenate([[0.0], np.cumsum(sy[ys_[:-1]])])
        prof = dict(rec=zr[ys_, xs_], v15=runs["v15"]["z"][ys_, xs_], s16=runs["v16"]["zs"][ys_, xs_], v16=runs["v16"]["z"][ys_, xs_],
                    tp=np.where(t16[ys_, xs_] == 2, up16[ys_, xs_], np.nan), m=rm[ys_, xs_].astype(np.float64), wat=water[ys_, xs_])
        top_ = max(np.nanmax(prof["v16"]), np.nanmax(prof["v15"]), np.nanmax(prof["rec"]), np.nanmax(np.nan_to_num(prof["tp"], nan=0))) + 100   # v2: the record too (LP ranges carve below it)
        bot_ = min(prof["rec"].min(), 0)
        Y0 = 40 + i * (Hc + 20); L_, R_, T_, B_ = 60, Wc - 60, Y0 + 20, Y0 + Hc - 20
        dr.rectangle([L_, T_, R_, B_], outline=(0, 0, 0))
        dr.text((L_, Y0 + 2), f"{nm}: {kind} {v}, {lo}..{hi} native ({dist[-1]:.0f} km); z {bot_:.0f}..{top_:.0f} m", font=f14, fill=(0, 0, 0))

        def pts(arr, scale=None):
            X_ = L_ + (dist / max(dist[-1], 1)) * (R_ - L_)
            if scale is None:
                Y_ = B_ - (arr - bot_) / max(top_ - bot_, 1) * (B_ - T_)
            else:
                Y_ = B_ - arr * (B_ - T_)
            return X_, Y_
        for key, col, wd in (("rec", (150, 150, 150), 1), ("v15", (40, 80, 220), 2), ("s16", (250, 150, 30), 1), ("v16", (210, 30, 30), 2)):
            X_, Y_ = pts(prof[key]); dr.line(list(zip(X_.tolist(), Y_.tolist())), fill=col, width=wd)
        X_, Y_ = pts(prof["tp"])
        for j in range(0, X_.size, 3):
            if np.isfinite(Y_[j]):
                dr.point((float(X_[j]), float(Y_[j])), fill=(210, 30, 30))
        X_, Y_ = pts(prof["m"], scale=1)
        dr.line(list(zip(X_.tolist(), Y_.tolist())), fill=(30, 160, 60), width=1)
        for j in np.nonzero(prof["wat"])[0]:
            dr.line([(float(X_[j]), B_ - 4), (float(X_[j]), B_)], fill=(80, 120, 220))
        secrep[nm] = dict(kind=kind, at=v, span=[lo, hi], length_km=round(float(dist[-1]), 1),
                          max_rise_v16_final_m=round(float(np.max(prof["v16"] - prof["rec"])), 1), max_rise_v15_final_m=round(float(np.max(prof["v15"] - prof["rec"])), 1),
                          membership_min_max=[round(float(prof["m"].min()), 3), round(float(prof["m"].max()), 3)])
    cv.save(AC / f"{a.tag}_plate_sections.png")
    rep["sections"] = secrep
    (AC / f"{a.tag}_measure.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("sections", json.dumps(secrep))
    print("PLATES_OK")


if __name__ == "__main__":
    main()
