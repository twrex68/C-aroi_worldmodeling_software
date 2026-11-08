"""Read-only production bank/storage and saved-water-input qualification.
REUSE CHECK: candidate6 independent E4 spill depths and source26 routing;
F124 accepted source arrangement/observations; L8 route3/water_balance3.
No Earth-gap reconstruction, new bed, water acceptance or terrain attempt.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,zipfile
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1'
out=ev/'connected_bank_water_inventory_20261107';work=ev/'_w_cbwi_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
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
 fit=ev/'production_connected_fit_20261107';fr=read(fit/'READBACK.json');fi=read(fit/'INPUTS.json');check=ev/'production_connected_fit_readback_20261107';cr=read(check/'READBACK.json')
 assert sha(fit/'fitted.npz')==fr['payload_sha256']==cr['fit_sha256'];assert sha(check/'comparisons.npz')==cr['comparison_sha256']
 with np.load(fit/'fitted.npz') as f:z=f['height_m'];valid=f['valid'];fixed=f['authored_fixed']
 with np.load(check/'comparisons.npz') as f:depth=f['spill_depth_m']
 frame=read(ev/'production_single_support_20261103/READBACK.json')['frame'];y0,y1,x0,x1=fi['window_yxyx'];geom=G.sheet_geom('lp',frame=frame);metric=geom.geom_grid(np.arange(y0,y1),np.arange(x0,x1));area=metric['area_km2']*1e6
 labels,n=ndimage.label(depth>1e-7,np.ones((3,3),bool));edge=valid&~ndimage.binary_erosion(valid,structure=np.ones((3,3),bool));records=[];selected={}
 # Components below the complete connected spill envelope, not individual
 # pit counts. These are capacities to an OPEN support boundary, never proof
 # of its external continuation or a validated seasonal water surface.
 for i,sl in enumerate(ndimage.find_objects(labels),1):
  if sl is None:continue
  mask=labels==i;rim=ndimage.binary_dilation(mask,structure=np.ones((3,3),bool))&~mask;ids=np.flatnonzero(mask);deep=int(ids[np.argmax(depth.ravel()[ids])]);level=z[mask]+depth[mask];spread=float(np.ptp(level));capacity=float(np.sum(depth[mask]*area[mask]));spill=float(level.max());touch=bool(np.any(rim&~valid))
  sill=rim&valid&(z<=spill+1e-6);no_bank=np.flatnonzero(rim&~valid);bank_above=bool(np.all(z[rim&valid]>=spill-1e-6))
  record=dict(label=i,cells=len(ids),area_m2=float(area[mask].sum()),capacity_to_spill_m3=capacity,maximum_depth_m=float(depth[mask].max()),spill_height_m=spill,spill_level_spread_m=spread,bank_support_censored=touch,missing_rim_cells=len(no_bank),authored_fixed_cells=int((mask&fixed).sum()),sill_contacts=int(sill.sum()),rim_at_or_above_spill=bank_above,deepest_local_yx=list(np.unravel_index(deep,z.shape)),level_pool_geometry_exact=spread<1e-5)
  if spread<1e-5:
   levels=np.linspace(float(z[mask].min()),spill,17);volumes=np.array([np.sum(np.maximum(0.,h-z[mask])*area[mask]) for h in levels]);wetarea=np.array([area[mask&(z<h)].sum() for h in levels]);record['storage_curve']=dict(level_m=levels.tolist(),volume_m3=volumes.tolist(),wet_area_m2=wetarea.tolist());assert np.all(np.diff(volumes)>=0) and abs(volumes[-1]-capacity)<.1
  records.append(record)
 records.sort(key=lambda x:-x['maximum_depth_m']);save('DEPRESSION_GEOMETRY.json',dict(status='SAVED_TERRAIN_STORAGE_GEOMETRY_NOT_WATER_ACCEPTANCE',components=records,actual_area_metric=True,total_capacity_m3=float(np.sum(depth*area)),open_boundary_lower_bound=True))
 # Banks around current accepted receiving guidance, no obsolete candidate
 # surface is silently substituted for the new arrangement.
 prop=ev/'production_receiving_arrangement_20261107';comp=read(prop/'COMPOSITION.json');inp=read(prop/'INPUTS.json');rootunit=next(u for u in comp['units'] if u['parent_unit']<0);entry=next(e for e in inp['references'] if e['id']==rootunit['reference_id'])
 assert sha(entry['grid'])==entry['grid_sha256']
 with np.load(entry['grid']) as f:source=f['height_m'].astype(float)
 with np.load(entry['binding']) as f:eligible=f['eligible']
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water=f[rootunit['reference_id']+'_mapped_water']
 known=eligible&~water&np.isfinite(source);path=np.asarray(comp['receiving_context']['source_yx']);course=np.asarray(comp['receiving_context']['coordinates_yx']);dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1)*25.)]
 obs=ev/'production_receiving_observations_20261107';orr=read(obs/'READBACK.json');assert sha(obs/'target_guidance.npz')==orr['payload_sha256']
 with np.load(obs/'target_guidance.npz') as f:required=f['required'];known_target=f['valid'];target_xy=f['target_xy_m']
 samp=read(ev/'production_receiving_sampling_20261107/INPUTS.json');oy,_,ox,_=samp['window_yxyx'];ay,ax=inp['anchor_yx'];dy=abs(np.diff(target_xy[:,0,1]).mean());dx=np.diff(target_xy[:,:,0],axis=1).mean(1);py=ay+course[:,0]*25/dy-oy;px=ax+course[:,1]*25/np.interp(py,np.arange(len(dx)),dx)-ox
 # Native centreline normals use the existing source-section convention;
 # report complete observation widths, not an assumed geomorphic bank width.
 lo=np.maximum(dist[0],dist-250);hi=np.minimum(dist[-1],dist+250);tangent=np.column_stack([np.interp(hi,dist,path[:,k])-np.interp(lo,dist,path[:,k]) for k in (0,1)]);normal=np.c_[-tangent[:,1],tangent[:,0]];normal/=np.linalg.norm(normal,axis=1)[:,None]
 offsets=np.arange(-120,121)*25.;pts=path[:,None,:]+normal[:,None,:]*offsets[None,:,None]/25;yy=np.floor(pts[:,:,0]).astype(int);xx=np.floor(pts[:,:,1]).astype(int);inside=(yy>=0)&(xx>=0)&(yy+1<source.shape[0])&(xx+1<source.shape[1]);cy=np.clip(yy,0,source.shape[0]-2);cx=np.clip(xx,0,source.shape[1]-2)
 for ky,kx in ((0,0),(0,1),(1,0),(1,1)):inside &= known[cy+ky,cx+kx]
 heights=ndimage.map_coordinates(source,[pts[:,:,0],pts[:,:,1]],order=1,mode='nearest',prefilter=False);heights[~inside]=np.nan
 cover=[]
 for i in range(len(path)):
  left=right=120
  while left>0 and inside[i,left-1]:left-=1
  while right<240 and inside[i,right+1]:right+=1
  cover.append([left,right])
 cover=np.array(cover);clearance=ndimage.distance_transform_edt(known_target,sampling=min(dy,float(dx.min())))[np.rint(py).astype(int),np.rint(px).astype(int)]
 with (out/'receiving_bank_observations.npz').open('xb') as f:np.savez_compressed(f,offset_m=offsets,height_m=heights,known=inside,course_distance_m=dist,source_yx=path,target_local_yx=np.c_[py,px],target_window_yxyx=samp['window_yxyx'],known_section_limits=cover);f.flush();os.fsync(f.fileno())
 l8=rf/'l8_routing_20260924_v16_p2d_lp';lr=read(l8/'lp_l8_report.json');lp=read(l8/'PROVENANCE.json');headers={}
 with zipfile.ZipFile(l8/'lp_l8.npz') as archive:
  for name in archive.namelist():
   with archive.open(name) as f:version=np.lib.format.read_magic(f);shape,fortran,dtype=np.lib.format._read_array_header(f,version)
   headers[name]=dict(shape=shape,dtype=str(dtype),compressed_bytes=archive.getinfo(name).compress_size)
 report=dict(status='BANK_STORAGE_AND_WATER_INPUT_ADMISSION_DIAGNOSIS',fit_sha256=fr['payload_sha256'],depression_count=n,deepest_components=records[:3],receiving_course_nodes=len(path),known_left_width_m_quantiles=np.quantile((120-cover[:,0])*25,[0,.05,.5,1]).tolist(),known_right_width_m_quantiles=np.quantile((cover[:,1]-120)*25,[0,.05,.5,1]).tolist(),source_cross_section_full_6km_count=int(inside.all(axis=1).sum()),target_known_clearance_m_quantiles=np.quantile(clearance,[0,.05,.5,1]).tolist(),bank_payload_sha256=sha(out/'receiving_bank_observations.npz'),seasonal_water_input=dict(path=str(l8),report_sha256=sha(l8/'lp_l8_report.json'),provenance=lp,array_headers=headers,source_inputs=lr['inputs'],local_seasonal_runoff_stored=False,old_accumulated_discharge_is_new_fine_inflow=False),terrain_attempts=0,layouts=0,limitations=['Known cross-section width is data coverage, not proof of natural bank containment.','Candidate6 is a different arrangement from accepted receiving-aware guidance; its water geometry is diagnostic, not the new bed.','Below-sill volume is omitted by old above-sill constant-area L8 routing.','Local seasonal runoff must be rebuilt from approved frozen forcing and actual target terrain, not old native accumulated flow.','Open observation boundary is not an authored outlet or complete receiving continuation.'])
 save('READBACK.json',report);print(json.dumps({k:v for k,v in report.items() if k not in ('seasonal_water_input','deepest_components')}),flush=True)
