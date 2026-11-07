"""Prevent small early placements from blocking later complete large groups.
REUSE CHECK: F60 priority alone left 33,450 small units. Extend its same planner
with descending area octaves, balanced bank quotas and retained exact guards.
Area octaves are packing order, not geomorphic scale or a fidelity threshold.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v60.py').read_text(encoding='utf-8')
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
change('larger_groups=False):','larger_groups=False,minimum_group=0,maximum_group=2147483647,bank_quota=2147483647):')
change('            b=banks[t];f=features[t];size=counts[t]','            b=banks[t];f=features[t];size=counts[t]\n            if size<minimum_group or size>=maximum_group or bank_use[b]+size>bank_quota:continue')
change("if group_priority not in ('legacy_reuse','largest_complete'):","if group_priority not in ('legacy_reuse','largest_complete','scale_passes'):")
a=s.index('    kernel=njit(cache=False)(_earth_target_branch_batch);started=');b=s.index('    result=dict(node_owner=',a)
s=s[:a]+'''    kernel=njit(cache=False)(_earth_target_branch_batch);started=time.perf_counter();count=0;cursor=0;pass_records=[]
    scales=[(0,2147483647)]
    if group_priority=='scale_passes':
        scales=[(2**k,2**(k+1)) for k in range(int(np.floor(np.log2(counts.max()))),int(np.floor(np.log2(counts.min())))-1,-1)]
    quota=len(ids)//len(banks) if group_priority=='scale_passes' else 2147483647
    finished=True
    for lower_size,upper_size in scales:
        cursor=0;path_stamp.fill(0) # each anchor's cached path identity is fresh per pass
        while cursor<len(anchors):
            stop=min(cursor+8192,len(anchors));count=kernel(anchors[cursor:stop],base.ravel(),free.ravel(),recv.ravel(),owner,reserved,point_at,texture,w,h,offsets,values,gradients,starts,counts,cuts,bi_list,fi_list,bank_use,feature_use,chosen,placements,count,use_paths,routes,path_stamp,destination_offsets,cut_correspondence=="receiving_neighbour",ports,preserve_fixed_ports,upper,fixed_height_order,group_priority!="legacy_reuse",lower_size,upper_size,quota);cursor=stop
            if observer and (cursor==len(anchors) or cursor%131072==0):observer(dict(minimum_group_cells=lower_size,anchors_examined=cursor,anchors_total=len(anchors),units=count,source_nodes=int(bank_use.sum()),seconds=time.perf_counter()-started))
            if time.perf_counter()-started>=seconds_limit:finished=False;break
        pass_records.append(dict(minimum_group_cells=lower_size,maximum_group_cells_exclusive=upper_size,anchors_examined=cursor,units=count,source_nodes=int(bank_use.sum())))
        if not finished:break
''' +s[b:]
change('complete_anchor_scan=cursor==len(anchors),anchors_examined=cursor','complete_anchor_scan=finished and cursor==len(anchors),anchors_examined=cursor')
change("    if group_priority!='legacy_reuse':\n        report['group_priority']=", "    if group_priority=='scale_passes':report.update(scale_passes=pass_records,per_bank_source_cell_quota=quota)\n    if group_priority!='legacy_reuse':\n        report['group_priority']=")
ast.parse(s);dest=p/'l3_plains_stage_v61.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
for source,dest in [('earth_target_branch_placement_20261101_v7.py','earth_target_branch_placement_20261101_v8.py'),('earth_target_branch_assembly_20261101_r5.py','earth_target_branch_assembly_20261101_r6.py')]:
 code=(p/'_scratch'/source).read_text(encoding='utf-8').replace('l3_plains_stage_v60','l3_plains_stage_v61').replace('target_larger_groups_20261101','target_group_scales_20261101').replace('group_priority="largest_complete"','group_priority="scale_passes"').replace('seconds_limit=85.,loop_check="exact_path",cut_correspondence="receiving_neighbour",fixed_height_order=True,group_priority=', 'seconds_limit=110.,loop_check="exact_path",cut_correspondence="receiving_neighbour",fixed_height_order=True,group_priority=')
 ast.parse(code);target=p/'_scratch'/dest
 if target.exists():assert target.read_text(encoding='utf-8')==code
 else:target.write_text(code,encoding='utf-8')
 print(dest)
