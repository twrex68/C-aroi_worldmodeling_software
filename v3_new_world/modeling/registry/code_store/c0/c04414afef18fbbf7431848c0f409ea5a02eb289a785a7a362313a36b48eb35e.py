"""Patcher (S12, D27 third step, 2026-09-26): l3_mountain_lem_v16 -> v18 (v17 is NOT carried: tested and rejected).

The D27 window tests:
- v14 clamps the plateau hills flat on the record's R19 cap (60.6% of their cells);
- v16 (--plateau-hill-ceiling) lifts the cap with the start, but the relief the landscape model grows on them during
  the run (their own uplift over the clock) is never fitted, so the class-6 knee compresses it into smooth domes under
  the lifted cap (relief p50 88 m against 73 m on ordinary hills; d27_window_zoom_v16on.png);
- v17 (--plateau-hill-fit) rescaled each plateau-hill component about ONE base (the 5th percentile of its surface); a
  component that spans the plateau and the plain took the plain as its base and was dragged below its lifted start on
  the plateau (d27_window_zoom_v17on.png, patch y7083 x3239).

v18, behind --plateau-hill-base-fit (default OFF = v16 bit-for-bit; needs --plateau-hill-ceiling): after the ordinary
hill rescale, each plateau-hill component's grown relief is rescaled about a PER-CELL base -- the smoothed plateau level
the driver computed for the raise (bgp) plus the plateau's fitted height change at the cell (efs) -- so that the
component's p99 relief above that base meets the stamp's AUTHORED relief (record p99 - record minimum), with HILL_CLIP
as for ordinary hills; cells below the base are untouched. This is the ordinary-hill rule (R19: variance on the local
mean) applied on the plateau. Reported as plateau_hill_base_fit_v18. Tile arithmetic and signature unchanged.
"""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v16.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v16.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v18.py -- v16 with --plateau-hill-base-fit (D27, third step): each plateau hill\'s grown relief is rescaled' + NL
              + 'about a per-cell base (the plateau level of the raise plus the plateau fit\'s change) to the stamp\'s authored relief, as' + NL
              + 'ordinary hills are rescaled about their start (R19). v17 (one base per component) is not carried: it dragged components' + NL
              + 'that span plateau and plain below their start. Default OFF = v16 bit-for-bit. Tile signature unchanged.' + NL + NL
              + 'l3_mountain_lem_v16.py --', 1)

OLD = '    ap.add_argument("--plateau-hill-ceiling", action="store_true", help="v16 (D27): lift the plateau hills\' ceiling with their start, follow the plateau fit, soft knee (off = v14)")' + NL
NEW = OLD + '    ap.add_argument("--plateau-hill-base-fit", action="store_true", help="v18 (D27): rescale the plateau hills\' grown relief about their per-cell plateau base to the authored hill relief (off = v16)")' + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# keep the per-cell plateau level of the raise
OLD = "                        phc_hills = hm_.copy()" + NL
NEW = OLD + "                        phc_bgp = np.asarray(bgp, np.float64).copy()      # v18: the per-cell plateau level under the raise" + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "    phc_hills = None; phc_rep = None    # v16 (D27): the plateau hills whose ceiling was lifted" + NL
NEW = OLD + "    phc_bgp = None; phc_efs = None      # v18 (D27): the per-cell base of the plateau hills (raise level + plateau fit change)" + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# keep the plateau fit's change at the plateau-hill cells
OLD = NL.join([
    "                    if a.plateau_hill_ceiling and phc_hills is not None:",
    "                        # v16 (D27): the plateau hills' ceiling follows the plateau's fitted height change, as their surface just did",
    "                        LMh_ = LM & phc_hills & np.isfinite(ceil)",
    ""])
NEW = NL.join([
    "                    if a.plateau_hill_ceiling and phc_hills is not None:",
    "                        # v16 (D27): the plateau hills' ceiling follows the plateau's fitted height change, as their surface just did",
    "                        LMh_ = LM & phc_hills & np.isfinite(ceil)",
    "                        if a.plateau_hill_base_fit:",
    "                            phc_efs = np.zeros((H, W), np.float64); phc_efs[LM] = efs[LM]     # v18",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the per-cell-base rescale after the ordinary hill rescale
OLD = NL.join([
    "        if ach - bl > 1.0 and tgt > bl:",
    "            r = float(np.clip((tgt - bl) / (ach - bl), HILL_CLIP[0], HILL_CLIP[1]))",
    "            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)",
    "            hill_scale.append(r)",
    ""])
NEW = NL.join([
    "        if ach - bl > 1.0 and tgt > bl:",
    "            r = float(np.clip((tgt - bl) / (ach - bl), HILL_CLIP[0], HILL_CLIP[1]))",
    "            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)",
    "            hill_scale.append(r)",
    "    # v18 (D27, third step): the PLATEAU hills are rescaled about a PER-CELL base -- the plateau level of the raise (bgp)",
    "    # plus the plateau fit's change (efs) -- so that each component's p99 relief above the base meets the stamp's authored",
    "    # relief (record p99 - record minimum); cells below the base are untouched (the ordinary-hill rule on the plateau)",
    "    phb_rep = None",
    "    if a.plateau_hill_ceiling and a.plateau_hill_base_fit and phc_hills is not None and phc_bgp is not None:",
    "        base_ = phc_bgp + (phc_efs if phc_efs is not None else 0.0)",
    "        lab_ph, n_ph = ndimage.label(phc_hills & dom, np.ones((3, 3), bool))",
    "        phb_scale = []; phb_rel = []; phb_grown = []",
    "        for i, slp in enumerate(ndimage.find_objects(lab_ph), 1):",
    "            if slp is None:",
    "                continue",
    "            m = lab_ph[slp] == i",
    "            if m.sum() < 5:",
    "                continue",
    "            zi = zz[slp]; bi = base_[slp]",
    "            grown = float(np.percentile((zi - bi)[m], 99))",
    "            rel_rec = float(np.percentile(z_rec[slp][m], 99) - z_rec[slp][m].min())",
    "            if grown > 1.0 and rel_rec > 1.0:",
    "                r = float(np.clip(rel_rec / grown, HILL_CLIP[0], HILL_CLIP[1]))",
    "                zi[m] = np.where(zi[m] > bi[m], bi[m] + (zi[m] - bi[m]) * r, zi[m])",
    "                phb_scale.append(r); phb_rel.append(rel_rec); phb_grown.append(grown)",
    "        phb_rep = dict(components=int(n_ph), fitted=len(phb_scale),",
    "                       scale_p10_p50_p90=[round(float(np.percentile(phb_scale, q)), 3) for q in (10, 50, 90)] if phb_scale else None,",
    "                       grown_relief_m_p10_p50_p90=[round(float(np.percentile(phb_grown, q)), 1) for q in (10, 50, 90)] if phb_grown else None,",
    "                       authored_relief_m_p10_p50_p90=[round(float(np.percentile(phb_rel, q)), 1) for q in (10, 50, 90)] if phb_rel else None)",
    "        print('v18 plateau-hill base fit (D27):', phb_rep, flush=True)",
    "        del base_",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

OLD = "hill_at_cap_share=g_hill_atc, plateau_hill_ceiling_v16=phc_rep, soft_ceiling_v13=knee_rep,"
NEW = "hill_at_cap_share=g_hill_atc, plateau_hill_ceiling_v16=phc_rep, plateau_hill_base_fit_v18=phb_rep, soft_ceiling_v13=knee_rep,"
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

out = S / "l3_mountain_lem_v18.py"
assert not out.exists(), "v18 exists: never regenerate a driver in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
