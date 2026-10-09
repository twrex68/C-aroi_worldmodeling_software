"""Patcher (S12, D27 second step, 2026-09-26): l3_mountain_lem_v16 -> v17.

The v16 window test (d27_window_zoom.png, patch at y6949 x3147) showed the residual of the isolated ceiling repair: the
plateau hills are EXCLUDED from the hill rescale (v12: "a multiplicative fit about their low record start dropped their
flanks by up to 2 km"), so the relief the landscape model grows on them during the run (their own uplift over the
clock, ~100-200 m) is never fitted back to the authored hill relief; v14 clamped it flat on the cap, v16 compresses it
into smooth domes under the lifted cap through the class-6 knee -- uncarved in a softer form.

v17, behind --plateau-hill-fit (default OFF = v16 bit-for-bit; needs --plateau-hill-ceiling to have any effect):
after the ordinary hill rescale, every plateau-hill component's grown relief is rescaled about ITS LIFTED BASE (the
5th percentile of its fitted surface, i.e. the plateau it stands on) so that its p99 meets base + the AUTHORED relief
of the stamp (record p99 - record minimum), with HILL_CLIP as for other hills. The knee then rarely engages and the
carved texture survives as texture instead of being compressed. Reported as plateau_hill_fit_v17.
The tile arithmetic and the tile signature are unchanged (v13-v16 tiles resume).
"""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v16.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v16.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v17.py -- v16 with --plateau-hill-fit (D27, second step): the plateau hills\' grown relief is rescaled' + NL
              + 'about their lifted base to the stamp\'s authored relief, as ordinary hills are, so the class-6 knee no longer compresses' + NL
              + 'it into smooth domes under the lifted cap. Default OFF = v16 bit-for-bit. Tile signature unchanged (v13-v16 tiles resume).' + NL + NL
              + 'l3_mountain_lem_v16.py --', 1)

OLD = '    ap.add_argument("--plateau-hill-ceiling", action="store_true", help="v16 (D27): lift the plateau hills\' ceiling with their start, follow the plateau fit, soft knee (off = v14)")' + NL
NEW = OLD + '    ap.add_argument("--plateau-hill-fit", action="store_true", help="v17 (D27): rescale the plateau hills\' grown relief about their lifted base to the authored hill relief (off = v16)")' + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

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
    "    # v17 (D27, second step): the PLATEAU hills are fitted too, about their lifted base (the plateau they stand on: the",
    "    # 5th percentile of the component's fitted surface) to the stamp's AUTHORED relief (record p99 - record minimum); the",
    "    # v12 exclusion stands for the record-start fit above, which would drop their flanks",
    "    phf_rep = None",
    "    if a.plateau_hill_fit and phc_hills is not None:",
    "        lab_ph, n_ph = ndimage.label(phc_hills & dom, np.ones((3, 3), bool))",
    "        phf_scale = []; phf_rel = []",
    "        for i, slp in enumerate(ndimage.find_objects(lab_ph), 1):",
    "            if slp is None:",
    "                continue",
    "            m = lab_ph[slp] == i",
    "            if m.sum() < 5:",
    "                continue",
    "            zi = zz[slp]",
    "            bl = float(np.percentile(zi[m], 5)); ach = float(np.percentile(zi[m], 99))",
    "            rel_rec = float(np.percentile(z_rec[slp][m], 99) - z_rec[slp][m].min())",
    "            if ach - bl > 1.0 and rel_rec > 1.0:",
    "                r = float(np.clip(rel_rec / (ach - bl), HILL_CLIP[0], HILL_CLIP[1]))",
    "                zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)",
    "                phf_scale.append(r); phf_rel.append(rel_rec)",
    "        phf_rep = dict(components=int(n_ph), fitted=len(phf_scale),",
    "                       scale_p10_p50_p90=[round(float(np.percentile(phf_scale, q)), 3) for q in (10, 50, 90)] if phf_scale else None,",
    "                       authored_relief_m_p10_p50_p90=[round(float(np.percentile(phf_rel, q)), 1) for q in (10, 50, 90)] if phf_rel else None)",
    "        print('v17 plateau-hill fit (D27):', phf_rep, flush=True)",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

OLD = "hill_at_cap_share=g_hill_atc, plateau_hill_ceiling_v16=phc_rep, soft_ceiling_v13=knee_rep,"
NEW = "hill_at_cap_share=g_hill_atc, plateau_hill_ceiling_v16=phc_rep, plateau_hill_fit_v17=phf_rep, soft_ceiling_v13=knee_rep,"
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

out = S / "l3_mountain_lem_v17.py"
assert not out.exists(), "v17 exists: never regenerate a driver in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
