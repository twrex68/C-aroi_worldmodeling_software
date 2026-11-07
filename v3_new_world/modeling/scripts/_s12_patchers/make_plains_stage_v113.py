"""Prefer distinct connected cores before reusing source components.
REUSE CHECK: F103 spatial exposure and F112 observed placement. The former
exposure-first score could pick a previously used small tree ahead of unused
trees whose surrounding read collars overlapped. Preserve full-core geometry.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v112.py').read_text(encoding='utf-8')
needle="return exposure,u['uses'],uses[u['bank_index']]/max(1,capacities[u['bank_index']]),-u['core_cells']"
assert old.count(needle)==1
text=old.replace(needle,"return u['uses'],exposure,uses[u['bank_index']]/max(1,capacities[u['bank_index']]),-u['core_cells']")
ast.parse(text);dest=p/'l3_plains_stage_v113.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
