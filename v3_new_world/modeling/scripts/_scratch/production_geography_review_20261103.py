"""Independent support/semantics checks and same-line diagnostic render.
No terrain or source field is modified or admitted for shaping.
"""
from pathlib import Path
import os,sys,json,hashlib,contextlib,subprocess
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_geography_inventory_20261103';out=ev/'production_geography_review_20261103';work=ev/'_w_pgr_20261103';out.mkdir();work.mkdir()
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  r=read(src/'READBACK.json');assert sha(src/'native_inventory.npz')==r['inventory_sha256']
  with np.load(src/'native_inventory.npz') as d:a={k:d[k] for k in d.files}
  ledger=read(ev/'repair25_approved_cycle_20261101.json');pr=ledger['profile_repair_review'];surface=root/pr['surface'];assert sha(surface)==pr['surface_sha256']
  with np.load(surface) as d:pilot=d['analysis'];fine_shape=pilot.shape
  fg=G.sheet_geom('lp',frame=read(ev/'holistic_alignment_20261102/READBACK.json')['frame']);g=G.sheet_geom('lp');fy,fx=np.nonzero(pilot);la,lo=fg.latlon(fy,fx);ny,nx=g.inverse(la,lo);iy=np.floor(ny).astype(int);ix=np.floor(nx).astype(int)
  points=np.unique(np.concatenate([np.column_stack((iy+dy,ix+dx)) for dy in (0,1) for dx in (0,1)]),axis=0);oy,ox=map(int,a['origin_yx']);h,w=a['height_m'].shape;py,px=(points-[oy,ox]).T;assert np.all((py>=0)&(py<h)&(px>=0)&(px<w))
  support=np.zeros((h,w),bool);support[py,px]=True;a['pilot_native_support']=support
  corner=np.array([[-.5,-.5],[-.5,fine_shape[1]-.5],[fine_shape[0]-.5,fine_shape[1]-.5],[fine_shape[0]-.5,-.5]]);la,lo=fg.latlon(corner[:,0],corner[:,1]);a['fine_frame_native_corners_yx']=np.column_stack(g.inverse(la,lo))
  check={name:int(np.sum(support&~a[name])) for name in ('first_shared_receiving_catchment','parent_tributary','raw_ocean_catchment')}
  rim=(a['legacy_protection_bits']&8)>0;live=a['protect'];basin=a['raw_ocean_catchment'];same=np.array_equal(live[basin],(rim|(a['source_cls']==0))[basin]);assert same
  # Exact native pixel-footprint rectangles for each contiguous row run. Each
  # feature is a valid polygon; no union/simplification that loses cells.
  features=[]
  for key in ('first_shared_receiving_catchment','parent_tributary','raw_ocean_catchment'):
   m=a[key];count=0
   for y,row in enumerate(m):
    jumps=np.diff(np.r_[False,row,False].astype(np.int8));starts=np.flatnonzero(jumps==1);ends=np.flatnonzero(jumps==-1)
    for x0,x1 in zip(starts,ends):
     cy=np.array([y-.5,y-.5,y+.5,y+.5,y-.5])+oy;cx=np.array([x0-.5,x1-.5,x1-.5,x0-.5,x0-.5])+ox;lat,lon=g.latlon(cy,cx);count+=int(x1-x0)
     features.append(dict(type='Feature',properties=dict(scope=key,native_row=y+oy,native_col_start=int(x0+ox),native_col_stop=int(x1+ox),role='coarse_discovery_not_fine_boundary'),geometry=dict(type='Polygon',coordinates=[np.column_stack((lon,lat)).tolist()])))
   assert count==int(m.sum())
  (out/'candidate_footprints.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features)),encoding='utf-8')
  np.savez_compressed(out/'native_inventory.npz',**a);r['inventory_sha256']=sha(out/'native_inventory.npz');r['pilot_support_check']=dict(pilot_cells=int(pilot.sum()),native_interpolation_support_nodes=len(points),outside_candidate_nodes=check);r['protection_attribution']=dict(exact_current_protection_equals_legacy_rim_plus_ocean_within_raw_catchment=same,rim_cells=int((basin&rim).sum()),rift_overlap_in_shared_unit=int((a['first_shared_receiving_catchment']&rim).sum()),authority=['AUTHOR_RULINGS_2026-09-18_R9.md','AUTHOR_RULINGS_2026-09-19_R16.md','l3_heights_v13_v1.py: P_RIFT_RIM=8','lp_verified_native_source_contract_v1.json: driver_protect binding'])
  r['original_inventory_sha256']=read(src/'READBACK.json')['inventory_sha256'];r['footprints_sha256']=sha(out/'candidate_footprints.geojson');(out/'READBACK.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
  subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v43.py'],check=True,stdout=log,stderr=log)
  subprocess.run([sys.executable,'-B','_scratch/earth_source_inspection_20261031_v43.py','--production-geography',str(out),'--flat-art',str(root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png'),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
  print(json.dumps(dict(pilot_support=r['pilot_support_check'],protection=r['protection_attribution'],layouts=1,terrain_attempts=0)),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
