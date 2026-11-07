"""Repair repeated downstream scans in the same source-capacity admission.
REUSE CHECK: F63 per-anchor cache still traverses shared paths for rejected
anchors. Memoize downstream duties until an accepted graft changes the graph;
test height capacity before the more expensive cycle-membership stencil.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v63.py').read_text(encoding='utf-8')
helper='''@_earth_njit(cache=False)
def _earth_required_floor(q,free,routes,base,required,cache,epochs,epoch):
    trail=[];current=q
    while free[current] and epochs[current]!=epoch:
        trail.append(current);current=routes[current]
    floor=cache[current] if free[current] else base[current]
    for j in range(len(trail)-1,-1,-1):
        current=trail[j];floor=required[current]+floor
        cache[current]=floor;epochs[current]=epoch
    return cache[q] if free[q] else base[q]


'''
s=s.replace('def _earth_target_branch_batch(',helper+'def _earth_target_branch_batch(',1)
s=s.replace('required=None,guard_source_shape=False):','required=None,guard_source_shape=False,floor_cache=None,floor_epochs=None):',1)
a=s.index('            if use_paths:\n',s.index('def _earth_target_branch_batch'));b=s.index('            bound=np.inf',a);c=s.index('            energy=0.',b)
cycle=s[a:b];bound=s[b:c]
old='''                if not np.isfinite(tail_floor[direction]):
                    terminal=q;required_tail=0.
                    while free[terminal]:
                        if guard_source_shape:required_tail+=required[terminal]
                        terminal=routes[terminal]
                    tail_floor[direction]=base[terminal]+required_tail'''
new='''                if not np.isfinite(tail_floor[direction]):
                    if guard_source_shape:
                        tail_floor[direction]=_earth_required_floor(q,free,routes,base,required,floor_cache,floor_epochs,unit_count)
                    else:
                        terminal=q
                        while free[terminal]:terminal=routes[terminal]
                        tail_floor[direction]=base[terminal]'''
assert old in bound;bound=bound.replace(old,new);s=s[:a]+bound+cycle+s[c:]
s=s.replace('    required=np.zeros(base.size)','    required=np.zeros(base.size);floor_cache=np.zeros(base.size);floor_epochs=np.full(base.size,-1,np.int64)',1)
s=s.replace('quota,source_drops,required,preserve_source_relief);cursor=stop','quota,source_drops,required,preserve_source_relief,floor_cache,floor_epochs);cursor=stop',1)
ast.parse(s);dest=p/'l3_plains_stage_v64.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
for source,dest in [('earth_target_branch_placement_20261101_v10.py','earth_target_branch_placement_20261101_v11.py'),('earth_target_branch_assembly_20261101_r8.py','earth_target_branch_assembly_20261101_r9.py')]:
 code=(p/'_scratch'/source).read_text(encoding='utf-8').replace('l3_plains_stage_v63','l3_plains_stage_v64').replace('target_source_relief_20261101_r2','target_source_relief_20261101_r3').replace('seconds_limit=110.','seconds_limit=25.')
 ast.parse(code);target=p/'_scratch'/dest
 if target.exists():assert target.read_text(encoding='utf-8')==code
 else:target.write_text(code,encoding='utf-8')
 print(dest)
