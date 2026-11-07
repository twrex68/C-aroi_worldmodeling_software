"""Terminate rejected source branches instead of repeating an unchanged stem.
REUSE CHECK: F107 non-terrain source admission only. This does not admit
partial source landscapes or reconstruct unknown water-covered terrain.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v107.py').read_text(encoding='utf-8')
needle="if not terrain[all_points[:,0],all_points[:,1]].all():continue"
assert old.count(needle)==1
new=old.replace(needle,"if not terrain[all_points[:,0],all_points[:,1]].all():break")
ast.parse(new);dest=p/'l3_plains_stage_v108.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
