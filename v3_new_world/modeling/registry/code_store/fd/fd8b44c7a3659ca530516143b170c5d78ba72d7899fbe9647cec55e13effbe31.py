"""Patcher (S12, D27, 2026-09-26): l3_mountain_lem_v14 -> v16 (v15, the unused "start above target" rule, is skipped).

D27 (audit s6, found at the 2026-09-26 handoff check): hill stamps that touch a transient upland are lifted onto the
plateau -- their Stage D start becomes the local plateau level plus the stamp's authored relief (the v12 block "plateau
HILLS") -- but their CEILING stays the R19 cap of the record (record + 100 m, Stage C), because the ceiling lift after
the raise covers only the upland mask (UM). The guard clamp therefore holds 55% (ET v4) / 51% (LP v5) of all
plateau-hill cells ON the cap: ET 19,109 cells (8.3% of hills), LP 32,564 (6.7%), smooth uncarved patches up to
1,900 px, the record's stamp shape plus 100 m with no carved texture.

v16, behind --plateau-hill-ceiling (default OFF = v14 bit-for-bit, the null path):
 (1) the plateau hills' ceiling is lifted by the same amount as their start (the raise onto the plateau);
 (2) at the upland fit, their ceiling follows the plateau's own fitted height change (efs), as their surface does;
 (3) they take the same soft knee (v13, class 6) as the other hills instead of the guard clamp alone;
 (4) the report gains plateau_hill_ceiling_v16 (cells, lift, the share still on the cap in the final surface).
The tile arithmetic and the tile signature are unchanged: v13/v14 tiles resume (the ceiling enters neither the tile
jobs nor the signature). Authority: R100-7 order of work item 2 ("Fix D27 first as an isolated source repair").
"""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v14.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v14.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v16.py -- v14 with the D27 repair behind --plateau-hill-ceiling: the plateau hills (hill stamps lifted onto a' + NL
              + 'transient upland) take a ceiling lifted with their start, following the plateau fit, and the class-6 soft knee; the v12 code' + NL
              + 'lifted their start but left the R19 cap of the record, so the guard clamp held about half of their cells flat on it' + NL
              + '(ET v4 19,109 cells, LP v5 32,564). Default OFF = v14 bit-for-bit. The tile signature is unchanged (v13/v14 tiles resume).' + NL
              + '(v15, the unused "start above target" rule, is not carried.)' + NL + NL + 'l3_mountain_lem_v14.py --', 1)

# (0) the flag
OLD = '    ap.add_argument("--hard-ceiling", action="store_true", help="v13 null path: clamp at the ceiling (v12; flat summit mesas)")' + NL
NEW = OLD + '    ap.add_argument("--plateau-hill-ceiling", action="store_true", help="v16 (D27): lift the plateau hills\' ceiling with their start, follow the plateau fit, soft knee (off = v14)")' + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# (1) the ceiling lift with the start, in the plateau-HILLS block
OLD = NL.join([
    "            lab_h0, n_h0 = ndimage.label(cls == 6, np.ones((3, 3), bool))",
    "            n_hup = 0",
    "            if n_h0:",
    "                near_h = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)",
    "                th_ = np.zeros(n_h0 + 1, bool); th_[np.unique(lab_h0[near_h & (lab_h0 > 0)])] = True; th_[0] = False",
    "                hm_ = th_[lab_h0] & dom & ~UM",
    "                if hm_.any():",
    "                    hb_ = np.asarray(ndimage.minimum(z_rec, lab_h0, np.arange(n_h0 + 1)), np.float32)",
    "                    zs = np.where(hm_, np.maximum(zs, bgp + np.maximum(z_rec - hb_[lab_h0], 0.0)), zs).astype(np.float32)",
    "                    lm = lm | hm_",
    "                    n_hup = int(th_.sum())",
    "                del near_h",
    ""])
NEW = NL.join([
    "            lab_h0, n_h0 = ndimage.label(cls == 6, np.ones((3, 3), bool))",
    "            n_hup = 0",
    "            if n_h0:",
    "                near_h = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)",
    "                th_ = np.zeros(n_h0 + 1, bool); th_[np.unique(lab_h0[near_h & (lab_h0 > 0)])] = True; th_[0] = False",
    "                hm_ = th_[lab_h0] & dom & ~UM",
    "                if hm_.any():",
    "                    hb_ = np.asarray(ndimage.minimum(z_rec, lab_h0, np.arange(n_h0 + 1)), np.float32)",
    "                    zs_before_ = zs.copy() if a.plateau_hill_ceiling else None",
    "                    zs = np.where(hm_, np.maximum(zs, bgp + np.maximum(z_rec - hb_[lab_h0], 0.0)), zs).astype(np.float32)",
    "                    if a.plateau_hill_ceiling:",
    "                        # v16 (D27): the R19 cap (record + 100 m) rises with the start, by the same amount; the plateau hills",
    "                        # keep their authored headroom above their raised start instead of being clamped onto the old cap",
    "                        phc_lift_ = np.where(hm_ & np.isfinite(ceil), np.maximum(zs.astype(np.float64) - zs_before_.astype(np.float64), 0.0), 0.0)",
    "                        ceil = ceil + phc_lift_",
    "                        phc_hills = hm_.copy()",
    "                        phc_rep = dict(px=int(hm_.sum()), components=int(th_.sum()),",
    "                                       lift_m=dict(p50=round(float(np.median(phc_lift_[hm_])), 1), p90=round(float(np.percentile(phc_lift_[hm_], 90)), 1), max=round(float(phc_lift_[hm_].max()), 1)))",
    "                        del phc_lift_",
    "                    del zs_before_",
    "                    lm = lm | hm_",
    "                    n_hup = int(th_.sum())",
    "                del near_h",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the holders (declared with the other transient-upland locals)
OLD = "    upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None; canyon_rep = None" + NL
NEW = "    upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None; canyon_rep = None" + NL + \
      "    phc_hills = None; phc_rep = None    # v16 (D27): the plateau hills whose ceiling was lifted" + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# (2) the ceiling follows the plateau's fitted height change
OLD = NL.join([
    "                    zz[LM] = zz[LM] + efs[LM]",
    "                    del dzu, eff, ef_, wt_, efs",
    ""])
NEW = NL.join([
    "                    zz[LM] = zz[LM] + efs[LM]",
    "                    if a.plateau_hill_ceiling and phc_hills is not None:",
    "                        # v16 (D27): the plateau hills' ceiling follows the plateau's fitted height change, as their surface just did",
    "                        LMh_ = LM & phc_hills & np.isfinite(ceil)",
    "                        if LMh_.any():",
    "                            ceil[LMh_] = ceil[LMh_] + efs[LMh_].astype(np.float64)",
    "                            phc_rep['fit_follow_m'] = dict(px=int(LMh_.sum()), p50=round(float(np.median(efs[LMh_])), 1), p10=round(float(np.percentile(efs[LMh_], 10)), 1), p90=round(float(np.percentile(efs[LMh_], 90)), 1))",
    "                        del LMh_",
    "                    del dzu, eff, ef_, wt_, efs",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# (3) the soft knee includes the plateau hills (class 6 band) when the flag is on
OLD = NL.join([
    "        for kc, (bmax, bfrac) in CEIL_KNEE.items():",
    "            mk = dom & (cls == kc) & fin_c & nup",
    ""])
NEW = NL.join([
    "        for kc, (bmax, bfrac) in CEIL_KNEE.items():",
    "            mk = dom & (cls == kc) & fin_c & nup",
    "            if kc == 6 and a.plateau_hill_ceiling and phc_hills is not None:",
    "                mk = mk | (dom & phc_hills & fin_c)     # v16 (D27): the plateau hills take the hill knee, not the guard clamp alone",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# (4) the report: the share of plateau-hill cells still on the cap in the final surface
OLD = "    g_hill_atc = round(float((z[hm] >= ceil[hm] - 5.0).mean()), 4) if hm.any() else None" + NL
NEW = OLD + NL.join([
    "    if phc_rep is not None and phc_hills is not None:",
    "        ph_ = phc_hills & dom & np.isfinite(ceil)",
    "        phc_rep['final'] = dict(px=int(ph_.sum()), on_cap_0p5m=int((z[ph_] >= ceil[ph_].astype(np.float32) - 0.5).sum()),",
    "                                within_5m_share=round(float((z[ph_] >= ceil[ph_].astype(np.float32) - 5.0).mean()), 4) if ph_.any() else None)",
    "        print('v16 plateau-hill ceiling (D27):', phc_rep, flush=True)",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "hill_at_cap_share=g_hill_atc, soft_ceiling_v13=knee_rep,"
NEW = "hill_at_cap_share=g_hill_atc, plateau_hill_ceiling_v16=phc_rep, soft_ceiling_v13=knee_rep,"
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

out = S / "l3_mountain_lem_v16.py"
assert not out.exists(), "v16 exists: never regenerate a driver in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
