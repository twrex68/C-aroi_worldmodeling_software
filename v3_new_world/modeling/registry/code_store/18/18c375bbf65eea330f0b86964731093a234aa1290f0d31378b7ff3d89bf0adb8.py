"""Scratch (agent_I): replace the module docstring of l3_seam_grade_v1.py (the file is not running from disk at this moment)."""
from pathlib import Path
p = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_seam_grade_v1.py")
new_head = Path(__file__).with_name("docstring.txt").read_text(encoding="utf-8")
s = p.read_text(encoding="utf-8")
i1 = s.index('"""\nimport argparse')
s = new_head + s[i1 + 4:]
p.write_text(s, encoding="utf-8")
print("ok")
