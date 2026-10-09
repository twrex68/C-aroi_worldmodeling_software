"""Patcher (S12, R96 / R97 / R98 / R99): l3_plains_stage_v2 -> v3.
 R98  --plains-variety: a structured height-variety field on the plains (rolling highs and lows at 60-300 km with
      escarpment steps; amplitude by district; fading to the record at coasts and mountain feet), applied before the
      pre-relief so the dissection carves into it (blocks/plains_v3_variety_canyons.txt).
 R99  --canyons large,medium: seeded canyon systems on northern-third plains: an organic plateau (large 1,800 m r 170 km,
      medium 1,000 m r 85 km) with rim escarpments, a sinuous trunk canyon to the rim, dendritic side canyons, stepped
      (cliff-bench) walls (same block).
      The variety and canyon changes are deliberate height changes: the ADQ-70 soft conservation is taken against
      (Stage E surface + those changes), so it does not undo them.
 R97  --super-rivers N: the dominant L8 rivers become super rivers: floodplain, bluffs, monotone floor, a large
      meandering channel with oxbows and anabranches, a large delta (blocks/plains_v3_super_rivers.txt).
 R96  --cliff-island S / --cliff-mainland S: the cliff pass after the held-cell restore (blocks/plains_v3_cliffs.txt); the
      held-cell bit-exact gate is taken before it and the pass reports its own gate (only raising, record protections
      untouched).
Without the flags v3 reproduces v2."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
B = Path(__file__).resolve().parent / "blocks"
p = (S / "l3_plains_stage_v2.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_plains_stage_v2.py --',
              '"""' + NL + 'l3_plains_stage_v3.py -- v2 + plains variety (R98), canyon systems (R99), super rivers (R97) and the cliff pass (R96).' + NL + NL
              + 'l3_plains_stage_v2.py --', 1)
R = [
    ('    ap.add_argument("--out", required=True)' + NL,
     '    ap.add_argument("--out", required=True)' + NL
     + '    ap.add_argument("--plains-variety", action="store_true")' + NL
     + '    ap.add_argument("--canyons", default="")' + NL
     + '    ap.add_argument("--super-rivers", type=int, default=0)' + NL
     + '    ap.add_argument("--cliff-island", type=float, default=0.0)' + NL
     + '    ap.add_argument("--cliff-mainland", type=float, default=0.0)' + NL),
    ('PRERELIEF_FLOOR_PX = [0]',
     'VARIETY_AMP = {6: 90.0, 7: 40.0, 12: 120.0, 13: 60.0, 15: 12.0, 14: 70.0, 3: 100.0, 16: 120.0, 5: 150.0, 4: 40.0, 9: 60.0}   # R98, m' + NL
     + 'VARIETY_DEFAULT_AMP, VAR_COAST_KM, VAR_FOOT_KM = 80.0, 40.0, 25.0' + NL
     + 'SUPER_STEM_FRAC, SUPER_MIN_KM = 0.05, 800.0   # R97' + NL
     + 'ISL_MAX_KM2, CLIFF_BENCH_KM = 150000.0, 10.0   # R96' + NL
     + 'PRERELIEF_FLOOR_PX = [0]'),
    ('    rep = dict(amplitude_a=A_AMP, plains_B=PLAINS_B)' + NL,
     '    rep = dict(amplitude_a=A_AMP, plains_B=PLAINS_B)' + NL + (B / "plains_v3_variety_canyons.txt").read_text(encoding="utf-8")),
    ('    z, bm_before = conserve_block_means(z, zE, protF, step)' + NL,
     '    z, bm_before = conserve_block_means(z, zE + vfield, protF, step)   # v3: the deliberate R98/R99 changes are kept' + NL),
    ('    z, drec = deltas(z, cls, lake_id, protF, Q, rclass, end_mask, step, dy, dx, *keys)' + NL
     + '    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)' + NL,
     '    z, drec = deltas(z, cls, lake_id, protF, Q, rclass, end_mask, step, dy, dx, *keys)' + NL
     + '    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)' + NL
     + (B / "plains_v3_super_rivers.txt").read_text(encoding="utf-8")),
    ('    z[protF] = zE[protF]' + NL,
     '    z[protF] = zE[protF]' + NL + (B / "plains_v3_cliffs.txt").read_text(encoding="utf-8")),
    ('    g = dict(protected_bitexact=bool(np.array_equal(z[protF], zE[protF])),',
     '    g = dict(protected_bitexact=g_prot_pre,'),
]
for a_, b_ in R:
    assert p.count(a_) == 1, (p.count(a_), a_[:80])
    p = p.replace(a_, b_, 1)
(S / "l3_plains_stage_v3.py").write_text(p, encoding="utf-8"); print("plains v3 written")
