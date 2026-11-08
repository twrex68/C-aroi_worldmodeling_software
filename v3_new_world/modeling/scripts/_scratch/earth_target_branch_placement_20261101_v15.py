"""Bind and independently census complete source units on the actual target.
REUSE CHECK: F45 extends F44, saved target/guard and accepted source inventories.
No terrain height, reference-bank admission, or production completion marker.
"""
import os,json,hashlib,time,ast
from pathlib import Path
import numpy as np
import l3_plains_stage_v68 as F
import l3_plains_stage_v59 as OLD
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'target_gradient_contacts_20261101/placement';out.mkdir();started=time.perf_counter()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,value):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
old={n.name:ast.dump(n) for n in ast.parse(Path(OLD.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)};new={n.name:ast.dump(n) for n in ast.parse(Path(F.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)};assert {k for k,v in old.items() if new[k]!=v}=={'_earth_target_branch_batch','plan_earth_target_branches'}
q=json.loads((ev/'fine_source_support_20261031/QUALIFICATION.json').read_text(encoding='utf-8'));gr=json.loads((ev/'fine_transfer_check_20261031/READBACK.json').read_text(encoding='utf-8'));sr=json.loads((ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json').read_text(encoding='utf-8'))
assert sha(ev/'fine_source_support_20261031/fine_source_support.npz')==q['payload_sha256']==gr['source_sha256'];assert sha(ev/'fine_transfer_check_20261031/transfer_guard.npz')==gr['payload_sha256'];assert sha(sr['source_path'])==sr['source_sha256']
with np.load(ev/'fine_source_support_20261031/fine_source_support.npz') as d:base=d['baseline_m'];floor=d['minimum_m']
with np.load(ev/'fine_transfer_check_20261031/transfer_guard.npz') as d:free=d['allowed'];recv=d['receivers'];terminals=d['terminals'];valid=terminals>=0
assert not np.isnan(floor[free]).any();finite=np.isfinite(floor[free]);floor_record=dict(finite_cells=int(finite.sum()),absent_negative_infinity_cells=int(np.isneginf(floor[free]).sum()),finite_range_m=[float(floor[free][finite].min()),float(floor[free][finite].max())] if finite.any() else None)
banks=[]
with np.load(sr['source_path']) as d,np.load(ev/'branch_profile_20261101/composition/source_bindings.npz') as b:
 for ref in sr['references']:
  ident=ref['id'];banks.append(dict(id=ident,height_m=d[ref['source_key']],labels=b[ident+'_labels'],receivers=b[ident+'_receivers'],step_m=75.,features=ref['inventory']['features']))
from numba import njit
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
arrays,plan=F.plan_earth_target_branches(base,free,recv,banks,'lp:rolling_dendritic:target_branch_20261101',seconds_limit=110.,loop_check="exact_path",cut_correspondence="receiving_neighbour",fixed_height_order=True,group_priority="scale_passes",reference_influence=influence,gradient_contacts=True,observer=lambda e:print(json.dumps(e),flush=True))
with (out/'placement.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
plan.update(source_sha256=q['payload_sha256'],guard_sha256=gr['payload_sha256'],source_inventory_sha256=sha(ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json'),producer_sha256=sha(F.__file__),script_sha256=sha(__file__),payload_sha256=sha(out/'placement.npz'),floor=floor_record,terrain_attempts=0)
save('PLACEMENT.json',plan)
with np.load(out/'placement.npz') as d:assert all(np.array_equal(d[k],v) for k,v in arrays.items())
count=np.zeros(base.shape,np.uint8);w=base.shape[1];uses={b['id']:0 for b in banks};cut_count=0
rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
for i,(ti,row) in enumerate(zip(arrays['chosen_templates'],arrays['placements'])):
 t=plan['templates'][ti];b=banks[t['bank_index']];sy,sx=np.nonzero(b['labels']==t['source_label']);source=np.column_stack((sy,sx));rot=rotations[t['quarter_turn']];anchor,receiving=map(int,row[:2]);ay,ax=divmod(anchor,w);shift=np.array([ay,ax])-np.array(t['source_outlet_yx'])@rot.T;points=source@rot.T+shift;y,x=points[:,0],points[:,1];ids=y*w+x
 assert np.all(free[y,x]);assert max(abs(anchor//w-receiving//w),abs(anchor%w-receiving%w))==1
 assert np.all(arrays['node_owner'][y,x]==i+1);count[y,x]+=1;uses[b['id']]+=len(ids)
 dest=b['receivers'][sy,sx];dy,dx=np.divmod(dest,b['height_m'].shape[1]);target=np.column_stack((dy,dx))@rot.T+shift;target_ids=target[:,0]*w+target[:,1];inside=arrays['node_owner'].ravel()[target_ids]==i+1
 assert np.sum(~inside)==1 and target_ids[~inside][0]==receiving;cut_count+=1
assert np.array_equal(count>0,arrays['node_owner']>0) and count.max()<=1 and uses==plan['per_reference_cells']
# Compare the actual complete mixed source/target routing to every saved terminal.
routes=arrays['prescribed_target_receivers'].ravel();ends=np.arange(len(routes));linked=routes>=0;ends[linked]=routes[linked]
for _ in range(len(routes).bit_length()+1):
 next_ends=ends[ends]
 if np.array_equal(next_ends,ends):break
 ends=next_ends
assert np.array_equal(ends[valid.ravel()],terminals.ravel()[valid.ravel()])
assert np.array_equal(routes[~free.ravel()],recv.ravel()[~free.ravel()])
# Default replay against the actual previous fixed-interface plan.
null,null_report=F.plan_earth_target_branches(base,free,recv,banks,'lp:rolling_dendritic:target_branch_20261101',seconds_limit=85.,loop_check="exact_path",cut_correspondence="receiving_neighbour",fixed_height_order=True)
with np.load(ev/'target_branch_height_order_20261101_r2/placement/placement.npz') as d:assert all(np.array_equal(null[k],d[k]) for k in d.files)
old_report=json.loads((ev/'target_branch_height_order_20261101_r2/placement/PLACEMENT.json').read_text(encoding='utf-8'));assert all(null_report[k]==old_report[k] for k in null_report if k!='seconds')
save('READBACK.json',dict(status='COMPLETE_SOURCE_UNIT_PLACEMENT_CENSUS_NOT_ADMISSION',complete_anchor_scan=plan['complete_anchor_scan'],units=plan['units'],source_nodes=int(count.sum()),source_cuts=cut_count,per_reference_cells=uses,checks=['all_parent_functions_AST_exact','saved_array_reread','complete_source_node_ownership_once','exact_source_receivers_and_one_real_target_cut','every_valid_terminal_exact_on_mixed_graph','all_fixed_receivers_exact','optional_off_arrays_and_report_exact','no_held_source_nodes'],payload_sha256=plan['payload_sha256'],manifest_sha256=sha(out/'PLACEMENT.json'),seconds=time.perf_counter()-started,terrain_attempts=0))
print(json.dumps(dict(units=plan['units'],source_nodes=int(count.sum()),complete=plan['complete_anchor_scan'])),flush=True)
