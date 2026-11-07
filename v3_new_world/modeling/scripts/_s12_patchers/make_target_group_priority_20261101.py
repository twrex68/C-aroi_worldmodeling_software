"""Repair existing placement priority without inventing a second extractor.
REUSE CHECK: S19 already returns maximal complete supported source trees;
F59 planner balances banks then reuse counts, prematurely favoring tiny units.
Optional larger-group priority moves reuse after group size within bank balance.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v59.py').read_text(encoding='utf-8')
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
change('ports,guard_ports,upper,guard_height):','ports,guard_ports,upper,guard_height,larger_groups=False):')
change('preserve_fixed_ports=False,fixed_height_order=False):','preserve_fixed_ports=False,fixed_height_order=False,group_priority="legacy_reuse"):')
change("    if loop_check not in ('baseline_bound','exact_path'):","    if group_priority not in ('legacy_reuse','largest_complete'):raise ValueError('Unknown source group priority')\n    if loop_check not in ('baseline_bound','exact_path'):")
change('            if bu>best_bank or (bu==best_bank and fu>best_use) or (bu==best_bank and fu==best_use and size<best_size):continue', '''            if larger_groups:
                if bu>best_bank or (bu==best_bank and size<best_size) or (bu==best_bank and size==best_size and fu>best_use):continue
            elif bu>best_bank or (bu==best_bank and fu>best_use) or (bu==best_bank and fu==best_use and size<best_size):continue''')
change('            if bu<best_bank or fu<best_use or size>best_size or cost<best_cost:', '''            prefer=(bu<best_bank or size>best_size or fu<best_use or cost<best_cost) if larger_groups else (bu<best_bank or fu<best_use or size>best_size or cost<best_cost)
            if prefer:''')
change('ports,preserve_fixed_ports,upper,fixed_height_order);cursor=stop', 'ports,preserve_fixed_ports,upper,fixed_height_order,group_priority=="largest_complete");cursor=stop')
change('    if use_paths:\n        result[\'prescribed_target_receivers\']', '''    if group_priority!='legacy_reuse':
        report['group_priority']='Balanced reference area, largest compatible complete group, reuse count, then measured full-contact cost; no donor rescale or amplitude gain.'
    if use_paths:
        result['prescribed_target_receivers']''')
ast.parse(s);dest=p/'l3_plains_stage_v60.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
# Keep the existing independent census/assembly/witness scripts, extend only
# their versions, paths and explicitly qualified options.
t=(p/'_scratch/earth_target_branch_placement_20261101_v6.py').read_text(encoding='utf-8')
t=t.replace('import l3_plains_stage_v53 as F','import l3_plains_stage_v60 as F').replace('import l3_plains_stage_v44 as OLD','import l3_plains_stage_v59 as OLD').replace('target_branch_height_order_20261101_r2','target_larger_groups_20261101')
t=t.replace('assert all(new[k]==v for k,v in old.items())',"assert {k for k,v in old.items() if new[k]!=v}=={'_earth_target_branch_batch','plan_earth_target_branches'}")
t=t.replace('fixed_height_order=True,observer=', 'fixed_height_order=True,group_priority="largest_complete",observer=')
# Null replay now checks the actual previous complete fixed-interface plan.
a=t.index('# Exact optional-off arrays');b=t.index("save('READBACK.json'",a)
t=t[:a]+'''# Default replay against the actual previous fixed-interface plan.
null,null_report=F.plan_earth_target_branches(base,free,recv,banks,'lp:rolling_dendritic:target_branch_20261101',seconds_limit=85.,loop_check="exact_path",cut_correspondence="receiving_neighbour",fixed_height_order=True)
with np.load(ev/'target_branch_height_order_20261101_r2/placement/placement.npz') as d:assert all(np.array_equal(null[k],d[k]) for k in d.files)
old_report=json.loads((ev/'target_branch_height_order_20261101_r2/placement/PLACEMENT.json').read_text(encoding='utf-8'));assert all(null_report[k]==old_report[k] for k in null_report if k!='seconds')
''' +t[b:]
u=(p/'_scratch/earth_target_branch_assembly_20261101_r4.py').read_text(encoding='utf-8').replace('l3_plains_stage_v53','l3_plains_stage_v60').replace('target_branch_height_order_20261101_r2','target_larger_groups_20261101')
for name,code in [('earth_target_branch_placement_20261101_v7.py',t),('earth_target_branch_assembly_20261101_r5.py',u)]:
 ast.parse(code);dest=p/'_scratch'/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==code
 else:dest.write_text(code,encoding='utf-8')
 print(name)
