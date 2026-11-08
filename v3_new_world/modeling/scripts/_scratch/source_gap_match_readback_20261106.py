"""Independent complete-contact/profile check before any third reconstruction.
REUSE CHECK: S27 raw drainage, F108 prescribed_forest_witness and accepted
observed sections; no fit or target hidden terrain read. Numerical witness is
a feasibility certificate, never a source of production morphology.
"""
from pathlib import Path
import json,hashlib,os
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_match_readback_20261106';work=ev/'_w_sgmrb_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_source_support_v27 as S
import l3_plains_stage_v108 as F
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
cases=read(ev/'source_gap_screen_20261106/READBACK.json')['references'];guides=read(ev/'source_gap_connections_20261106/READBACK.json')['references'];matching=read(ev/'source_gap_connected_matching_20261106/READBACK.json');rows=[]
for match in matching['references']:
 c=next(c for c in cases if c['id']==match['id']);guide=next(g for g in guides if g['id']==c['id']);best=match['best']
 if best is None:rows.append(dict(id=c['id'],status=match['status'],fit_performed=False));continue
 with np.load(c['observations']) as f:z=f['height_m'];obs=f['observed']
 donor=next(d for d in cases if d['id']==best['reference_id']);assert sha(donor['truth'])==best['source_sha256']
 with np.load(donor['truth']) as f:source=np.rot90(f['height_m'],best['quarter_turn']);valid=np.rot90(f['truth_valid'],best['quarter_turn']) if 'truth_valid' in f.files else np.ones(source.shape,bool)
 h,w=z.shape;dh,dw=source.shape;dy,dx=best['source_shift_yx'];unknown=~obs;yy,xx=np.nonzero(ndimage.binary_dilation(unknown,np.ones((3,3),bool),iterations=2));assert valid[yy+dy,xx+dx].all();seed=np.where(obs,z,0.).astype(float);seed[yy,xx]=source[yy+dy,xx+dx];sections=[]
 for section in guide['sections']:
  p=np.array(section['section_yx'][0]);y=p[:,0]+dy;x=p[:,1]+dx;iy=np.floor(y).astype(int);ix=np.floor(x).astype(int);fy=y-iy;fx=x-ix;values=np.zeros(len(p))
  for uy,ux,weight in ((0,0,(1-fy)*(1-fx)),(0,1,(1-fy)*fx),(1,0,fy*(1-fx)),(1,1,fy*fx)):
   assert valid[iy+uy,ix+ux].all();values+=source[iy+uy,ix+ux]*weight
  measured=np.array(section['height_m'][0]);a=measured-measured[len(measured)//2];b=values-values[len(values)//2];sections.append(dict(width_m=section['receipt']['width_m'],measured_span_m=float(np.ptp(a)),donor_span_m=float(np.ptp(b)),span_ratio=float(np.ptp(b)/np.ptp(a)),profile_rmse_m=float(np.sqrt(np.mean((b-a)**2))),profile_correlation=float(np.corrcoef(a,b)[0,1]),measured_values_m=a.tolist(),donor_values_m=b.tolist()))
 def metric(shape):return {k:np.full(shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()}
 source_raw=S.raw_drainage_transfer(source,valid,metric(source.shape));target_raw=S.raw_drainage_transfer(z,obs,metric(z.shape));r=target_raw['receivers'].copy();uy,ux=np.nonzero(unknown);q=source_raw['receivers'][uy+dy,ux+dx];inside=q>=0;sy,sx=np.divmod(np.maximum(q,0),dw);ty,tx=sy-dy,sx-dx;inside &= (ty>=0)&(ty<h)&(tx>=0)&(tx<w);r[uy,ux]=np.where(inside,ty*w+tx,-1)
 for connection in best['connections']:
  path=np.array([connection['entry_yx']]+connection['source_path_yx']+[connection['exit_yx']]);ids=np.ravel_multi_index(path.T,z.shape);srcids=(path[:,0]+dy)*dw+path[:,1]+dx;assert np.array_equal(source_raw['receivers'].ravel()[srcids[:-1]],srcids[1:]);assert np.all(np.diff(source.ravel()[srcids])<0);assert z[tuple(path[0])]>z[tuple(path[-1])];r.ravel()[ids[:-1]]=ids[1:]
 allvalid=np.ones(z.shape,bool);base=np.where(obs,z,0.).astype(float);shift=float(np.median(z[yy[obs[yy,xx]],xx[obs[yy,xx]]]-seed[yy[obs[yy,xx]],xx[obs[yy,xx]]]));proposal=seed+shift;proposal[obs]=z[obs]
 try:witness,edges,drops,proof=F.prescribed_forest_witness(base,proposal,allvalid,unknown,r)
 except ValueError as exc:proof=dict(status='FOREST_REJECTED',reason=str(exc));witness=None
 nodes=np.arange(z.size);linked=r.ravel()>=0;nodes[linked]=r.ravel()[linked]
 for _ in range(z.size.bit_length()+1):nodes=nodes[nodes]
 rim=obs&ndimage.binary_dilation(unknown,np.ones((3,3),bool));ports=np.array([p['port_yx'] for p in guide['incoming_paths']]);ids=np.ravel_multi_index(ports.T,z.shape);unresolved=rim.ravel()[nodes[ids]]&(r.ravel()[nodes[ids]]<0)
 rows.append(dict(id=c['id'],reference_id=best['reference_id'],sections=sections,independent_selected_paths_exact=True,selected_connection_count=len(best['connections']),all_observed_incoming_contacts=len(ids),incoming_contacts_ending_at_unresolved_gap_rim=int(unresolved.sum()),observed_height_order_proof=proof,fit_performed=False,status='CONNECTED_MATCH_NOT_ADMITTED_AS_TERRAIN',limitations=['Unresolved fringe terminals are missing continuation, not certified natural sinks.','Representative connection feasibility does not preserve every observed branch.','Rigid donor profile mismatch is evidence about this match, not a new geological constraint.']))
with (out/'READBACK.json').open('x') as f:json.dump(dict(status='PREFIT_QUALIFICATION_INCOMPLETE_NO_RECONSTRUCTION',references=rows,method_candidates_used=0,physical_steps=0,terrain_attempts=0,layouts=0),f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps([dict(id=r['id'],status=r['status'],unresolved=r.get('incoming_contacts_ending_at_unresolved_gap_rim'),profile_ratios=[s['span_ratio'] for s in r.get('sections',[])],forest=r.get('observed_height_order_proof',{}).get('status')) for r in rows],indent=2))
