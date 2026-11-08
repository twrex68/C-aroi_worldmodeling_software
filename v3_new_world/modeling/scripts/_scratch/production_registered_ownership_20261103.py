"""Qualify retained-grid geometry without sampling or changing terrain.
REUSE CHECK: source24 planner extends23; geometry3 unchanged; exact old field.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_registered_ownership_20261103';work=ev/'_w_prego_20261103';out.mkdir();work.mkdir()
import numpy as np
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_source_support_v24.py'],check=True,stdout=log,stderr=log)
 import l3_source_support_v23 as P
 import l3_source_support_v24 as S
 import cearoi_s12_sheet_geom_v3 as G
 funcs=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
 old,new=funcs(P),funcs(S);assert all(new[k]==v for k,v in old.items())
 f=dict(H=10,W=12,lat_n=40.,lon_w=80.,dlat_deg=.001,dlon_deg=.001)
 arrays,meta=S.plan_retained_grid_ownership(f,f,240);assert meta['fully_covered_outside_cells']==120 and meta['partly_owned_interface_cells']==0 and abs(meta['outside_owned_area_km2'])<1e-8
 distant=dict(f,lon_w=81.);a,m=S.plan_retained_grid_ownership(f,distant,240);assert not a['outside_col_retained_fraction'].any() and m['overlap_area_km2']==0
 half=dict(f,lon_w=80.0005);a,m=S.plan_retained_grid_ownership(f,half,240);assert m['partly_owned_interface_cells']==10 and np.isclose(a['outside_col_retained_fraction'][-1],.5)
 rejected=False
 try:S.plan_retained_grid_ownership(f,f,239)
 except ValueError:rejected=True
 assert rejected
 ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['production_receiving_plan']['proposed_completion_allowance']['approved']
 accepted=ledger['profile_repair_review'];surface=root/accepted['surface'];assert sha(surface)==accepted['surface_sha256']
 retained=read(ev/'holistic_alignment_20261102/READBACK.json')['frame'];inventory=read(ev/'production_geography_inventory_20261103/READBACK.json');rows=[];payload={}
 for scope in inventory['scopes']:
  if scope['id']=='raw_ocean_catchment':continue
  external=scope['fine_frame_geometry_only'];a,m=S.plan_retained_grid_ownership(retained,external,ledger['cell_cap'])
  # Geometry admission only: both existing affine grids obey actual spacing.
  for key,frame in [('retained',retained),('outside',external)]:
   g=G.sheet_geom('lp',frame=frame);grid=g.geom_grid(np.array([0,frame['H']-1]),np.array([0,frame['W']-1]));maximum=1000*max(np.hypot(grid['gyy'],grid['gxy']).max(),np.hypot(grid['gyx'],grid['gxx']).max());assert maximum<=25.0001;m[key+'_max_cardinal_step_m']=float(maximum)
  assert np.isclose(m['retained_area_km2']+m['outside_owned_area_km2'],m['union_area_km2'],rtol=2e-10)
  m['id']=scope['id'];rows.append(m)
  for k,v in a.items():payload[scope['id']+'_'+k]=v
 with (out/'ownership_factors.npz').open('xb') as f:np.savez_compressed(f,**payload);f.flush();os.fsync(f.fileno())
 with np.load(out/'ownership_factors.npz') as saved:assert all(np.array_equal(saved[k],v) for k,v in payload.items())
 assert sha(surface)==accepted['surface_sha256']
 report=dict(status='REGISTERED_OWNERSHIP_GEOMETRY_PASS_INTERFACE_PHYSICS_PENDING',inherited_functions_exact=len(old),fixtures_pass=True,allocated_cell_cap_refusal_pass=True,
  candidates=rows,payload_sha256=sha(out/'ownership_factors.npz'),accepted_surface_sha256=sha(surface),producer_sha256=sha(Path(S.__file__)),layouts=0,terrain_attempts=0,
  limitations=['Two retained affine grids preserve coordinates and <=25m spacing but need explicit hydraulic/fitting coupling.',
  'No terrain values were extracted or resampled. Ownership factors are computational geometry; no final bank/extent approval.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
