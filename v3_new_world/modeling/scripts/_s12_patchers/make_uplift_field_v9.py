"""Patcher (S12, R94 / R95 / R98): l3_uplift_field_v8 -> v9, the UPLAND REGIONS.
 R94  fjord coasts: --fjord-regions <c1_fjord_regions dir>: the ruled mean / peak profile along each region's long axis
      (average 2,000 / heights 2,500 m at the centre, 1,500 / 2,000 m a third of the way out, 700 / 1,000 m at the ends;
      monotone cubic between), the Norway coastal ramp (ETOPO 2022 medians by distance to water), the inland taper, stamp
      massifs; lones in fjord regions keep one summit at max(record summit, the local fjord height).
 R95  lone clusters: --lone-uplands: an organic membership field around groups of >= 2 lones or a lone within 80 km of a
      range; upland mean 25% / peak 45% of the way from the plain base to the local lone summits; lones stay the high points.
 R98  islands: --island-uplands: every land body under 150,000 km2 except the main continent draws a seeded character
      (flat ~10% / rolling ~35% / hilly ~35% / rugged ~20%) with its peak capped at 55 sqrt(area km2) m and under 0.6x any
      drawn stamp on it.
The block (blocks/uplift_v9_uplands.txt) is inserted before the output is written; the new fields (upl_type, upl_group,
upl_mean, upl_peak, lone_target) are saved; upland cells join the Stage D domain (lem_extra)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_uplift_field_v8.py").read_text(encoding="utf-8")
block = (Path(__file__).resolve().parent / "blocks" / "uplift_v9_uplands.txt").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_uplift_field_v8.py --',
              '"""' + NL + 'l3_uplift_field_v9.py -- v8 + the UPLAND REGIONS: fjord coasts (R94, --fjord-regions), lone clusters (R95,' + NL
              + '--lone-uplands) and islands (R98, --island-uplands); fields upl_type / upl_group / upl_mean / upl_peak / lone_target.' + NL + NL
              + 'l3_uplift_field_v8.py --', 1)
R = [
    ('import cearoi_sheet_geom_v2 as SG' + NL,
     'import cearoi_sheet_geom_v2 as SG' + NL + 'import cearoi_native_geom_v1 as G9' + NL + 'import cearoi_erosion_v6 as E9' + NL + 'import cearoi_metric_v1 as M9' + NL),
    ('NOISE_WL_KM = 20.0' + NL,
     'NOISE_WL_KM = 20.0' + NL
     + 'FJ_MEAN, FJ_PEAK = (2000.0, 1500.0, 700.0), (2500.0, 2000.0, 1000.0)   # R94: centre, |t| = 1/3, ends' + NL
     + 'LC_SIGMA_KM, LC_THR, LC_THR_HI, LC_RANGE_KM, LC_REACH_KM, LC_ACC = 25.0, 0.06, 0.20, 80.0, 60.0, 12.0   # R95' + NL
     + 'LC_MEAN_FRAC, LC_PEAK_FRAC = 0.25, 0.45   # R95: of the way from the plain base to the local lone summits' + NL
     + 'ISL_MAX_KM2, ISL_MIN_PX = 150000.0, 12   # R98' + NL),
    ('    ap.add_argument("--fjord-zone", default=None)' + NL,
     '    ap.add_argument("--fjord-zone", default=None)' + NL
     + '    ap.add_argument("--fjord-regions", default=None)' + NL
     + '    ap.add_argument("--lone-uplands", action="store_true")' + NL
     + '    ap.add_argument("--island-uplands", action="store_true")' + NL),
]
for a_, b_ in R:
    assert p.count(a_) == 1, a_[:60]
    p = p.replace(a_, b_, 1)
anchor = '    print("R91 margins:", margin_rep)' + NL
assert p.count(anchor) == 1
p = p.replace(anchor, anchor + block, 1)
o3 = "acc_crit_km2=acc, d_mult=dm, fjord_intensity=fjord_int, lem_extra=lem_extra)"
assert p.count(o3) == 1
p = p.replace(o3, "acc_crit_km2=acc, d_mult=dm, fjord_intensity=fjord_int, lem_extra=lem_extra," + NL
              + "                        upl_type=upl_type, upl_group=upl_group, upl_mean=upl_mean, upl_peak=upl_peak, lone_target=lone_target)", 1)
o4 = "margins_R91=margin_rep, counts=dict("
assert p.count(o4) == 1
p = p.replace(o4, "margins_R91=margin_rep, uplands_v9=upl_rep, counts=dict(", 1)
(S / "l3_uplift_field_v9.py").write_text(p, encoding="utf-8"); print("v9 written")
