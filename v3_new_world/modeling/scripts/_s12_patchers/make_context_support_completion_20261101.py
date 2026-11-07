"""Fill only uncovered reference-support neighborhoods with complete groups.
REUSE CHECK: F66 coherent planner and its source rectangles. Retain every
primary group, then admit existing-bank whole groups near actual support gaps.
No extrapolated gradients, cropped branches or synthetic fallback texture.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v66.py').read_text(encoding='utf-8')
s=s.replace("    quota=len(ids)//len(banks) if group_priority=='scale_passes' else 2147483647", "    if influence is not None:scales.append((0,2147483647))\n    quota=len(ids)//len(banks) if group_priority=='scale_passes' else 2147483647",1)
a='''    for lower_size,upper_size in scales:
        cursor=0;path_stamp.fill(0)'''
b='''    for lower_size,upper_size in scales:
        pass_anchors=anchors;pass_influence=influence
        if influence is not None and lower_size==0:
            coverage=np.zeros(base.shape,bool)
            for unit in range(count):
                t=templates[int(chosen[unit])];sh=banks[t['bank_index']]['height_m'].shape
                corners=np.array([[1,1],[sh[0]-2,1],[1,sh[1]-2],[sh[0]-2,sh[1]-2]])
                ay,ax=divmod(int(placements[unit,0]),w);mapped=(corners-np.array(t['source_outlet_yx']))@rotations[t['quarter_turn']].T+np.array([ay,ax])
                lo=np.maximum(mapped.min(axis=0),0);hi=np.minimum(mapped.max(axis=0)+1,np.array(base.shape));coverage[lo[0]:hi[0],lo[1]:hi[1]]=True
            missing=free&~coverage
            reach=ndimage.distance_transform_edt(~missing).ravel() if missing.any() else np.full(base.size,np.inf)
            radius=max(np.hypot(*b['height_m'].shape) for b in banks)
            pass_anchors=anchors[reach[anchors]<=radius];pass_influence=None
        cursor=0;path_stamp.fill(0)'''
assert a in s;s=s.replace(a,b,1)
a=s.index('    for lower_size,upper_size in scales:');b=s.index('    result=dict(node_owner=',a)
block=s[a:b].replace('len(anchors)','len(pass_anchors)').replace('kernel(anchors[cursor:stop]','kernel(pass_anchors[cursor:stop]').replace('floor_epochs,influence);cursor','floor_epochs,pass_influence);cursor')
s=s[:a]+block+s[b:]
s=s.replace('complete_anchor_scan=finished and cursor==len(anchors)','complete_anchor_scan=finished and cursor==len(pass_anchors)',1)
s=s.replace("    if reference_influence is not None:report['reference_context_rule']=", "    if reference_influence is not None:report['support_completion_anchor_count']=len(pass_anchors)\n    if reference_influence is not None:report['reference_context_rule']=",1)
ast.parse(s);dest=p/'l3_plains_stage_v67.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
for source,dest in [('earth_target_branch_placement_20261101_v13.py','earth_target_branch_placement_20261101_v14.py'),('earth_target_branch_assembly_20261101_r11.py','earth_target_branch_assembly_20261101_r12.py')]:
 code=(p/'_scratch'/source).read_text(encoding='utf-8').replace('l3_plains_stage_v66','l3_plains_stage_v67').replace('target_reference_context_20261101','target_reference_context_20261101_r2')
 ast.parse(code);target=p/'_scratch'/dest
 if target.exists():assert target.read_text(encoding='utf-8')==code
 else:target.write_text(code,encoding='utf-8')
 print(dest)
