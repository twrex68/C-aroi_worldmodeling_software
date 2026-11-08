"""Diagnose coarse/fine footprint mismatch without changing either terrain.
Reuse saved geometry and raw routing. Native interpolation nodes are read
dependencies, not authored river directions or permission to alter the pilot.
"""
from pathlib import Path
import json,hashlib,contextlib
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_geography_review_20261103';out=ev/'production_geography_support_20261103';work=ev/'_w_pgs_20261103';out.mkdir();work.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  r=read(src/'READBACK.json');assert sha(src/'native_inventory.npz')==r['inventory_sha256']
  with np.load(src/'native_inventory.npz') as d:a={k:d[k] for k in d.files}
  oy,ox=map(int,a['origin_yx']);h,w=a['height_m'].shape;outside=a['pilot_native_support']&~a['raw_ocean_catchment'];points=np.argwhere(outside);assert len(points)==4
  ledger=read(ev/'repair25_approved_cycle_20261101.json');surface=root/ledger['profile_repair_review']['surface'];assert sha(surface)==ledger['profile_repair_review']['surface_sha256']
  with np.load(surface) as d:pilot=d['analysis']
  fy,fx=np.nonzero(pilot);fg=G.sheet_geom('lp',frame=read(ev/'holistic_alignment_20261102/READBACK.json')['frame']);g=G.sheet_geom('lp');la,lo=fg.latlon(fy,fx);ny,nx=g.inverse(la,lo);iy=np.floor(ny).astype(int)-oy;ix=np.floor(nx).astype(int)-ox
  affected=np.zeros(len(fy),bool);nearest_out=~a['raw_ocean_catchment'][np.rint(ny).astype(int)-oy,np.rint(nx).astype(int)-ox];rows=[]
  for y,x in points:
   take=((iy==y)|(iy+1==y))&((ix==x)|(ix+1==x));affected|=take;lat,lon=g.latlon(y+oy,x+ox);node=int(y*w+x);path=[]
   while node>=0 and len(path)<=h*w:
    path.append(node);q=int(a['receivers'].ravel()[node])
    if q<0:break
    node=q
   ey,ex=divmod(path[-1],w)
   rows.append(dict(native_yx=[int(y+oy),int(x+ox)],latlon=[float(lat),float(lon)],influenced_fine_pilot_cells=int(take.sum()),
    controls={key:np.asarray(a[key][y,x]).item() for key in ('protect','source_cls','source_design_fixed','source_fixed_bank','source_valley_active','legacy_protection_bits','district','instance')},
    cropped_raw_terminal_yx=[int(ey+oy),int(ex+ox)],cropped_raw_terminal_is_edge=bool(ey==0 or ey==h-1 or ex==0 or ex==w-1),raw_terminal_height_m=float(a['height_m'][ey,ex])))
  inherited_correction=read(ev/'holistic_profile_readback_20261103_r6/READBACK.json')
  report=dict(status='NATIVE_READ_SUPPORT_MISMATCH_DIAGNOSED_NO_TERRAIN_CHANGE',outside_nodes=rows,affected_fine_pilot_cells=int(affected.sum()),nearest_native_membership_outside_cells=int(nearest_out.sum()),pilot_cells=int(pilot.sum()),
   interpretation='The accepted fine catchment differs locally from the inherited coarse divide; preserve its checked fine drainage. Include all interpolation nodes in read support without promoting their coarse receiver paths to authored drainage or deleting fine cells.',
   physical_scope_effect='Four coarse read nodes need explicit read-support coverage. This does not alone require generating their entire raw receiving basins or changing the accepted outlet.',
   limitations=['The cropped raw terminal is only a local diagnostic, not an independently proved external receiving destination.','The 6100.40 km2 coarse catchment is a candidate planning unit, not a complete qualified fine bank/domain.','No new field, physical step, source extraction, layout or terrain attempt.'],
   inventory_sha256=r['inventory_sha256'],accepted_surface_sha256=sha(surface),accepted_fine_readback_sha256=sha(ev/'holistic_profile_readback_20261103_r6/READBACK.json'),terrain_attempts=0,layouts=0)
  (out/'READBACK.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
