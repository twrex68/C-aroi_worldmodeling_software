"""Read-only connected extent and authored-control inventory.
REUSE CHECK: saved full-sheet raw closure, E4 steepest receivers, route3 order/
destinations, geometry3 and frozen district loader. Reconstruct only a small
native crop, independently matching the saved whole-sheet census before use.
No new router, fine terrain, source extraction for shaping or boundary approval.
"""
from pathlib import Path
import os,json,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1'
out=ev/'production_geography_inventory_20261103';work=ev/'_w_pgi_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
from scipy import ndimage
import cearoi_erosion_v4 as E
import cearoi_route_v3 as R
import cearoi_s12_sheet_geom_v3 as G
import cearoi_districts_loader_v2 as D
import l3_source_support_v23 as S

read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def census(a,m):
 v,c=np.unique(a[m],return_counts=True);return {str(x.item()):int(n) for x,n in zip(v,c)}

with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  context=read(ev/'raw_drainage_context_20261031/CONTEXT.json');parent=read(ev/'tributary_inventory_20261031_v3/TRIBUTARY.json');ar=read(ev/'holistic_alignment_20261102/READBACK.json');pre=read(ev/'receiving_support_preflight_20261103/READBACK.json')
  for path,digest in context['source_hashes'].items():assert sha(path)==digest
  zp=Path(next(p for p in context['source_hashes'] if p.endswith('lp_glacial.npy')));fp=Path(next(p for p in context['source_hashes'] if p.endswith('lp_uplift_field.npz')))
  y0,y1,x0,x1=context['bbox_y0_y1_x0_x1'];y0-=2;y1+=2;x0-=2;x1+=2;sl=np.s_[y0:y1,x0:x1];z=np.asarray(np.load(zp,mmap_mode='r')[sl],float);h,w=z.shape
  keys=('outlets','protect','source_cls','source_selected_water','source_water_island','source_water_feature_id','source_water_body_code','source_design_fixed','source_fixed_bank','source_valley_active','source_bank_active','pass_col','canyon_trunk','lone_target','region_id')
  a={};missing=[]
  with np.load(fp) as d:
   for k in keys:
    if k in d.files:a[k]=d[k][sl].copy()
    else:missing.append(k)
  geom=G.sheet_geom('lp');metric=geom.geom_grid(np.arange(y0,y1),np.arange(x0,x1));seed=a['outlets'].ravel()
  recv,_=njit(cache=False)(E.steepest_receivers.py_func)(z.ravel(),seed,*[metric[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)
  order,ok=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool));assert ok
  dest=njit(cache=False)(R.destinations.py_func)(order,recv,seed);ty,tx=context['terminal_yx'];terminal=(ty-y0)*w+tx-x0;basin=(dest==terminal).reshape(z.shape)
  yy,xx=np.nonzero(basin);assert int(basin.sum())==context['raw_catchment_cells'];assert [int(yy.min()+y0),int(yy.max()+y0+1),int(xx.min()+x0),int(xx.max()+x0+1)]==context['bbox_y0_y1_x0_x1']
  area=float(metric['area_km2'][basin].sum());assert np.isclose(area,context['raw_catchment_area_km2'],rtol=1e-10)
  for k in context['source_inventory']:assert census(a[k],basin)==context['source_inventory'][k]['counts']
  # District sampling matches the existing BLOCK=96 nearest-block expansion.
  dl=D.load_districts('lp',purpose='review');by=np.minimum(np.arange(y0,y1)//96,dl['district'].shape[0]-1);bx=np.minimum(np.arange(x0,x1)//96,dl['district'].shape[1]-1)
  district=dl['district'][np.ix_(by,bx)];instance=dl['instance'][np.ix_(by,bx)]
  part=rf/'partition_20260924_v17d_lp/lp_partition.npz';aux=rf/'heights_v13_20260920_v3/lp_elev_v13_aux.npz';extras={}
  with np.load(part) as d:
   for k in ('cls','lake_id','valley_id','corridor_id','canyon_id','lone_id','hill_id','range_id'):
    if k in d.files:extras['partition_'+k]=d[k][sl].copy()
  with np.load(aux) as d:extras['legacy_protection_bits']=d['protect'][sl].copy()
  accepted=read(ev/'repair25_approved_cycle_20261101.json')['profile_repair_review'];surface=root/accepted['surface'];assert sha(surface)==accepted['surface_sha256']
  # Map all current nonterminal edge contacts through the actual fine geometry.
  contacts=np.asarray(pre['boundary_contacts_yx'],int);fg=G.sheet_geom('lp',frame=ar['frame']);la,lo=fg.latlon(contacts[:,0],contacts[:,1]);ny,nx=geom.inverse(la,lo);fy=np.floor(ny).astype(int);fx=np.floor(nx).astype(int)
  pts=np.unique(np.concatenate([np.column_stack((fy+dy,fx+dx)) for dy in (0,1) for dx in (0,1)]),axis=0)
  ids=(pts[:,0]-y0)*w+pts[:,1]-x0;assert np.all((pts[:,0]>=y0)&(pts[:,0]<y1)&(pts[:,1]>=x0)&(pts[:,1]<x1))
  good=dest[ids]==terminal;paths=[]
  for node in ids[good]:
   path=[]
   while node!=terminal:
    assert 0<=node<z.size and len(path)<z.size;path.append(int(node));node=recv[node]
   paths.append(path+[terminal])
  common=set(paths[0])
  for p in paths[1:]:common.intersection_update(p)
  join=next(p for p in paths[0] if p in common);jy,jx=divmod(join,w)
  # Full native upstream closure of candidate cuts using the existing order.
  def upstream(cut):
   mask=np.zeros(z.size,bool);mask[cut]=True
   for p in order[::-1]:
    q=recv[p]
    if q>=0 and mask[q]:mask[p]=True
   return mask.reshape(z.shape)
  masks={'raw_ocean_catchment':basin,'first_shared_receiving_catchment':upstream(join)}
  pc=parent['cut_yx'];masks['parent_tributary']=upstream((pc[0]-y0)*w+pc[1]-x0);assert int(masks['parent_tributary'].sum())==parent['native_basin_cells']
  scopes=[]
  for name,m in masks.items():
   sy,sx=np.nonzero(m);box=[int(sy.min()+y0),int(sy.max()+y0+1),int(sx.min()+x0),int(sx.max()+x0+1)];frame=S.plan_fine_frame(geom,box,.025,4_000_000_000)
   scopes.append(dict(id=name,native_cells=int(m.sum()),area_km2=float(metric['area_km2'][m].sum()),bbox_yxyx=box,fine_frame_geometry_only=frame,fine_rectangle_cells=frame['H']*frame['W'],
    controls={k:census(v,m) for k,v in (a|extras|dict(district=district,instance=instance)).items()}))
  protect=a['protect']&basin;lab,n=ndimage.label(protect,np.ones((3,3)));clusters=[]
  for k in range(1,n+1):
   m=lab==k;sy,sx=np.nonzero(m);clusters.append(dict(component=k,cells=int(m.sum()),bbox_yxyx=[int(sy.min()+y0),int(sy.max()+y0+1),int(sx.min()+x0),int(sx.max()+x0+1)],controls={key:census(val,m) for key,val in (a|extras|dict(district=district,instance=instance)).items()}))
  inst_ids=np.unique(instance[basin]);records=[r for r in dl['records'] if int(r['district_instance_id'].split('-E')[1]) in inst_ids]
  assert len(records)==len(inst_ids)
  district_dir=next(D.GENERATIONS[k] for k in D.GENERATION_CHAIN[D.DEFAULT_GENERATION] if (D.GENERATIONS[k]/'lp_districts.json').exists() and (D.GENERATIONS[k]/'lp_districts.npz').exists())
  path_set=np.unique(np.concatenate(paths));path_yx=np.column_stack(np.divmod(path_set,w))+[y0,x0]
  np.savez_compressed(out/'native_inventory.npz',height_m=z,origin_yx=np.array([y0,x0]),receivers=recv.reshape(z.shape),district=district,instance=instance,**masks,**a,**extras,edge_contact_native_yx=pts,receiving_path_yx=path_yx,protected_components=lab)
  report=dict(status='READ_ONLY_NATIVE_GEOGRAPHY_NOT_FINE_BOUNDARY_APPROVAL',native_crop_shape=list(z.shape),whole_sheet_census_reproduced=True,source_hashes=context['source_hashes'],
   extra_source_hashes={str(p):sha(p) for p in (part,aux,district_dir/'lp_districts.json',district_dir/'lp_districts.npz')},accepted_surface_sha256=sha(surface),missing_optional_fields=missing,
   edge_contacts=dict(fine_count=len(contacts),nonterminal_count=len(contacts)-1,native_interpolation_nodes=len(pts),same_ocean_nodes=int(good.sum()),other_nodes=pts[~good].tolist(),first_shared_native_yx=[jy+y0,jx+x0],first_shared_height_m=float(z[jy,jx])),scopes=scopes,protected_components=clusters,district_records=records,district_pending=dl['pending'],
   inventory_sha256=sha(out/'native_inventory.npz'),terrain_attempts=0,physical_steps=0,layouts=0,
   limitations=['Native complete catchments are candidate geographic units, not prescribed fine divides or qualified banks.','Legacy protection bits are attribution evidence; current native protection must be traced to its actual source before editing.','Raster absence is not proof of absent drawing/ruling features.','A first shared coarse receiver is not automatically a natural fine boundary.','No new fine surface or source sampling field was created.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
  print(json.dumps({k:v for k,v in report.items() if k not in ('scopes','protected_components','district_records')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
