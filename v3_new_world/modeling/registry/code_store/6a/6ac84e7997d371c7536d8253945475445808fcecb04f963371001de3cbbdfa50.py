"""Scratch (agent_I): replace the sequential ramp block of l3_seam_grade_v1.py with the joint grade block."""
from pathlib import Path
p = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_seam_grade_v1.py")
blk = Path(__file__).with_name("block_grade.txt").read_text(encoding="utf-8")
lines = p.read_text(encoding="utf-8").split("\n")
i0 = next(i for i, l in enumerate(lines) if l.startswith("    # ---- the ramps"))
i1 = next(i for i, l in enumerate(lines) if l.startswith("            del dist, Dn, wn, topn, footn, omega, zone, zc, med, tex, Lz, znew, ch, cl, usable, dT, edge_src"))
assert i1 > i0
new = lines[:i0] + blk.rstrip("\n").split("\n") + lines[i1 + 1:]
p.write_text("\n".join(new), encoding="utf-8")
print("replaced lines", i0 + 1, "to", i1 + 1)
