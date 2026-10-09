"""make_l6_v11.py -- build c1_l6_precip_v11.py from c1_l6_precip_v10.py by exact-match replacement (R82-5).

v11 = v10 + --wind-uplift {free,surface} (default free): the orographic uplift term w_up = U . grad(h) reads the
FREE wind (u_free_phases / v_free_phases, the total wind before orographic blocking, winds v10+) because the air
that rains out on a range flows OVER the crest, above the dividing streamline; the moisture TRANSPORT keeps the
blocked SURFACE wind (u_phases / v_phases), which is the flow the moist boundary layer actually follows around a
barrier (rain shadows by deflection). On a winds generation without the free keys (v7-v9) the free option falls
back to the surface wind, so v11 on the p2c winds reproduces v10 bit-for-bit (the null regression).
"""
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src = (SCRIPTS / "c1_l6_precip_v10.py").read_text(encoding="utf-8")
dst = SCRIPTS / "c1_l6_precip_v11.py"
if dst.exists():
    raise SystemExit("REFUSED: c1_l6_precip_v11.py exists")


def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:70], s.count(old))
    return s.replace(old, new)


s = src
s = rep(s, '"""\nc1_l6_precip_v10.py -- v9 + --land-et',
        '"""\nc1_l6_precip_v11.py -- v10 + --wind-uplift {free,surface} (default free; R82-5, winds v10): the orographic\n'
        'uplift w_up = U . grad(h) reads the FREE wind (u_free_phases/v_free_phases = the total wind before orographic\n'
        'blocking), because the air that rains out flows OVER the crest above the dividing streamline; the moisture\n'
        'TRANSPORT keeps the blocked SURFACE wind (u_phases/v_phases), the flow the moist boundary layer follows around a\n'
        'barrier. Without the free keys in the winds generation (v7-v9) it falls back to the surface wind = v10 exactly.\n\n'
        'c1_l6_precip_v10.py -- v9 + --land-et')
s = rep(s, '    ap.add_argument("--land-et", default=None, help="L8 stage A water_balance_v1.npz (lever B); default: fixed recycling (= v9)")\n',
        '    ap.add_argument("--land-et", default=None, help="L8 stage A water_balance_v1.npz (lever B); default: fixed recycling (= v9)")\n'
        '    ap.add_argument("--wind-uplift", default="free", choices=["free", "surface"],\n'
        '                    help="v11: wind for the orographic uplift term (free = pre-blocking, winds v10+; surface = v10)")\n')
s = rep(s, '    GEN = RF / f"l6_precip_20260924_v10_{a.tag}"', '    GEN = RF / f"l6_precip_20260924_v11_{a.tag}"')
s = rep(s, '        u, v = regrid(W["u_phases"][k]), regrid(W["v_phases"][k])\n        w_up = np.where(land, u * dhx + v * dhy, 0.0)\n',
        '        u, v = regrid(W["u_phases"][k]), regrid(W["v_phases"][k])\n'
        '        if a.wind_uplift == "free" and "u_free_phases" in W.files:                 # v11\n'
        '            uf, vf = regrid(W["u_free_phases"][k]), regrid(W["v_free_phases"][k])\n'
        '        else:\n'
        '            uf, vf = u, v\n'
        '        w_up = np.where(land, uf * dhx + vf * dhy, 0.0)\n')
s = rep(s, 'change_from_v7="monsoon ocean reference smoothed 500 km (spoke defect)",',
        'change_from_v7="monsoon ocean reference smoothed 500 km (spoke defect)", wind_uplift=a.wind_uplift,\n'
        '        wind_uplift_used=("free" if (a.wind_uplift == "free" and "u_free_phases" in W.files) else "surface"),')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name, len(s.splitlines()), "lines")
