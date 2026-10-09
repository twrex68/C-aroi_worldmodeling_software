"""Patcher (S12): plates_lem_sweep_v4 -> v5 for the ADQ-96 follow-up sweep (R90-2): runs named
<prefix>_<window>_D<0p3> (no acc grid: the per-type carving table is in the Stage C v2/v3 field), fields from
uplift_field_20260925_v2_lp / _v3_ela_tarem; one plate column per D."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "plates_lem_sweep_v4.py").read_text(encoding="utf-8")
p = p.replace('"""\nplates_lem_sweep_v4.py --', '"""\nplates_lem_sweep_v5.py -- v4 for the follow-up sweep (per-type carving fields; runs <prefix>_<window>_D<0p3>).\n\nplates_lem_sweep_v4.py --', 1)
assert p.count("ACCS = (0, 10, 40)") == 1
p = p.replace("ACCS = (0, 10, 40)", "ACCS = (\"type-table\",)\nFIELD = {\"lp\": \"uplift_field_20260925_v2_lp\", \"ela_tarem\": \"uplift_field_20260925_v3_ela_tarem\"}", 1)
old = 'g = RF / f"{a.prefix}_{wname}_D{dname(D)}_A{acc}"'
assert p.count(old) == 1
p = p.replace(old, 'g = RF / f"{a.prefix}_{wname}_D{str(D).replace(\'.\', \'p\')}"', 1)
n = p.count('f"uplift_field_20260924_v1_{slug}"')
assert n == 3, n
p = p.replace('f"uplift_field_20260924_v1_{slug}"', 'FIELD[slug]')
(S / "plates_lem_sweep_v5.py").write_text(p, encoding="utf-8"); print("v5 written")
