"""Quarantine the unqualified cut-only receiving profile before terrain solve.
REUSE CHECK: F83 profile-only checkpoint remains the numerical diagnostic;
the 25-m saved-profile audit demonstrates a 44.694-km epsilon-grade reach.
No new terrain method, slope threshold, routing engine or physical calibration.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v83.py').read_text(encoding='utf-8')
tree=ast.parse(s)
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_earth_connected_bed')
line=node.body[1].lineno-1
lines=s.splitlines(keepends=True)
guard='''    # All terrain subclasses require 6-12 qualified GIS/image comparisons.
    # A positive numeric descent is not a physical longitudinal profile. The
    # saved F83 witness flattens 55.8% of connecting edges, including 44.7 km
    # at epsilon. Keep diagnostics available; do not propagate this known
    # defect through the wide gradient fit or into an erosion candidate.
    if not profile_only:
        raise ValueError('Unqualified cut-only receiving profile: terrain solve blocked; '
                         'profile_only=True is diagnostic only. Repair source-based '
                         'longitudinal geometry before generating a connected bed.')
'''
t=''.join(lines[:line])+guard+''.join(lines[line:])
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t)
assert all(after[k]==v for k,v in before.items() if k!='prepare_earth_connected_bed')
(p/'l3_plains_stage_v84.py').write_text(t,encoding='utf-8',newline='\n')
print('F84: unqualified receiving terrain solve blocked; diagnostics preserved')
