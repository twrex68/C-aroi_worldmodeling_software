"""Keep reference influence coherent across whole drainage-shaped contexts.
REUSE CHECK: F65 complete-group placement and source-guided tree, S19 routing.
The donor's measured 70x70 sample area defines composition support, not geology.
No rectangular elevation stamps, new noise, amplitude gain or new references.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v65.py').read_text(encoding='utf-8')
s=s.replace('floor_cache=None,floor_epochs=None):','floor_cache=None,floor_epochs=None,reference_influence=None):',1)
s=s.replace('            b=banks[t];f=features[t];size=counts[t]','            b=banks[t];f=features[t];size=counts[t]\n            if reference_influence is not None and b!=reference_influence[anchor]:continue',1)
s=s.replace('preserve_source_relief=False,minimum_edge_drop_m=None):','preserve_source_relief=False,minimum_edge_drop_m=None,reference_influence=None):',1)
s=s.replace('    h,w=base.shape;directions=', '''    if reference_influence is not None:
        influence=np.asarray(reference_influence)
        if influence.shape!=base.shape or influence.dtype.kind not in 'iu' or np.any((influence[free]<0)|(influence[free]>=len(banks))):raise ValueError('Reference influence registration')
        influence=influence.ravel()
    else:influence=None
    h,w=base.shape;directions=''',1)
s=s.replace('preserve_source_relief,floor_cache,floor_epochs);cursor=stop','preserve_source_relief,floor_cache,floor_epochs,influence);cursor=stop',1)
s=s.replace("    if preserve_source_relief:\n        result['required_source_drops_m']", "    if reference_influence is not None:report['reference_context_rule']='Whole source groups selected within drainage-shaped reference influence contexts; no geological/class boundary or copied tile.'\n    if preserve_source_relief:\n        result['required_source_drops_m']",1)
ast.parse(s);dest=p/'l3_plains_stage_v66.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
t=(p/'_scratch/earth_target_branch_placement_20261101_v8.py').read_text(encoding='utf-8').replace('l3_plains_stage_v61','l3_plains_stage_v66').replace('target_group_scales_20261101','target_reference_context_20261101')
t=t.replace('arrays,plan=F.plan_earth_target_branches(','''from numba import njit
import cearoi_route_v3 as R
with np.load(ev/'source_route_capacity_20261101/routing_witness.npz') as stored:routing=stored['receivers']
topological,acyclic=njit(cache=False)(R.kahn_order.py_func)(routing.ravel(),valid.ravel());assert acyclic
@njit(cache=False)
def partition_contexts(order,receiver,free,support_cells):
    mass=free.astype(np.int64);cuts=np.zeros(len(free),np.bool_);labels=np.full(len(free),-1,np.int32);count=0
    for i in order:
        if not free[i]:continue
        q=receiver[i]
        if mass[i]>=support_cells or not free[q]:cuts[i]=True
        else:mass[q]+=mass[i]
    for j in range(len(order)-1,-1,-1):
        i=order[j]
        if not free[i]:continue
        if cuts[i]:labels[i]=count;count+=1
        else:labels[i]=labels[receiver[i]]
    return labels,count
support_cells=banks[0]['height_m'].size;assert all(b['height_m'].size==support_cells for b in banks)
labels,regions=partition_contexts(topological,routing.ravel(),free.ravel(),support_cells)
sizes=np.bincount(labels[free.ravel()],minlength=regions);assign=np.full(regions,-1,np.int32);used=np.zeros(len(banks),np.int64)
for region in np.argsort(-sizes,kind='stable'):
    bi=int(np.argmin(used));assign[region]=bi;used[bi]+=sizes[region]
influence=np.full(base.size,-1,np.int16);influence[free.ravel()]=assign[labels[free.ravel()]];influence=influence.reshape(base.shape)
with (out/'reference_influence.npz').open('xb') as f:np.savez_compressed(f,reference_influence=influence,region_labels=labels.reshape(base.shape));f.flush();os.fsync(f.fileno())
save('REFERENCE_CONTEXT.json',dict(status='COMPOSITION_INFLUENCE_NOT_GEOGRAPHY',regions=regions,source_support_cells=support_cells,reference_context_area_km2=support_cells*.075**2,region_cell_percentiles=np.percentile(sizes,[0,50,90,100]).tolist(),per_reference_cells=used.tolist(),payload_sha256=sha(out/'reference_influence.npz'),routing_sha256=sha(ev/'source_route_capacity_20261101/routing_witness.npz')))
arrays,plan=F.plan_earth_target_branches(''')
t=t.replace('group_priority="scale_passes",observer=','group_priority="scale_passes",reference_influence=influence,observer=')
u=(p/'_scratch/earth_target_branch_assembly_20261101_r6.py').read_text(encoding='utf-8').replace('l3_plains_stage_v61','l3_plains_stage_v66').replace('target_group_scales_20261101','target_reference_context_20261101')
for name,code in [('earth_target_branch_placement_20261101_v13.py',t),('earth_target_branch_assembly_20261101_r11.py',u)]:
 ast.parse(code);dest=p/'_scratch'/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==code
 else:dest.write_text(code,encoding='utf-8')
 print(name)
