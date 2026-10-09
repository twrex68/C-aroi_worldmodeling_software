"""Patcher (S12, D28, 2026-09-26): l3_mountain_lem_v20 -> v21. Written by a parallel Opus agent (agent_B2); the integrator
checks it before any tracked use. Two new flags, both OFF by default: both off = v20 bit-for-bit (the tile signature, the
tiles and every fit unchanged; the report gains two entries).

D28 (the first full-sheet Stage D run on a "regions" field, mountain_lem_20260926_v6_ela_tarem): the bound rough-country
regions (upl_type 2, upl_group >= 40000) and their hills sit on a smooth cap -- 39-44 % of the region cells (region hills
50-55 %) within 5 m of the ceiling (= upl_peak), the model's 5-cell relief crushed ~6x (raw p50 666 m, final 104 m, record
57 m in region hills). Cause: the v12 transient pre-raises the type-2 cells toward upl_peak and then uplifts them at
u x UPL_U_FRAC for their 25 Myr clock, adding several hundred metres whatever the region's headroom (ET wants +110-220 m);
the v10 fit meets the MEAN (scale 0.36-0.94) and the tanh knee under the thin peak margin (upl_peak - upl_mean p10/p50/p90
6-11 / 63-84 / 455-500 m) pins the tail flat under upl_peak.

(B1) --upland-u-headroom: before the tiles, the run uplift of every type-2 domain cell (pass-frame cells aside) is
     multiplied by clip((upl_peak - z_rec) / UPL_U_HREF, UPL_U_MIN, 1) (1,000 m, 0.05; the task's 2,000 m was tested:
     see the constants): a region that wants +150 m no longer takes ~1 km of uplift; uplands with >= UPL_U_HREF of
     headroom keep theirs. The tile signature gains
     '|uh21:HREF:UMIN' (its tiles never resume into another run). Report: upland_u_headroom_v21 (per group: the median
     multiplier and headroom).
(B2) --upland-peak-fit: in the v10 group fit, for the type-2 groups only, from the mean fit BEFORE any knee (after the
     knee under upl_peak e <= 1 by construction): per group
     e99 = the p99 of (z - tm) / (tp - tm) over its cells above tm; e99 > 1 scales the above-mean excess (z - tm)+ by
     1 / e99 (the factor spread 15 km, as r_g); the mean is re-met by the two adj passes of v10, their knee capping at
     cap' = tm + UPL_PEAK_K (tp - tm) (1.4; the task's 1.5 was tested) instead of tp; the ceiling of those cells is lifted to max(ceiling, cap') so the final
     clamp does not undo it. Types 1 (fjord), 3 (island), 4 (canyon) keep v20's result bit for bit. Report:
     upland_peak_fit_v21 (per type: the mean rel_err, e99 before / after; per group; and, flags off too, the FINAL
     surface's share within 5 m of the field's upl_peak and of the driver's own ceiling).
Authority: D28 (integrator's task to agent_B2, 2026-09-26); R19 (variance on the local mean), R100-2 / R102-1 (regions).

    python make_mountain_lem_v21.py [--src l3_mountain_lem_v20.py] [--out l3_mountain_lem_v21.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written.)
"""
import argparse
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)


def rep(p, old, new):
    assert p.count(old) == 1, (p.count(old), old[:120])
    return p.replace(old, new)


def build(p):
    HEAD = '"""' + NL + 'l3_mountain_lem_v20.py --'
    p = rep(p, HEAD, '"""' + NL + 'l3_mountain_lem_v21.py -- v20 with (D28) --upland-u-headroom: the type-2 uplands\' run uplift scaled by their headroom' + NL
            + '(upl_peak - record) / UPL_U_HREF, clipped [UPL_U_MIN, 1] (the bound regions no longer take ~1 km of uplift for +150 m of' + NL
            + 'target), and --upland-peak-fit: after the mean fit of each type-2 group, a p99 fit of its above-mean excess to the peak' + NL
            + 'margin, the mean re-met, the knee at upl_mean + UPL_PEAK_K x (upl_peak - upl_mean), the ceiling lifted to it (no' + NL
            + 'smooth cap under upl_peak). Both off = v20 bit-for-bit.' + NL + NL + 'l3_mountain_lem_v20.py --')

    # ---- constants ----------------------------------------------------------------------------------------------------
    OLD = "LONE_CORE_OFF = 1.0                        # v20 (L8): ... or when its modelled summit lies > 1 x r_eq off the stamp core (the tilt)" + NL
    NEW = OLD + NL.join([
        "# v21 (D28): the type-2 uplands (lone clusters, bound rough-country regions)",
        "UPL_U_HREF = 1000.0                        # --upland-u-headroom: the run uplift x clip((upl_peak - record) / 1,000 m, UPL_U_MIN, 1)",
        "                                           #   (agent_B2 windows: the mean-fit scale ~1 -- W1 0.85, W2 1.12; 2,000 m: 1.15, 1.57)",
        "UPL_U_MIN = 0.05                           # ... never below 5% of v20's",
        "UPL_PEAK_K = 1.4                           # --upland-peak-fit: the knee cap (and ceiling) upl_mean + 1.4 x (upl_peak - upl_mean)",
        "                                           #   (agent_B2 windows: e99 after 1.20-1.27; 1.5: 1.27-1.36)",
        "REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only",
        ""])
    p = rep(p, OLD, NEW)

    # ---- flags --------------------------------------------------------------------------------------------------------
    OLD = '    ap.add_argument("--family-rough-v", type=int, default=1, choices=(1, 2), help="v13: family roughness version (1 = v12; 2 = no uplift variation, lithologic variation)")' + NL
    NEW = OLD + NL.join([
        '    ap.add_argument("--upland-u-headroom", action="store_true", help="v21 (D28): scale the type-2 uplands\' run uplift by clip((upl_peak - record) / UPL_U_HREF, UPL_U_MIN, 1) (off = v20)")',
        '    ap.add_argument("--upland-peak-fit", action="store_true", help="v21 (D28): p99 fit of the type-2 groups\' above-mean excess to the peak margin, knee / ceiling at mean + UPL_PEAK_K x margin (off = v20)")',
        ""])
    p = rep(p, OLD, NEW)

    # ---- (B1) the run uplift scaled by the headroom, before the tiles ------------------------------------------------
    OLD = "    lab, tog, tiles = make_tiles(dom, H, W)" + NL
    NEW = NL.join([
        "    # ---- v21 (D28, --upland-u-headroom): the type-2 uplands' RUN UPLIFT scaled by their headroom. The lone-cluster / bound",
        "    # region cells are pre-raised toward upl_peak and then uplifted at u x UPL_U_FRAC over their clock (25 Myr), which adds",
        "    # several hundred metres whatever the headroom (ET's regions want +110-220 m); the mean fit then brings the surface down",
        "    # and the knee pins its tail under the thin peak margin (D28). The uplift x clip((upl_peak - record) / UPL_U_HREF,",
        "    # UPL_U_MIN, 1): the big uplands (>= UPL_U_HREF of headroom) keep theirs; the pass frame keeps its own.",
        "    uhr_rep = None",
        "    if a.upland_u_headroom:",
        "        uhr_rep = dict(enabled=True, href_m=UPL_U_HREF, u_min=UPL_U_MIN, px=0, groups=[])",
        "        if upl is not None:",
        "            mu_ = dom & (upl == 2)",
        "            if ps_rel is not None:",
        "                mu_ &= ~ps_rel & ~ps_crest & ~ps_spur",
        "            if mu_.any():",
        "                hr_ = upeak[mu_].astype(np.float64) - z_rec[mu_].astype(np.float64)",
        "                mult_ = np.clip(hr_ / UPL_U_HREF, UPL_U_MIN, 1.0)",
        "                u = np.array(u, np.float32)",
        "                u[mu_] = (u[mu_].astype(np.float64) * mult_).astype(np.float32)",
        "                g_ = ugrp[mu_]",
        "                for gv_ in np.unique(g_):",
        "                    s_ = g_ == gv_",
        "                    uhr_rep['groups'].append(dict(group=int(gv_), px=int(s_.sum()), headroom_m_p50=round(float(np.median(hr_[s_])), 1),",
        "                                                  mult_p50=round(float(np.median(mult_[s_])), 4),",
        "                                                  mult_p10_p90=[round(float(np.percentile(mult_[s_], q_)), 4) for q_ in (10, 90)]))",
        "                uhr_rep['px'] = int(mu_.sum())",
        "                uhr_rep['mult_p10_p50_p90'] = [round(float(np.percentile(mult_, q_)), 4) for q_ in (10, 50, 90)]",
        "                del hr_, mult_, g_",
        "            del mu_",
        "        print('v21 upland u headroom (D28):', dict(px=uhr_rep['px'], mult_p10_p50_p90=uhr_rep.get('mult_p10_p50_p90'),",
        "                                                   group_mult_p50={r_['group']: r_['mult_p50'] for r_ in uhr_rep['groups']}), flush=True)",
        "    else:",
        "        print('v21 upland u headroom (D28): off', flush=True)",
        ""]) + OLD
    p = rep(p, OLD, NEW)

    # the tile signature (on only): a headroom run's tiles never resume into another run, nor another's into it
    OLD = "    ps_mod = (ps_rel | ps_crest | ps_spur | ps_uzone) if ps_rel is not None else None" + NL
    NEW = NL.join([
        "    if a.upland_u_headroom:",
        "        sig = sig + f'|uh21:{UPL_U_HREF}:{UPL_U_MIN}'     # v21 (D28): the uplift differs, so do the tiles",
        ""]) + OLD
    p = rep(p, OLD, NEW)

    # ---- (B2) the p99 fit of the type-2 groups -------------------------------------------------------------------------
    OLD = "    upl_report = None" + NL
    NEW = OLD + "    upf_rep = None                      # v21 (D28): --upland-peak-fit" + NL
    p = rep(p, OLD, NEW)

    OLD = "            zz[U] = zu2" + NL
    NEW = NL.join([
        "            # ---- v21 (D28, --upland-peak-fit): THE P99 FIT of the type-2 groups (lone clusters, bound regions). v10 meets the",
        "            # group MEAN, the model's dissection stands far above the thin peak margin (tp - tm) and the knee under tp pinned",
        "            # about half of the region cells within 5 m of it (a smooth cap). From the mean fit BEFORE any knee: per group",
        "            # e99 = the p99 of (z - tm) / (tp - tm) over its cells above tm; e99 > 1 scales the above-mean excess by 1 / e99",
        "            # (the factor spread 15 km, as r_g); the mean is re-met by v10's two adj passes, their knee capping at",
        "            # tm + UPL_PEAK_K (tp - tm); the ceiling of those cells is lifted to that cap. Types 1, 3, 4: v20's result.",
        "            if a.upland_peak_fit:",
        "                t2 = tyu == 2",
        "                upf_rep = dict(enabled=True, k=UPL_PEAK_K, px=int(t2.sum()), per_type={}, groups=[])",
        "                if t2.any():",
        "                    zb = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # the mean fit, no knee",
        "                    mg21 = np.maximum(tp - tm, 1e-3)",
        "                    capp = tm + UPL_PEAK_K * (tp - tm)",
        "                    f_g = np.ones(gs_.size); rows21 = {}",
        "                    for j, (s0, c0_) in enumerate(zip(st_, ct_)):",
        "                        idx = order_[s0:s0 + c0_]",
        "                        if tyu[idx[0]] != 2:",
        "                            continue",
        "                        ab_ = idx[zb[idx] > tm[idx]]",
        "                        e99_ = float(np.percentile((zb[ab_] - tm[ab_]) / mg21[ab_], 99)) if ab_.size else 0.0",
        "                        if e99_ > 1.0:",
        "                            f_g[j] = 1.0 / e99_",
        "                        rows21[j] = dict(group=int(gs_[j]), px=int(c0_), e99_before=round(e99_, 3), factor=round(float(f_g[j]), 4),",
        "                                         rel_err_before=round(abs(float(zb[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4))",
        "                    fs21 = spread(f_g)",
        "                    zb = np.where(t2 & (zb > tm), tm + (zb - tm) * fs21, zb)",
        "                    for _ in range(2):",
        "                        adj = np.ones(gs_.size)",
        "                        for j, (s0, c0_) in enumerate(zip(st_, ct_)):",
        "                            idx = order_[s0:s0 + c0_]",
        "                            if tyu[idx[0]] != 2:",
        "                                continue",
        "                            b_ = zsu[idx].mean()",
        "                            adj[j] = np.clip((tm[idx].mean() - b_) / max(zb[idx].mean() - b_, 1.0), 0.5, 2.0)",
        "                        ra = spread(adj)",
        "                        zb = knee(zsu + np.maximum(zb - zsu, 0.0) * ra + np.minimum(zb - zsu, 0.0), zsu, capp)",
        "                    zu2 = np.where(t2, zb, zu2)",
        "                    cU_ = ceil[U]; cU_[t2] = np.maximum(cU_[t2], capp[t2]); ceil[U] = cU_",
        "                    for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island')):",
        "                        er_, ea_ = [], []",
        "                        for j, (s0, c0_) in enumerate(zip(st_, ct_)):",
        "                            idx = order_[s0:s0 + c0_]",
        "                            if tyu[idx[0]] != tcode:",
        "                                continue",
        "                            er_.append(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0))",
        "                            ab_ = idx[zu2[idx] > tm[idx]]",
        "                            ea_.append(float(np.percentile((zu2[ab_] - tm[ab_]) / mg21[ab_], 99)) if ab_.size else 0.0)",
        "                            if j in rows21:",
        "                                rows21[j].update(rel_err_after=round(er_[-1], 4), e99_after=round(ea_[-1], 3),",
        "                                                 within5_field_peak_fit=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4),",
        "                                                 within5_cap_fit=round(float((zu2[idx] >= capp[idx] - 5.0).mean()), 4))",
        "                        if er_:",
        "                            upf_rep['per_type'][tname] = dict(groups=len(er_), rel_err_mean_p50=round(float(np.median(er_)), 4), rel_err_mean_max=round(float(np.max(er_)), 4),",
        "                                                              e99_after_p50=round(float(np.median(ea_)), 3), e99_after_max=round(float(np.max(ea_)), 3))",
        "                    if 'lone_cluster' in upf_rep['per_type'] and rows21:",
        "                        eb_ = [r_['e99_before'] for r_ in rows21.values()]",
        "                        upf_rep['per_type']['lone_cluster'].update(e99_before_p50=round(float(np.median(eb_)), 3), e99_before_max=round(float(np.max(eb_)), 3))",
        "                    upf_rep['groups'] = [rows21[j] for j in sorted(rows21)]",
        "                    del zb, mg21, capp, f_g, fs21",
        OLD.rstrip(NL),
        ""])
    p = rep(p, OLD, NEW)

    # ---- the report: the final-surface measures (flags off too), both entries ---------------------------------------------
    OLD = "    report = dict(producer=Path(__file__).name,"
    NEW = NL.join([
        "    # v21 (D28): the upland measures on the FINAL surface, per type, the bound regions (upl_group >= REGION_G0_V21) and",
        "    # their hill cells: the share within 5 m of the field's upl_peak and of the driver's own ceiling, the pooled mean error",
        "    # against the field's upl_mean (fjords fit to FJ_E_COMP x it), the e99 of (z - upl_mean) / (upl_peak - upl_mean) over",
        "    # the cells above the mean. Read-only: computed with the flags off too (the v20 reading).",
        "    upf_final = None",
        "    if upl is not None and (dom & (upl > 0)).any():",
        "        Uf_ = dom & (upl > 0)",
        "        zf_ = z[Uf_].astype(np.float64); tpf_ = upeak[Uf_].astype(np.float64); tmf_ = umean[Uf_].astype(np.float64)",
        "        cf_ = np.where(np.isfinite(ceil[Uf_]), ceil[Uf_], np.inf); tyf_ = upl[Uf_]; gf_ = ugrp[Uf_]; clf_ = cls[Uf_]",
        "",
        "        def _upf_sh(sel_):",
        "            if not sel_.any():",
        "                return None",
        "            mg_ = np.maximum(tpf_[sel_] - tmf_[sel_], 1e-3); ab_ = zf_[sel_] > tmf_[sel_]",
        "            return dict(px=int(sel_.sum()), within5_field_peak=round(float((zf_[sel_] >= tpf_[sel_] - 5.0).mean()), 4),",
        "                        within5_ceiling=round(float((zf_[sel_] >= cf_[sel_] - 5.0).mean()), 4),",
        "                        mean_rel_err=round(abs(float(zf_[sel_].mean()) - float(tmf_[sel_].mean())) / max(float(tmf_[sel_].mean()), 1.0), 4),",
        "                        e99=round(float(np.percentile(((zf_[sel_] - tmf_[sel_]) / mg_)[ab_], 99)), 3) if ab_.any() else None)",
        "        upf_final = {}",
        "        for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island'), (4, 'canyon')):",
        "            r_ = _upf_sh(tyf_ == tcode)",
        "            if r_ is not None:",
        "                upf_final[tname] = r_",
        "        for nm_, sel_ in (('regions', (tyf_ == 2) & (gf_ >= REGION_G0_V21)), ('region_hills', (tyf_ == 2) & (gf_ >= REGION_G0_V21) & (clf_ == 6))):",
        "            r_ = _upf_sh(sel_)",
        "            if r_ is not None:",
        "                upf_final[nm_] = r_",
        "        upf_final['groups'] = [dict(group=int(gv_), **_upf_sh((tyf_ == 2) & (gf_ == gv_))) for gv_ in np.unique(gf_[tyf_ == 2])]",
        "        del Uf_, zf_, tpf_, tmf_, cf_, tyf_, gf_, clf_",
        "    if upf_rep is None:",
        "        upf_rep = dict(enabled=bool(a.upland_peak_fit))",
        "    upf_rep['final'] = upf_final",
        "    if uhr_rep is None:",
        "        uhr_rep = dict(enabled=False)",
        "    print('v21 upland peak fit (D28):', dict(enabled=upf_rep['enabled'], per_type=upf_rep.get('per_type'),",
        "                                             final={k_: v_ for k_, v_ in (upf_final or {}).items() if k_ != 'groups'}), flush=True)",
        OLD])
    p = rep(p, OLD, NEW)
    OLD = "lone_secondary_tops_lowered=n_sec, gates=g,"
    NEW = "lone_secondary_tops_lowered=n_sec, upland_u_headroom_v21=uhr_rep, upland_peak_fit_v21=upf_rep, gates=g,"
    p = rep(p, OLD, NEW)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(S / "l3_mountain_lem_v20.py"))
    ap.add_argument("--out", default=str(S / "l3_mountain_lem_v21.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    p = build(Path(a.src).read_text(encoding="utf-8"))
    out = Path(a.out)
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == p
        print("identical" if same else "DIFFERS", out)
        raise SystemExit(0 if same else 1)
    assert not out.exists(), f"{out} exists: never regenerate a driver in use"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(p, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
