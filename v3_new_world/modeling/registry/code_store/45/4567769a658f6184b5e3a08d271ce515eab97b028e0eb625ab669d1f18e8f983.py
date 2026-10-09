"""Scratch (agent_I): replace grade_cluster (and the now unused _large) in l3_seam_grade_v1.py."""
from pathlib import Path
p = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_seam_grade_v1.py")
blk = Path(__file__).with_name("block_cluster.txt").read_text(encoding="utf-8")
s = p.read_text(encoding="utf-8")
i0 = s.index("def _large(")
i1 = s.index("def coast_normals(")
s = s[:i0] + blk + s[i1:]
p.write_text(s, encoding="utf-8")
print("ok")
