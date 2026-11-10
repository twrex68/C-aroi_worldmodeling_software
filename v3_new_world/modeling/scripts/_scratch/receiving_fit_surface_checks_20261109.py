"""Read-only post-acceptance checks on the saved attempt-7 surface (r5).
REUSE CHECK: connected_bank_water_inventory_20261107 depression/area method;
the saved bank observations (same window, kansas_west source datum with the
composition's datum shift); comparisons.npz per-source pairs from the saved
independent readback. No fitting, shaping, water acceptance or terrain
attempt. Flat-reach and containment numbers are diagnostics, not cutoffs.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_fit_surface_checks_20261109';work=ev/'_w_rfsc_20261109';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import cearoi_s12_sheet_geom_v3 as G
 fit=ev/'receiving_join_fit_20261108_r5';fr=read(fit/'READBACK.json');fi=read(fit/'INPUTS.json')
 check=ev/'receiving_join_fit_readback_20261108';cr=read(check/'READBACK.json')
 assert sha(fit/'fitted.npz')==fr['payload_sha256']==cr['fit_sha256'] and sha(check/'comparisons.npz')==cr['comparison_sha256']
 with np.load(fit/'fitted.npz') as f:z=f['height_m'];valid=f['valid'];fixed=f['authored_fixed']
 comp=np.load(check/'comparisons.npz');depth=comp['spill_depth_m'];assert np.array_equal(comp['fitted'],z) and np.array_equal(comp['valid'],valid)
 frame=read(ev/'production_single_support_20261103/READBACK.json')['frame'];y0,y1,x0,x1=fi['window_yxyx']
 geom=G.sheet_geom('lp',frame=frame);yy,xx=np.meshgrid(np.arange(y0,y1,dtype=float),np.arange(x0,x1,dtype=float),indexing='ij')
 lat,lon,area_km2=geom.forward_cells(yy.ravel(),xx.ravel());area=(area_km2*1e6).reshape(z.shape);lat=lat.reshape(z.shape);lon=lon.reshape(z.shape)
 # 1. Depression geometry on the accepted r5 surface, with the per-stage
 # connected-pool demonstration the transient kernel requires.
 labels,n=ndimage.label(depth>1e-7,np.ones((3,3),bool));records=[]
 for i,sl in enumerate(ndimage.find_objects(labels),1):
  if sl is None:continue
  sly=slice(max(sl[0].start-1,0),min(sl[0].stop+1,z.shape[0]));slx=slice(max(sl[1].start-1,0),min(sl[1].stop+1,z.shape[1]))
  m=labels[sly,slx]==i;zc=z[sly,slx];rim=ndimage.binary_dilation(m,structure=np.ones((3,3),bool))&~m
  level=zc[m]+depth[sly,slx][m];spread=float(np.ptp(level));spill=float(level.max());capacity=float(np.sum(depth[sly,slx][m]*area[sly,slx][m]))
  touch=bool(np.any(rim&~valid[sly,slx]));sill=int(np.sum(rim&valid[sly,slx]&(zc<=spill+1e-6)))
  rec=dict(label=i,cells=int(m.sum()),area_m2=float(area[sly,slx][m].sum()),capacity_to_spill_m3=capacity,maximum_depth_m=float(depth[sly,slx][m].max()),spill_height_m=spill,spill_level_spread_m=spread,bank_support_censored=touch,authored_fixed_cells=int((m&fixed[sly,slx]).sum()),sill_contacts=sill,level_pool_geometry_exact=spread<1e-5)
  if spread<1e-5:
   levels=np.linspace(float(zc[m].min()),spill,17);vol=np.array([np.sum(np.maximum(0.,h-zc[m])*area[sly,slx][m]) for h in levels]);wet=np.array([float(area[sly,slx][m&(zc<h)].sum()) for h in levels])
   assert np.all(np.diff(vol)>=0) and abs(vol[-1]-capacity)<.1
   parts=[int(ndimage.label(m&(zc<h),np.ones((3,3),bool))[1]) for h in levels[1:]]
   rec['storage_curve']=dict(level_m=levels.tolist(),volume_m3=vol.tolist(),wet_area_m2=wet.tolist())
   rec['stage_connected']=all(p<=1 for p in parts);rec['maximum_stage_parts']=max(parts)
  records.append(rec)
 records.sort(key=lambda r:-r['maximum_depth_m'])
 with (out/'depressions.npz').open('xb') as f:np.savez_compressed(f,labels=labels.astype(np.int32),spill_depth_m=depth);f.flush();os.fsync(f.fileno())
 save('DEPRESSION_GEOMETRY.json',dict(status='SAVED_R5_STORAGE_GEOMETRY_NOT_WATER_ACCEPTANCE',components=records,total_capacity_m3=float(np.sum(depth*area)),cells_below_spill=int((depth>1e-7).sum()),stage_connected_count=sum(1 for r in records if r.get('stage_connected')),exact_level_pool_count=sum(1 for r in records if r['level_pool_geometry_exact'])))
 # 2. Bank containment: observed kansas_west sections (shifted to the Cearoi
 # datum by the composition's root shift) against the fitted water line.
 bank=np.load(ev/'connected_bank_water_inventory_20261107/receiving_bank_observations.npz')
 assert list(bank['target_window_yxyx'])==[y0,y1,x0,x1]
 compz=read(ev/'production_receiving_arrangement_20261107/COMPOSITION.json');rootu=next(u for u in compz['units'] if u['parent_unit']<0)
 assert rootu['reference_id']=='kansas_west';shift=float(rootu['datum_shift_m'])
 heights=bank['height_m']+shift;known=bank['known'];off=bank['offset_m'];dist=bank['course_distance_m'];pyx=bank['target_local_yx']
 iy=np.clip(pyx[:,0],0,z.shape[0]-1.001);ix=np.clip(pyx[:,1],0,z.shape[1]-1.001)
 zcrs=ndimage.map_coordinates(z,[iy,ix],order=1,mode='nearest',prefilter=False)
 dcrs=ndimage.map_coordinates(depth,[iy,ix],order=1,mode='nearest',prefilter=False)
 water=zcrs+np.maximum(dcrs,0.)
 left=np.where(known[:,:120],heights[:,:120],-np.inf).max(1);right=np.where(known[:,121:],heights[:,121:],-np.inf).max(1)
 lmar=left-water;rmar=right-water;lcen=~np.isfinite(left);rcen=~np.isfinite(right)
 both=~lcen&~rcen;viol=both&((lmar<=0)|(rmar<=0))
 qs=lambda v:np.quantile(v,[0,.05,.5,.95,1]).tolist()
 containment=dict(nodes=int(len(dist)),observed_both_sides=int(both.sum()),censored_left=int(lcen.sum()),censored_right=int(rcen.sum()),left_margin_m_quantiles=qs(lmar[~lcen]),right_margin_m_quantiles=qs(rmar[~rcen]),nodes_with_nonpositive_margin=int(viol.sum()),violating_node_indices=np.flatnonzero(viol).tolist(),course_in_pool_nodes=int((dcrs>1e-7).sum()),datum_shift_m=shift)
 # 3. Flat reaches along the fitted course (diagnostic bands, no cutoff).
 ds=np.diff(dist);drop=-np.diff(zcrs);slope=drop/ds
 flat=np.abs(slope)<1e-3;lens=[];start=None
 for idx,f_ in enumerate(np.r_[flat,False]):
  if f_ and start is None:start=idx
  elif not f_ and start is not None:lens.append(float(ds[start:idx].sum()));start=None
 flats=dict(course_length_m=float(dist[-1]),mean_slope_m_per_m=float(drop.sum()/dist[-1]),adverse_steps=int((drop<-1e-6).sum()),maximum_adverse_rise_m=float(max(0.,-drop.min())),flat_steps_below_1mm_per_m=int(flat.sum()),flat_run_count=len(lens),longest_flat_run_m=float(max(lens) if lens else 0.),total_flat_length_m=float(sum(lens)),slope_m_per_m_quantiles=qs(slope))
 save('BANK_CONTAINMENT.json',dict(status='OBSERVED_SECTION_CONTAINMENT_DIAGNOSIS_NOT_BANK_ACCEPTANCE',containment=containment,flat_reaches=flats))
 # 4. Repetition/no-copy: fitted against each mapped source (datum removed);
 # each source appears once in this arrangement by construction.
 ids=[u['reference_id'] for u in compz['units']];rep=[]
 for rid in ids:
  s=comp[rid+'_source'];m=comp[rid+'_owner']&valid
  d=(z-s)[m];datum=float(d.mean());e=d-datum
  exact=np.zeros(z.shape,bool);exact[m]=np.abs(e)<0.01
  lab2,_=ndimage.label(exact,np.ones((3,3),bool));patch=int(np.bincount(lab2.ravel())[1:].max()) if lab2.max() else 0
  rep.append(dict(reference_id=rid,owned_cells=int(m.sum()),datum_m=datum,datum_removed_rms_m=float(np.sqrt(np.mean(e**2))),maximum_abs_difference_m=float(np.abs(e).max()),cells_within_1cm=int((np.abs(e)<0.01).sum()),largest_connected_1cm_patch_cells=patch,exact_copy=bool(np.abs(e).max()<1e-6)))
 save('REPETITION.json',dict(status='SOURCE_COPY_DIAGNOSIS_NOT_FINAL_NOVELTY_ACCEPTANCE',sources=rep,single_use_per_source=bool(len(set(ids))==len(ids)),composition_identity_check=compz['root_and_attachment_identities_not_repeated'],prior_arrangements_checked=compz['prior_arrangements_checked']))
 report=dict(status='R5_SURFACE_CHECKS_SAVED',fit_sha256=fr['payload_sha256'],depression_components=int(n),deepest=records[0]['maximum_depth_m'] if records else 0.,stage_connected=sum(1 for r in records if r.get('stage_connected')),exact_level_pool=sum(1 for r in records if r['level_pool_geometry_exact']),containment=containment,flat_reaches=flats,repetition=rep,depressions_sha256=sha(out/'depressions.npz'),terrain_attempts=0,layouts=0,
  limitations=['Observed max-bank margins use data coverage widths, not proven natural bank crests.','Pool water lines here are spill envelopes, not solved water; actual levels come from the forcing-bound interpretation.','1 cm agreement bands and 1 mm/m flat bands are reporting bands, not acceptance cutoffs.','Single-window diagnostics; whole-sheet novelty and cross-region repetition remain open.'])
 save('READBACK.json',report);print(json.dumps({k:report[k] for k in ('status','depression_components','deepest','stage_connected','exact_level_pool')}),flush=True)
 print(json.dumps(containment),flush=True);print(json.dumps(flats),flush=True)
 for r in rep:print(json.dumps(r),flush=True)
