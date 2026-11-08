"""Qualify combined guide geometry, longitudinal feasibility and bank support.
REUSE CHECK: F121 raster registration, existing forest certificates, F122
receiving course and approved larger-bank data. These are numerical proofs,
never terrain, fixed source rivers or reconstruction of missing Earth beds.
"""
from pathlib import Path
import os,json,hashlib,contextlib,traceback,sys
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_receiving_observations_20261107';proposal=ev/'production_receiving_arrangement_20261107';out=ev/'production_receiving_profile_qualification_20261107';work=ev/'_w_prpq_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_plains_stage_v123 as F
 report=read(src/'READBACK.json');assert sha(src/'target_guidance.npz')==report['payload_sha256']
 comp=read(proposal/'COMPOSITION.json');inputs=read(proposal/'INPUTS.json');sampling=read(ev/'production_receiving_sampling_20261107/INPUTS.json')
 with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
 with np.load(proposal/'branch_graph.npz') as f:g={k:f[k] for k in f.files}
 course=np.asarray(comp['receiving_context']['coordinates_yx']);native_course=np.asarray(comp['receiving_context']['source_yx']);anchor_node=comp['terminal_index'];points=np.vstack((g['coordinates_yx'],course[1:]));recv=np.r_[g['receivers'],np.arange(len(g['receivers'])+1,len(points)+1)];recv[anchor_node]=len(g['receivers']);recv[-1]=-1
 # Register the existing accepted physical arrangement, including the known
 # downstream context, on actual source26 row spacing.
 y0,y1,x0,x1=sampling['window_yxyx'];ay,ax=inputs['anchor_yx'];xy=d['target_xy_m'];dy=abs(float(np.diff(xy[:,0,1]).mean()));dx=np.diff(xy[:,:,0],axis=1).mean(1)
 py=ay+points[:,0]*25/dy-y0;px=ax+points[:,1]*25/np.interp(py,np.arange(len(dx)),dx)-x0;mapped=np.column_stack((py,px))
 r,selected,registration=F.register_earth_course_graph(mapped,recv,d['valid'],len(points)-1)
 ids=np.ravel_multi_index(np.rint(mapped).astype(int).T,d['valid'].shape);node_height=np.zeros(len(points));banks={}
 for u in comp['units']:
  e=next(e for e in inputs['references'] if e['id']==u['reference_id']);assert sha(e['grid'])==e['grid_sha256']
  with np.load(e['grid']) as f:z=f['height_m']
  banks[u['unit_id']]=z;which=np.flatnonzero(g['unit_ids']==u['unit_id']);node_height[which]=z.ravel()[g['source_indices'][which]]+u['datum_shift_m']
 root_unit=next(u for u in comp['units'] if u['parent_unit']<0);root_z=banks[root_unit['unit_id']];course_height=root_z[native_course[:,0],native_course[:,1]]+root_unit['datum_shift_m'];node_height[anchor_node]=inputs['anchor_height_m'];node_height[len(g['receivers']):]=course_height[1:]
 base=d['seed'].copy();base.ravel()[ids]=node_height
 for i,j,mid in registration['inserted_links']:
  a,b=mapped[i],mapped[j];yx=np.array(divmod(mid,base.shape[1]));t=np.clip(np.dot(yx-a,b-a)/np.dot(b-a,b-a),0,1);base.ravel()[mid]=(1-t)*node_height[i]+t*node_height[j]
 anchor=ids[anchor_node];end=ids[-1];free=selected.copy();free.ravel()[[anchor,end]]=False
 witness,edges,drops,proof=F.prescribed_forest_witness(base,base,d['valid'],free,r)
 assert witness is not None
 required=np.zeros(base.shape);linked=np.flatnonzero(r.ravel()>=0);required.ravel()[linked]=np.maximum(base.ravel()[linked]-base.ravel()[r.ravel()[linked]],0)
 positive,pe,pd,positive_proof=F.prescribed_forest_witness(base,base,d['valid'],free,r,minimum_edge_drop_m=required)
 course_drop=np.diff(course_height)*-1;uphill=course_drop<0;flat=(witness.ravel()[edges[:,0]]-witness.ravel()[edges[:,1]])<.001
 # Known source support around the receiving path, using the same approved
 # source masks. Widths are reported observations, never a universal bank rule.
 e=next(e for e in inputs['references'] if e['id']==root_unit['reference_id'])
 with np.load(e['binding']) as f:eligible=f['eligible']
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water=f[root_unit['reference_id']+'_mapped_water']
 clearance=ndimage.distance_transform_edt(eligible&~water,sampling=25.)[native_course[:,0],native_course[:,1]]
 target_clearance=ndimage.distance_transform_edt(d['valid'],sampling=min(dy,float(dx.min()))).ravel()[ids[len(g['receivers']):]]
 results=dict(status='COMBINED_GEOMETRY_AND_PROFILE_DIAGNOSIS_NOT_TERRAIN',registration=registration,strict_order=proof,positive_source_drop_test=positive_proof,near_epsilon_witness_edges=int(flat.sum()),native_receiving_uphill_edges=int(uphill.sum()),native_receiving_total_uphill_m=float(-course_drop[uphill].sum()),native_receiving_net_drop_m=float(course_height[0]-course_height[-1]),known_source_receiving_clearance_m_quantiles=np.quantile(clearance,[0,.05,.5,1]).tolist(),target_receiving_observation_clearance_m_quantiles=np.quantile(target_clearance,[0,.05,.5,1]).tolist(),physical_anchor_height_m=float(base.ravel()[anchor]),last_known_source_height_m=float(base.ravel()[end]),last_known_source_endpoint_is_authored=False,terrain_attempts=0,layouts=0,limitations=['Both endpoints are held only for this numerical source-compatibility diagnostic; last observed source endpoint is not an approved target exit.','The source-positive-drop certificate is a diagnostic bound, not an adopted terrain slope rule.','Bank width, natural profile forms, actual D8/Dinf, onward receiving terrain and novelty remain unqualified.'])
 save('READBACK.json',results)
 with (out/'geometry_and_witness.npz').open('xb') as f:np.savez_compressed(f,receiver=r,selected=selected,source_height_m=base,witness_m=witness,required_positive_drop_m=required,anchor_flat_index=anchor,known_end_flat_index=end);f.flush();os.fsync(f.fileno())
 print(json.dumps({k:v for k,v in results.items() if k!='registration'}),flush=True)
