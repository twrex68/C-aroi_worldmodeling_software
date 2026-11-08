"""Connected regional-profile qualification, no surface or terrain attempt.
REUSE CHECK: F124 quantified objective and saved registered whole-course
geometry; same accepted six source units, physical anchor, source26 metric.
Remove the diagnosed hard bed-order inequality, retain confluence breaks,
and keep hydraulic admission separate. No Earth reconstruction or new bank.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'connected_soft_profile_20261107_r2';work=ev/'_w_csp_20261107_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import subprocess; subprocess.run([sys.executable,'-B',str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v125.py')],check=True,stdout=log,stderr=log)
 import l3_plains_stage_v125 as F
 import cearoi_s12_sheet_geom_v3 as G
 prop=ev/'production_receiving_arrangement_20261107';comp=read(prop/'COMPOSITION.json');inp=read(prop/'INPUTS.json');refs=[u['reference_id'] for u in comp['units']]
 gp=ev/'production_receiving_profile_qualification_20261107/geometry_and_witness.npz';sm=read(ev/'production_receiving_sampling_20261107/INPUTS.json');y0,y1,x0,x1=sm['window_yxyx'];frame=read(ev/'production_single_support_20261103/READBACK.json')['frame'];metric=G.sheet_geom('lp',frame=frame).geom_grid(np.arange(y0,y1),np.arange(x0,x1))
 with np.load(gp) as f:r=f['receiver'].ravel();selected=f['selected'];z=f['source_height_m'];anchor=int(f['anchor_flat_index']);end=int(f['known_end_flat_index'])
 ids=np.flatnonzero(selected);lookup=np.full(z.size,-1);lookup[ids]=np.arange(len(ids));rr=np.where(r[ids]>=0,lookup[np.maximum(r[ids],0)],-1);assert len(np.flatnonzero(rr<0))==1
 edges=np.flatnonzero(rr>=0);p=ids[edges];q=ids[rr[edges]];dy=q//z.shape[1]-p//z.shape[1];dx=q%z.shape[1]-p%z.shape[1];length=np.zeros(len(ids));length[edges]=1000*np.hypot(dy*metric['gyy'].ravel()[p]+dx*metric['gyx'].ravel()[p],dy*metric['gxy'].ravel()[p]+dx*metric['gxx'].ravel()[p])
 raw=z.ravel()[ids];yy,solve=F.qualify_earth_longitudinal_profile(raw,rr,length,{int(lookup[anchor]):inp['anchor_height_m']},refs,quantile=.5,smoothing_k=5.,grid_spacing_m=25.,monotone=False,seconds_limit=90.,junction_policy='separate_reaches')
 assert yy[lookup[anchor]]==inp['anchor_height_m'] and not solve['monotone'];payload=dict(indices=ids,receiver=rr,raw_m=raw,soft_guide_m=yy,edge_length_m=length,anchor_index=lookup[anchor],known_end_index=lookup[end],window_yxyx=sm['window_yxyx'])
 with np.load(prop/'branch_graph.npz') as f:g={k:f[k] for k in f.files}
 with np.load(ev/'production_receiving_observations_20261107/target_guidance.npz') as f:xy=f['target_xy_m']
 ddy=abs(float(np.diff(xy[:,0,1]).mean()));ddx=np.diff(xy[:,:,0],axis=1).mean(1);ay,ax=inp['anchor_yx']
 def index(points):
  py=ay+points[:,0]*25/ddy-y0;px=ax+points[:,1]*25/np.interp(py,np.arange(len(ddx)),ddx)-x0;ii=lookup[np.ravel_multi_index(np.rint(np.c_[py,px]).astype(int).T,z.shape)];assert (ii>=0).all();return ii
 def longest(h,d):
  near=abs(np.diff(h)/np.diff(d))<=1e-5;best=run=0.
  for flag,span in zip(near,np.diff(d)):run=run+span if flag else 0.;best=max(best,run)
  return float(best)
 comparison=read(ev/'river_profile_qualification_20261107/READBACK.json');rows=[]
 with np.load(ev/'river_profile_qualification_20261107/profiles.npz') as f:original={k:f[k] for k in f.files}
 for u in comp['units']:
  key=u['reference_id'];native=original[key+'_native_indices'];allids=np.flatnonzero(g['unit_ids']==u['unit_id']);mapping={int(g['source_indices'][i]):i for i in allids};nodes=np.array([mapping[int(v)] for v in native]);ii=index(g['coordinates_yx'][nodes]);d=original[key+'_distance_m'];before=raw[ii];after=yy[ii];error=after-before
  payload[key+'_indices']=ii;payload[key+'_distance_m']=d;payload[key+'_raw_m']=before;payload[key+'_soft_m']=after;rows.append(dict(id=key,nodes=len(ii),maximum_change_m=float(np.max(abs(error))),median_change_m=float(np.median(abs(error))),longest_near_flat_m=longest(after,d),raw_longest_near_flat_m=longest(before,d),uphill_edges=int((np.diff(after)>1e-6).sum()),regional_drop_before_m=float(before[0]-before[-1]),regional_drop_after_m=float(after[0]-after[-1])))
 ii=index(np.array(comp['receiving_context']['coordinates_yx']));d=original['receiving_distance_m'];payload.update(receiving_indices=ii,receiving_distance_m=d,receiving_raw_m=raw[ii],receiving_soft_m=yy[ii]);receiving=dict(nodes=len(ii),longest_near_flat_m=longest(yy[ii],d),maximum_change_m=float(np.max(abs(yy[ii]-raw[ii]))),uphill_edges=int((np.diff(yy[ii])>1e-6).sum()),physical_anchor_exact=yy[ii[0]]==inp['anchor_height_m'],known_end_not_held=True)
 with (out/'profile_guidance.npz').open('xb') as f:np.savez_compressed(f,**payload);f.flush();os.fsync(f.fileno())
 save('READBACK.json',dict(status='CONNECTED_SOFT_PROFILE_REQUIRES_DETAIL_REVIEW_NOT_HYDRAULIC_ADMISSION',solve=solve,source_geometry_sha256=sha(gp),payload_sha256=sha(out/'profile_guidance.npz'),references=rows,receiving=receiving,soft_guidance_only=True,all_valley_and_ridge_surface_arrays_unchanged=True,terrain_attempts=0,layouts=0,limitations=['These node values must not become exact authored bed constraints.','No strict bed-order constraint; water volume, complete banks, connected pool hierarchy and continuation still must pass.','Original source/target topology is guidance, not mandatory river locations or water acceptance.','This does not fix or accept the old candidate6 deep depression.']))
 print(json.dumps(dict(nodes=len(ids),solve=solve,references=rows,receiving=receiving),default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist()),flush=True)
