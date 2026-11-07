"""Cache the unchanged receiving-path height duty once per anchor/direction.
REUSE CHECK: F62 repeats the same required-tail walk for compatible templates.
Graph changes only after choosing the winner; cache lifetime is one anchor.
No source criteria, routing or numerical values change.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v62.py').read_text(encoding='utf-8')
a='cached=np.zeros(8,np.bool_);stamp=anchor+1';assert s.count(a)==1
s=s.replace(a,'cached=np.zeros(8,np.bool_);tail_floor=np.full(8,np.nan);stamp=anchor+1')
a='''                terminal=q;required_tail=0.
                while free[terminal]:
                    if guard_source_shape:required_tail+=required[terminal]
                    terminal=routes[terminal]
                if bound<=base[terminal]+required_tail:continue'''
b='''                if not np.isfinite(tail_floor[direction]):
                    terminal=q;required_tail=0.
                    while free[terminal]:
                        if guard_source_shape:required_tail+=required[terminal]
                        terminal=routes[terminal]
                    tail_floor[direction]=base[terminal]+required_tail
                if bound<=tail_floor[direction]:continue'''
assert s.count(a)==1;s=s.replace(a,b);ast.parse(s);dest=p/'l3_plains_stage_v63.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
for source,dest in [('earth_target_branch_placement_20261101_v9.py','earth_target_branch_placement_20261101_v10.py'),('earth_target_branch_assembly_20261101_r7.py','earth_target_branch_assembly_20261101_r8.py')]:
 code=(p/'_scratch'/source).read_text(encoding='utf-8').replace('l3_plains_stage_v62','l3_plains_stage_v63').replace('target_source_relief_20261101','target_source_relief_20261101_r2')
 ast.parse(code);target=p/'_scratch'/dest
 if target.exists():assert target.read_text(encoding='utf-8')==code
 else:target.write_text(code,encoding='utf-8')
 print(dest)
