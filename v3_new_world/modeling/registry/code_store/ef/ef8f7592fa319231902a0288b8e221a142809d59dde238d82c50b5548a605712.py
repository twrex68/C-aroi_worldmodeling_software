"""Patcher (S12, LP v5, 2026-09-26): l3_mountain_lem_v14 -> v15.
 (1) A LONE WHOSE START STANDS ABOVE ITS TARGET. On LP v5 lone 148 (30 px, y1966 x6133) started at 340-361 m against a
     314.2 m target (record 304-314 m); the linear rescale about the start's minimum had nothing to scale (the clip kept
     x0.002) and the ceiling clamp then left all 30 cells flat at 314.2 m: a flat-topped lone, the one-summit gate red.
     Such a lone now takes the plateau lones' additive summit correction (about its footprint-edge median, exact at the
     summit) and the one-summit rule. Reported as lone_start_above_target_v15.
The tile arithmetic is unchanged (same signature: v13/v14 tiles resume)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v14.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v14.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v15.py -- v14 with lones whose start stands above their target summit corrected additively (no' + NL
              + 'flat-topped lone at the ceiling).' + NL + NL + 'l3_mountain_lem_v14.py --', 1)
R = []
R.append(("        if plat_:   # v12: a plateau lone: additive summit correction, nil at its footprint edge, exact at the summit" + NL,
          "        deg_ = (not plat_) and float(zs[sll][m].min()) >= top - 1.0   # v15: the start stands at or above the target" + NL
          + "        n_deg += int(deg_)" + NL
          + "        if plat_ or deg_:   # v12: a plateau lone: additive summit correction, nil at its footprint edge, exact at the summit" + NL))
R.append(("        if ach - bl > 1.0 or plat_:" + NL, "        if ach - bl > 1.0 or plat_ or deg_:" + NL))
R.append(("    n_sec = 0" + NL, "    n_sec = 0" + NL + "    n_deg = 0   # v15" + NL))
R.append(("lone_secondary_tops_lowered=n_sec", "lone_secondary_tops_lowered=n_sec, lone_start_above_target_v15=n_deg"))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "l3_mountain_lem_v15.py"
assert not out.exists(), "v15 exists: never regenerate a driver in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
