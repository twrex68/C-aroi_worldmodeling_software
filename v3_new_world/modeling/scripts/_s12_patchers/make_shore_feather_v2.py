"""Patcher (S12): cearoi_shore_feather_v1 -> v2, l3_shoreline_feather_v1 -> v2, test v1 -> v2.
v2 changes (after the v1 LP plates: 2x read as pixel sawtooth + patchy holds):
  * octave floor LAM_MIN_PX = 4 px (v1: 2 px; the approved R78 rim stopped at 24 px);
  * the topology-repair hold dilates by R_thin (v1: 2 R_thin -> 502k extra held px at 2x);
  * producer: lam_max = 40 km x mult (self-similar candidates: the same shape at each amplitude)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
c = (S / "cearoi_shore_feather_v1.py").read_text(encoding="utf-8")
c = c.replace('"""cearoi_shore_feather_v1.py --', '"""cearoi_shore_feather_v2.py -- v1 with the octave floor at LAM_MIN_PX = 4 px (v1 went to 2 px:\n'
              'pixel sawtooth at 2x) and the topology-repair hold dilated by R_thin (v1: 2 R_thin, patchy at 2x).\n\n'
              'cearoi_shore_feather_v1.py --', 1)
c = c.replace("MAX_ROUNDS = 6\n", "MAX_ROUNDS = 6\nLAM_MIN_PX = 4.0\n", 1)
c = c.replace("    while lam >= 2.0 * px - 1e-9:", "    while lam >= LAM_MIN_PX * px - 1e-9:", 1)
c = c.replace("        extra_hold |= ndimage.distance_transform_edt(~viol, sampling=(dy, dx)) <= 2.0 * r_thin",
              "        extra_hold |= ndimage.distance_transform_edt(~viol, sampling=(dy, dx)) <= r_thin", 1)
assert c.count("LAM_MIN_PX") >= 3 and "<= r_thin" in c
(S / "cearoi_shore_feather_v2.py").write_text(c, encoding="utf-8")
p = (S / "l3_shoreline_feather_v1.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_shoreline_feather_v1.py --', '"""\nl3_shoreline_feather_v2.py -- v1 on core v2 (octave floor 4 px, repair hold R_thin) with\n'
              'SELF-SIMILAR candidates: lam_max = 40 km x mult, so every amplitude has the same shape (v1 held lam_max at\n'
              '40 km: at 2x the fine octaves dominated and read as sawtooth).\n\nl3_shoreline_feather_v1.py --', 1)
p = p.replace("import cearoi_shore_feather_v1 as SF", "import cearoi_shore_feather_v2 as SF", 1)
p = p.replace('noise, lams = SF.octave_noise((H, W), (dy, dx), LAM_MAX_KM,', 'noise, lams = SF.octave_noise((H, W), (dy, dx), LAM_MAX_KM * a.mult,', 1)
p = p.replace('"shore_feather_v1", int(round(lam * 1000))))\n    new_body', '"shore_feather_v2", int(round(lam * 1000))))\n    new_body', 1)
p = p.replace('keys=[slug, "shore_feather_v1", "<lam m>"]', 'keys=[slug, "shore_feather_v2", "<lam m>"]', 1)
p = p.replace('SS.feature_seed(SEED, slug, "shore_feather_v1", int(round(l_ * 1000)))', 'SS.feature_seed(SEED, slug, "shore_feather_v2", int(round(l_ * 1000)))', 1)
p = p.replace("spec_exp=SF.SPEC_EXP),", "spec_exp=SF.SPEC_EXP, lam_max_km=round(LAM_MAX_KM * a.mult, 3), lam_min_px=SF.LAM_MIN_PX),", 1)
p = p.replace('f"A_peak {a_peak:.2f} km; changed', 'f"A_peak {a_peak:.2f} km, bays to {LAM_MAX_KM * a.mult:.0f} km; changed', 1)
assert p.count("shore_feather_v2") >= 4 and "LAM_MAX_KM * a.mult" in p, p.count("shore_feather_v2")
(S / "l3_shoreline_feather_v2.py").write_text(p, encoding="utf-8")
t = (S / "test_cearoi_shore_feather_v1.py").read_text(encoding="utf-8")
t = t.replace("cearoi_shore_feather_v1", "cearoi_shore_feather_v2").replace("test_cearoi_shore_feather_v1", "test_cearoi_shore_feather_v2")
(S / "test_cearoi_shore_feather_v2.py").write_text(t, encoding="utf-8")
print("v2 written")
