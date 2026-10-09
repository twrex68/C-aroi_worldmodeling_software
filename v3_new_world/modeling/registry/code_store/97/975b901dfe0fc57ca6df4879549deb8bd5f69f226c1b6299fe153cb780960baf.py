"""Patcher (S12): l3_mountain_lem_v3 -> v4: reads Stage C v2's per-pixel acc_crit_km2 and d_mult (carving varies by
mountain type, per-range seeds/directions live in k_mult); --acc-scale multiplies the acc field, --D is the ALPINE
diffusivity (the field's d_mult = 1) -- the sweep scales the whole family table together."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_mountain_lem_v3.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_mountain_lem_v3.py --', '"""\nl3_mountain_lem_v4.py -- v3 reading Stage C v2\'s per-type carving fields: acc_crit = --acc-scale x the field\n'
              '(lones 0 in the field), D = --D x d_mult (--D is the alpine value). Requires a Stage C v2 field.\n\nl3_mountain_lem_v3.py --', 1)
a1 = '    ap.add_argument("--acc-crit-lone", type=float, default=None)\n'
assert p.count(a1) == 1
p = p.replace(a1, a1 + '    ap.add_argument("--acc-scale", type=float, default=1.0)\n', 1)
old = ("    acc_lone = a.acc_crit if a.acc_crit_lone is None else a.acc_crit_lone\n"
       "    acc_f = a.acc_crit if acc_lone == a.acc_crit else np.where(cls == 5, acc_lone, a.acc_crit).astype(np.float64)\n")
assert p.count(old) == 1
p = p.replace(old, "    acc_lone = 0.0\n    acc_f = (a.acc_scale * F[\"acc_crit_km2\"][sl]).astype(np.float64)\n"
              "    d_field = (a.D * F[\"d_mult\"][sl]).astype(np.float64)\n", 1)
old2 = "params=dict(K=a.kalp * km, D=a.D, n_steps=a.max_steps, dt=a.dt),"
assert p.count(old2) == 1
p = p.replace(old2, "params=dict(K=a.kalp * km, D=d_field, n_steps=a.max_steps, dt=a.dt),", 1)
p = p.replace("acc_crit_km2=a.acc_crit, acc_crit_lone_km2=acc_lone,", "acc_scale=a.acc_scale, acc_field='Stage C v2 per type (lones 0)', D_alpine=a.D, d_field='Stage C v2 d_mult',", 1)
(S / "l3_mountain_lem_v4.py").write_text(p, encoding="utf-8"); print("lem v4 written")
