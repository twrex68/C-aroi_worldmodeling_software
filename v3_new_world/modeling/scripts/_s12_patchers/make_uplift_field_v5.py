"""Patcher (S12): l3_uplift_field_v4 -> v5: the ADQ-96 sweep CALIBRATION of the per-type diffusion (alpine base D 0.3
m2/yr: LP alpine best at D 0.3; LP himalayan best at an effective 0.8 -> d_mult 2.7; ET Andean passes at 0.6-1.0 ->
d_mult 2.3). Untested families keep their v4 ratio to alpine."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_uplift_field_v4.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_uplift_field_v4.py --', '"""\nl3_uplift_field_v5.py -- v4 with the diffusion multipliers CALIBRATED by the ADQ-96 sweep (alpine base D 0.3:\nhimalayan x2.7, Andean x2.3; others unchanged).\n\nl3_uplift_field_v4.py --', 1)
a = '         10: (14.0, 0.8, 0.25, 4.0, "across", 1.0),'
b = '         11: (8.0, 1.0, 0.20, 3.0, "across", 1.0),'
assert p.count(a) == 1 and p.count(b) == 1
p = p.replace(a, '         10: (14.0, 2.7, 0.25, 4.0, "across", 1.0),   # d_mult calibrated (ADQ-96): effective D 0.8 at alpine 0.3', 1)
p = p.replace(b, '         11: (8.0, 2.3, 0.20, 3.0, "across", 1.0),    # d_mult calibrated (ADQ-96): effective D ~0.7', 1)
(S / "l3_uplift_field_v5.py").write_text(p, encoding="utf-8"); print("v5 written")
