"""Patcher (S12): l3_mountain_lem_v4 -> v5. Finding (ADQ-96 sweep, LP windows): the per-range rescale hit its LOWER clip
0.5 on the large ranges (free relief > 2x the envelope), so the ceiling flattened the excess into caps (at-ceiling share
7-11%). With linear stream power (n = 1) and linear hillslope diffusion the steady state is exactly proportional to U, so
a rescale by r IS the landscape grown under r x U; the [0.5, 3] clip was a proof-era guard. v5 widens it to [0.2, 5]
(ranges and lones) and records the free/target ratio per range."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_mountain_lem_v4.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_mountain_lem_v4.py --', '"""\nl3_mountain_lem_v5.py -- v4 with the rescale clip widened to [0.2, 5] (exact for n = 1 and linear diffusion:\na rescale by r = growing under r x U); v4\'s [0.5, 3] left caps where the free relief exceeded 2x the envelope.\n\nl3_mountain_lem_v4.py --', 1)
a = "r = float(np.clip((target - bl) / max(ach - bl, 1.0), 0.5, 3.0))"
b = "z[m] = bl + (z[m] - bl) * float(np.clip((top - bl) / (ach - bl), 0.5, 3.0))"
assert p.count(a) == 1 and p.count(b) == 1, (p.count(a), p.count(b))
p = p.replace(a, "r = float(np.clip((target - bl) / max(ach - bl, 1.0), 0.2, 5.0))", 1)
p = p.replace(b, "z[m] = bl + (z[m] - bl) * float(np.clip((top - bl) / (ach - bl), 0.2, 5.0))", 1)
(S / "l3_mountain_lem_v5.py").write_text(p, encoding="utf-8"); print("lem v5 written")
