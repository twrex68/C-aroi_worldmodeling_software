"""Scratch (agent_I): replace select_stretches and grade_water in l3_seam_grade_v2.py with the v2 water-patch functions."""
from pathlib import Path
p = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_seam_grade_v2.py")
blk = Path(__file__).with_name("block_water_v2.txt").read_text(encoding="utf-8")
s = p.read_text(encoding="utf-8")
# select_stretches -> select_patches (it sits between grade_cluster/coast_normals and water_cliffs)
i0 = s.index("def select_stretches(")
i1 = s.index("def water_cliffs(")
sel_blk = blk[: blk.index("def carve_canyon(")]
s = s[:i0] + sel_blk + s[i1:]
# grade_water -> carve_canyon + grade_water v2
j0 = s.index("def grade_water(")
j1 = s.index("def d8_receivers(")
s = s[:j0] + blk[blk.index("def carve_canyon("):] + s[j1:]
p.write_text(s, encoding="utf-8")
print("ok")
