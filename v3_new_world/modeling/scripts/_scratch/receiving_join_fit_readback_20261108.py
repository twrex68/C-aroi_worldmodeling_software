"""Independent saved-fit checks for attempt 7 (receiving-aware window, r5 fit).
Byte-faithful re-point of the attempt-6 independent readback: same raw routing,
spill diagnosis, band metrics and identity checks, on the receiving-aware
sampling and the accepted receiving arrangement composition.
REUSE CHECK: S26 raw routing, E4 priority-flood spill diagnosis, F5 v4
source-band metrics, prior registered composition identity checks. Actual
metric/matched source means; no synthetic height target or invented threshold.
"""
from pathlib import Path
import os,json,hashlib,contextlib,time
import numpy as np
from scipy import ndimage
from numba import njit
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';fit=ev/'receiving_join_fit_20261108_r5';src=ev/'receiving_join_sampling_20261108_r2';out=ev/'receiving_join_fit_readback_20261108';work=ev/'_w_rjfr_20261108';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_source_support_v26 as S
 import cearoi_erosion_v4 as E
 import cearoi_erosion_v7 as D
 import cearoi_s12_sheet_geom_v3 as G
 import cearoi_f5_metrics_v4 as M
 r=read(fit/'READBACK.json');assert sha(fit/'fitted.npz')==r['payload_sha256'] and sha(fit/'raw_routing.npz')==r['routing_sha256'];inp=read(fit/'INPUTS.json')
 with np.load(fit/'fitted.npz') as f:z=f['height_m'];valid=f['valid'];fixed=f['authored_fixed'];owner=f['source_owner']
 with np.load(src/'target_guidance.npz') as f:data={k:f[k] for k in f.files}
 with np.load(fit/'raw_routing.npz') as f:saved={k:f[k] for k in f.files}
 y0,y1,x0,x1=inp['window_yxyx'];sr=read(ev/'production_single_support_20261103/READBACK.json');metric=G.sheet_geom('lp',frame=sr['frame']).geom_grid(np.arange(y0,y1),np.arange(x0,x1));raw=S.raw_drainage_transfer(z,valid,metric)
 assert all(np.array_equal(raw[k],saved[k]) for k in raw);anchor=tuple(inp['anchor_yx']);assert z[anchor]==inp['anchor_height_m'] and fixed.sum()==1 and np.array_equal(z[~valid],data['baseline_m'][~valid])
 # Direct independent downhill/link proof; a numerical cut is not an outlet.
 rec=raw['receivers'].ravel();links=np.flatnonzero(valid.ravel()&(rec>=0));assert np.all(z.ravel()[links]>z.ravel()[rec[links]])
 edge=raw['edge'];high=float(z[valid].max()+1000.);bed=np.where(valid,z,high)
 fill=njit(cache=False)(E.fill_epsilon.py_func)(bed,edge|~valid,0.,np.ones(8),False).reshape(z.shape);depth=np.where(valid,fill-z,0.)
 # Zero-epsilon spill heights are diagnosis only; the saved terrain is never
 # filled and arbitrary external receivers are not declared accepted outlets.
 args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
 rr=njit(cache=False)(D.dinf_receivers.py_func)(bed.ravel(),(~valid).ravel(),*args,*z.shape,False,D._F_CDY,D._F_CDX,D._F_DDY,D._F_DDX)
 r1,r2,w1,w2=rr[:4];dinf_pits=valid.ravel()&(((r1<0)|(w1<=0))&((r2<0)|(w2<=0)))
 for receiver,weight in ((r1,w1),(r2,w2)):
  p=np.flatnonzero(valid.ravel()&(receiver>=0)&(weight>0));q=receiver[p];assert valid.ravel()[q].all() and np.all(z.ravel()[p]>z.ravel()[q])
 comp=read(ev/'production_receiving_arrangement_20261107/COMPOSITION.json');rows=[];comparison={};meanstep=float(np.sqrt(np.median(metric['area_km2'][valid])));fitted_nearest=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True);zf=z[tuple(fitted_nearest)]
 for u in comp['units']:
  uid=u['unit_id'];receipt=read(src/('source_%02d.json'%uid));sp=src/('source_%02d.npz'%uid);assert sha(sp)==receipt['payload_sha256']
  with np.load(sp) as f:source=f['sampled_m'][1:-1,1:-1]+u['datum_shift_m']
  known=np.isfinite(source);mask=(owner==uid);safe=ndimage.binary_erosion(mask,np.ones((3,3),bool));nearest=ndimage.distance_transform_edt(~known,return_distances=False,return_indices=True);sfull=source[tuple(nearest)];distance=ndimage.distance_transform_edt(mask)
  bands=[]
  for lo,hi in ((.075,.15),(.15,.3),(.3,.6),(.6,1.2)):
   guard=4*max(hi/meanstep/4,1.5*max(.6,lo/meanstep/4))+1;use=distance>guard
   if not use.any():bands.append(dict(km=[lo,hi],supported_cells=0));continue
   a=M.band_rms(sfull,meanstep,((lo,hi),),use);b=M.band_rms(zf,meanstep,((lo,hi),),use);key=next(iter(a));bands.append(dict(km=[lo,hi],supported_cells=int(use.sum()),source_rms_m=a[key],fitted_rms_m=b[key],ratio=b[key]/a[key] if a[key]>0 else None))
  gx=np.diff(source,axis=1);gy=np.diff(source,axis=0);mx=mask[:,:-1]&mask[:,1:];my=mask[:-1]&mask[1:];a=np.r_[gx[mx],gy[my]];b=np.r_[np.diff(z,axis=1)[mx],np.diff(z,axis=0)[my]]
  source_route=S.raw_drainage_transfer(source,known,metric);spit=(source_route['receivers']<0)&safe;fitted_pit=(raw['receivers']<0)&safe
  correction=z[mask]-source[mask];yy,xx=np.nonzero(mask);design=np.column_stack((np.ones(len(yy)),yy,xx));sa=source[mask]-design@np.linalg.lstsq(design,source[mask],rcond=None)[0];sz=z[mask]-design@np.linalg.lstsq(design,z[mask],rcond=None)[0]
  rows.append(dict(id=u['reference_id'],cells=int(mask.sum()),band_comparisons=bands,gradient_rms_ratio=float(np.sqrt(np.mean(b*b)/np.mean(a*a))),gradient_correlation=float(np.corrcoef(a,b)[0,1]),plane_removed_height_correlation=float(np.corrcoef(sa,sz)[0,1]),datum_removed_height_change_rms_m=float(np.std(correction)),height_correction_range_m=[float(correction.min()),float(correction.max())],strict_source_minima_in_core=int(spit.sum()),strict_fitted_minima_in_core=int(fitted_pit.sum()),fitted_minima_at_same_source_cell=int((spit&fitted_pit).sum()),new_fitted_minima_in_core=int((fitted_pit&~spit).sum())))
  comparison[u['reference_id']+'_source']=source;comparison[u['reference_id']+'_owner']=mask
 comparison.update(fitted=z,valid=valid,owner=owner,spill_depth_m=depth)
 with (out/'comparisons.npz').open('xb') as f:np.savez_compressed(f,**comparison);f.flush();os.fsync(f.fileno())
 # Keep the worst depressions and receiving evidence concrete for diagnosis.
 labels,n=ndimage.label(depth>1e-7,np.ones((3,3),bool));pits=[]
 for lab in range(1,n+1):
  use=labels==lab;ids=np.flatnonzero(use);deep=int(ids[np.argmax(depth.ravel()[ids])]);pits.append(dict(cells=len(ids),area_km2=float(metric['area_km2'][use].sum()),maximum_depth_m=float(depth.ravel()[deep]),deepest_yx=list(np.unravel_index(deep,z.shape)),source_ids=np.unique(owner[use]).tolist()))
 pits.sort(key=lambda p:-p['maximum_depth_m']);ledger=read(ev/'repair25_approved_cycle_20261101.json');a=ledger['profile_repair_review'];assert sha(root/a['surface'])==a['surface_sha256']
 save('READBACK.json',dict(status='SAVED_FIT_DIAGNOSED_NOT_DRAINAGE_ACCEPTED',fit_sha256=r['payload_sha256'],comparison_sha256=sha(out/'comparisons.npz'),actual_grid_window=inp['window_yxyx'],source_differences_and_routing_independently_read=True,protected_anchor_and_accepted_pilot_exact=True,valid_cells=int(valid.sum()),internal_d8_terminals=int(((raw['receivers']<0)&valid&~edge).sum()),internal_dinf_terminals=int((dinf_pits.reshape(z.shape)&~edge).sum()),spill_depression_components=n,maximum_spill_depth_m=float(depth.max()),cells_below_spill=int((depth>1e-7).sum()),deepest_components=pits[:12],references=rows,terrain_attempts=0,layouts=0,limitations=['Source and fitted signatures are deliberately registered: high similarity demonstrates retained morphology AND potential recognizable source copying, not final novelty.','Six different donor identities and different confluences alone do not certify novelty.','Outer support is a numerical observation boundary; receiving terrain remains unqualified.','Spill diagnostics are lower bounds with open observation edges, not prescribed water surfaces or permission to fill terrain.']))
 print(json.dumps(dict(maximum_spill_depth_m=float(depth.max()),pits=pits[:3],references=rows)),flush=True)
