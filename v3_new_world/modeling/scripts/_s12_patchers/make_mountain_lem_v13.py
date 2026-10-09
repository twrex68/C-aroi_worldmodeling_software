"""Patcher (S12, the critical review of the v2 candidates, 2026-09-26): l3_mountain_lem_v12 -> v13.
 (1) A SOFT CEILING. The per-range envelope fit maps the p99 of the free relief to the range ceiling (the authored
     envelope), and the hard clamp then held the top 1.01% of EVERY range flat at the ceiling: white summit mesas of up
     to ~2,900 cells (ET range 5 at 5,393 m; ET-R06 zoom). The R19 hill cap did the same to 9.2% of hill cells. Cells
     within a band of their ceiling now approach it on a tanh knee (ranges and R91 margins: band min(600 m, 15% of the
     headroom); hills: min(60 m, 50%)): summits stay pointed, the ceiling is never exceeded (the hard clamp stays as the
     guard), and the p99 of a range sits ~0.24 band below the ceiling (about 3% of the envelope, inside R23's +-3%).
     Uplands keep their own knee; lones keep their exact summit rule. Null path: --hard-ceiling (= v12). Post-tile.
 (2) THE INNER GORGE of the R99 canyon plateaus (defect D18): after the fit and the strata benches each canyon trunk is
     cut into a gorge (floor on the trunk profile, half-width 4.4 km per km of depth clipped 3-10 km, a stepped
     monotone wall to the local rim; only lowers, only plateau cells). Null path: --no-gorge. Post-tile.
 (3) FAMILY ROUGHNESS v2 (--family-rough-v 2): the ET-R07 window tests (2026-09-26, scratch r07_tests) showed that
     v12's +-30% uplift variation at 12 km broke the comb but crumpled the ranges into many small independent basins
     (no trunk valleys; coherence 0.40 against the Earth ranges' 0.27-0.37); the start relief alone kept the valley
     hierarchy and dissected the tributaries (0.38). v2 keeps the seeded start relief, drops the uplift variation, and
     (per the tests) adds lithologic variation of erodibility. The tile signature carries '|fr:2', so v2 tiles never
     reuse v1 checkpoints; --family-rough-v 1 is v12 exactly (the same signature: v12 tiles resume).
The tile arithmetic is otherwise unchanged."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v12.py").read_text(encoding="utf-8")
gorge = (Path(__file__).resolve().parent / "blocks" / "lem_v13_gorge.txt").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v12.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v13.py -- v12 with a SOFT CEILING (no flat summit mesas; --hard-ceiling = v12), the R99 INNER' + NL
              + 'GORGE of the canyon plateaus (--no-gorge = v12), and FAMILY ROUGHNESS v2 (--family-rough-v 2: start relief and' + NL
              + 'lithologic variation, no uplift variation; v1 = v12).' + NL + NL + 'l3_mountain_lem_v12.py --', 1)
R = []
R.append(("HILL_CLIP = (0.002, 5.0)",
          "CEIL_KNEE = {4: (600.0, 0.15), 11: (600.0, 0.15), 6: (60.0, 0.5)}   # v13: soft ceiling by class: (band max m, band share of the headroom)" + NL
          + "GORGE_KW, GORGE_W = 4.4, (3.0, 10.0)      # v13: gorge half-width km per km of depth (Grand Canyon ~16 km rim to rim at 1.8 km); clip km" + NL
          + "GORGE_KNOTS = ((0.0, 0.0), (0.10, 0.26), (0.40, 0.34), (0.52, 0.60), (0.72, 0.70), (0.84, 0.92), (1.0, 1.0))   # v13: wall profile (distance share, height share): inner gorge, platform, cliff, slope, cliff, rim" + NL
          + "FAM_ROUGH2 = {3: (40.0, 0.0, KNOISE3), 5: (30.0, 0.0, 0.0), 18: (30.0, 0.0, 0.0)}   # v13: family roughness v2 (start m, uplift var, erodibility var)" + NL
          + "HILL_CLIP = (0.002, 5.0)"))
R.append(('    ap.add_argument("--family-carve", nargs="*", default=[], help="CODE:ACC:DMULT[:KMULT]")' + NL,
          '    ap.add_argument("--family-carve", nargs="*", default=[], help="CODE:ACC:DMULT[:KMULT]")' + NL
          + '    ap.add_argument("--hard-ceiling", action="store_true", help="v13 null path: clamp at the ceiling (v12; flat summit mesas)")' + NL
          + '    ap.add_argument("--no-gorge", action="store_true", help="v13 null path: no inner gorge on the canyon trunks (v12)")' + NL
          + '    ap.add_argument("--family-rough-v", type=int, default=1, choices=(1, 2), help="v13: family roughness version (1 = v12; 2 = no uplift variation, lithologic variation)")' + NL))
# (3) family roughness v2
R.append(("        for fcode, (amp_m, uvar) in FAM_ROUGH.items():" + NL,
          "        nzk = None" + NL
          + "        for fcode, spec_fr in (FAM_ROUGH if a.family_rough_v == 1 else FAM_ROUGH2).items():" + NL
          + "            amp_m, uvar = spec_fr[0], spec_fr[1]; kvar = spec_fr[2] if len(spec_fr) > 2 else 0.0" + NL))
R.append(("            u[mf] = u[mf] * np.clip(1.0 + uvar * nzr[0][mf], 0.3, 2.0)" + NL
          + "            fam_rough_rep[int(fcode)] = dict(px=int(mf.sum()), start_amp_m=amp_m, uplift_var=uvar)" + NL,
          "            if uvar > 0:" + NL
          + "                u[mf] = u[mf] * np.clip(1.0 + uvar * nzr[0][mf], 0.3, 2.0)" + NL
          + "            if kvar > 0:          # v13: lithologic variation of erodibility (16/8/4 km)" + NL
          + "                if nzk is None:" + NL
          + "                    nzk = np.zeros((H, W), np.float32); wk_ = 0.0" + NL
          + "                    for i_k, sc_k in enumerate((16.0, 8.0, 4.0)):" + NL
          + "                        f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_k / step), slug, 'lem_v13', 'family_k', int(sc_k), octaves=2)[sw].astype(np.float32)" + NL
          + "                        nzk += (0.5 ** i_k) * (f_ - f_.mean()) / max(float(f_.std()), 1e-9); wk_ += 0.25 ** i_k" + NL
          + "                    nzk = np.clip(nzk / np.sqrt(wk_), -2.5, 2.5)" + NL
          + "                km = np.array(km, np.float32)" + NL
          + "                km[mf] = km[mf] * np.exp(kvar * nzk[mf])" + NL
          + "            fam_rough_rep[int(fcode)] = dict(px=int(mf.sum()), start_amp_m=amp_m, uplift_var=uvar, k_var=kvar, version=a.family_rough_v)" + NL))
R.append(("{'|fr:1' if a.family_rough else ''}", "{('|fr:%d' % a.family_rough_v) if a.family_rough else ''}"))
# (2) the inner gorge, after the strata benches
R.append(("                print('v12 canyon plateaus:', canyon_rep, flush=True)" + NL,
          "                print('v12 canyon plateaus:', canyon_rep, flush=True)" + NL + gorge))
# (1) the soft ceiling
KNEE = NL.join([
    "    # v13: a SOFT CEILING. The envelope fit maps the p99 of the free relief to the range ceiling, and the clamp below",
    "    # held the top 1% of every range flat on it (white summit mesas), and ~9% of hill cells flat on the R19 cap. Cells",
    "    # within a band of their ceiling now approach it on a tanh knee; the clamp below only guards.",
    "    knee_rep = None",
    "    if not a.hard_ceiling:",
    "        knee_rep = {}",
    "        fin_c = np.isfinite(ceil)",
    "        nup = ((upl == 0) if upl is not None else np.ones_like(dom)) & ((~upl_tr) if upl_tr is not None else np.ones_like(dom))",
    "        for kc, (bmax, bfrac) in CEIL_KNEE.items():",
    "            mk = dom & (cls == kc) & fin_c & nup",
    "            if not mk.any():",
    "                continue",
    "            c_ = ceil[mk]; v_ = zz[mk]; s_ = zs[mk].astype(np.float64)",
    "            band = np.clip(bfrac * (c_ - s_), 1.0, bmax)",
    "            k0 = c_ - band",
    "            hi = v_ > k0",
    "            zz[mk] = np.where(hi, k0 + band * np.tanh((v_ - k0) / band), v_)",
    "            knee_rep[int(kc)] = dict(px=int(mk.sum()), in_band=int(hi.sum()), band_m_p50=round(float(np.median(band)), 1),",
    "                                     over_before=int((v_ >= c_ - 5.0).sum()))",
    "        print('v13 soft ceiling:', knee_rep, flush=True)",
    "    zz = np.minimum(zz, np.where(np.isfinite(ceil), ceil, np.inf))",
    ""])
R.append(("    zz = np.minimum(zz, np.where(np.isfinite(ceil), ceil, np.inf))" + NL, KNEE))
R.append(("hill_at_cap_share=g_hill_atc, uplands_v10=upl_report, upland_transient_v12=tr_report,",
          "hill_at_cap_share=g_hill_atc, soft_ceiling_v13=knee_rep, uplands_v10=upl_report, upland_transient_v12=tr_report,"))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
import sys
kn = sys.argv[1] if len(sys.argv) > 1 else None
assert kn is not None, "usage: make_mountain_lem_v13.py <KNOISE3> (the family-3 erodibility variation chosen from the R07 tests)"
p = p.replace("KNOISE3", str(float(kn)))
out = S / "l3_mountain_lem_v13.py"
assert not out.exists(), "v13 exists: never regenerate a driver in use (make v14)"
out.write_text(p, encoding="utf-8")
print("wrote", out)
