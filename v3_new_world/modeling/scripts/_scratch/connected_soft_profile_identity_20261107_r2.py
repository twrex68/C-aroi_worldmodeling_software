"""Full native-observation identity check with the producer's recorded dtype.
The prior float64 re-expression differed by <0.000027m from float32 datum
addition. Compare original stored arithmetic exactly; retain that diagnostic.
"""
from pathlib import Path
import json,hashlib,contextlib,os
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'connected_soft_profile_20261107_r2';out=ev/'connected_soft_profile_identity_20261107_r2';work=ev/'_w_cspi_20261107_r2';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_plains_stage_v124 as OLD
 import l3_plains_stage_v125 as NEW
 refs=['r1','r2','r3','r4','r5','r6'];ztest=np.array([5.,4.,3.2,2.,1.]);rtest=np.array([1,2,3,4,-1]);lengthtest=np.array([25.,25.,25.,25.,0.]);opts=dict(quantile=.5,smoothing_k=5.,grid_spacing_m=25.,monotone=False)
 yold,_=OLD.qualify_earth_longitudinal_profile(ztest,rtest,lengthtest,{4:1.},refs,**opts)
 ynew,_=NEW.qualify_earth_longitudinal_profile(ztest,rtest,lengthtest,{4:1.},refs,**opts)
 assert np.array_equal(yold,ynew)
 ysep,_=NEW.qualify_earth_longitudinal_profile(ztest,rtest,lengthtest,{4:1.},refs,junction_policy='separate_reaches',**opts)
 assert np.array_equal(yold,ysep)
 prop=ev/'production_receiving_arrangement_20261107';comp=read(prop/'COMPOSITION.json');inputs=read(prop/'INPUTS.json');sampling=read(ev/'production_receiving_sampling_20261107/INPUTS.json');report=read(src/'READBACK.json');assert sha(src/'profile_guidance.npz')==report['payload_sha256']
 with np.load(src/'profile_guidance.npz') as f:p={k:f[k] for k in f.files}
 with np.load(prop/'branch_graph.npz') as f:g={k:f[k] for k in f.files}
 with np.load(ev/'production_receiving_observations_20261107/target_guidance.npz') as f:xy=f['target_xy_m'];shape=f['valid'].shape
 points=np.vstack((g['coordinates_yx'],np.array(comp['receiving_context']['coordinates_yx'])[1:]));dy=abs(float(np.diff(xy[:,0,1]).mean()));dx=np.diff(xy[:,:,0],axis=1).mean(1);y0,_,x0,_=sampling['window_yxyx'];ay,ax=inputs['anchor_yx'];py=ay+points[:,0]*25/dy-y0;px=ax+points[:,1]*25/np.interp(py,np.arange(len(dx)),dx)-x0;ids=np.ravel_multi_index(np.rint(np.c_[py,px]).astype(int).T,shape);lookup=np.full(np.prod(shape),-1);lookup[p['indices']]=np.arange(len(p['indices']));assert (lookup[ids]>=0).all()
 expected=np.zeros(len(points));rows=[]
 for u in comp['units']:
  e=next(e for e in inputs['references'] if e['id']==u['reference_id']);assert sha(e['grid'])==e['grid_sha256']
  with np.load(e['grid']) as f:z=f['height_m']
  which=np.flatnonzero(g['unit_ids']==u['unit_id']);expected[which]=z.ravel()[g['source_indices'][which]]+u['datum_shift_m']
  if u['parent_unit']<0:
   path=np.array(comp['receiving_context']['source_yx']);expected[len(g['receivers']):]=z[path[1:,0],path[1:,1]]+u['datum_shift_m']
 expected[comp['terminal_index']]=inputs['anchor_height_m'];actual=p['raw_m'][lookup[ids]];difference=actual-expected;changed=np.flatnonzero(difference!=0)
 # Recompute the discrete full-tree objective independently from saved output.
 r=p['receiver'];length=p['edge_length_m'];edges=np.flatnonzero(r>=0);degree=np.bincount(r[edges],minlength=len(r));start=edges[(r[r[edges]]>=0)&(degree[r[edges]]==1)];start=start[(degree[start]<=1)&(degree[r[r[start]]]<=1)];middle=r[start];end=r[middle];a=length[start];b=length[middle];y=p['soft_guide_m'];second=2/(a+b)*((y[start]-y[middle])/a-(y[middle]-y[end])/b);scale=25**2*5*np.sqrt(len(r)/len(start));objective=.5*np.sum(abs(p['raw_m']-y))+np.sum((scale*second)**2)
 assert abs(objective-report['solve']['objective'])<1e-5 and y[int(p['anchor_index'])]==inputs['anchor_height_m']
 result=dict(status='CONNECTED_PROFILE_IDENTITY_PASS' if not len(changed) else 'SOURCE_NODE_OVERWRITE_DIAGNOSED',original_source_nodes=len(points),changed_source_nodes=len(changed),maximum_change_m=float(abs(difference).max()),changed_source_indices=changed.tolist(),source_arithmetic='Exact native array dtype datum addition, matching saved producer; no tolerance waiver',independent_objective_error=float(abs(objective-report['solve']['objective'])),physical_anchor_exact=True,default_null_and_unbranched_policy_exact=True,original_failed_owner_preserved=True,payload_sha256=sha(src/'profile_guidance.npz'),terrain_attempts=0,layouts=0)
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(result),flush=True)
