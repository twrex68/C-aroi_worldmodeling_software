"""Qualify real source observations and connected production selections.
REUSE CHECK: F108->109 exact integrators, existing branch/context inventories,
approved bank and water masks. No synthetic Earth gaps or terrain fitting.
"""
from pathlib import Path
import os,json,hashlib,contextlib,runpy,ast
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_source_observations_20261106';work=ev/'_w_pso_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
 with p.open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['production_focused_plan_20261106']['fitting_support_review']['approved']
 runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v109.py'))
 import l3_plains_stage_v108 as old
 import l3_plains_stage_v109 as F
 funcs=lambda m:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 fa,fb=funcs(old),funcs(F);assert all(v==fb[k] for k,v in fa.items() if k!='sample_earth_cell_means')
 inputs=read(ev/'source_context_repair_20261106/INPUTS.json');water=ev/'source_water_inventory_20261106/water_overlap.npz';assert sha(water)==ledger['production_receiving_plan']['variety_repair']['water_surface_review']['mask_sha256']
 with np.load(water) as f:wm={k:f[k] for k in f.files}
 rows=[];fixture=False
 for entry in inputs['references']:
  ident=entry['id']
  for k in ('grid','binding','routing'):assert sha(entry[k])==entry[k+'_sha256']
  with np.load(entry['grid']) as f:z=f['height_m']
  with np.load(entry['binding']) as f:eligible=f['eligible']
  with np.load(entry['routing']) as f:labels=f['labels']
  observed=eligible&~wm.get(ident+'_mapped_water',np.zeros(z.shape,bool));rr=read(ev/'source_route_inventory_20261106'/f'{ident}_READBACK.json')
  core_supported=ndimage.binary_erosion(observed,np.ones((5,5),bool))
  bad=np.bincount(labels.ravel(),weights=(~core_supported).ravel(),minlength=int(labels.max())+1)
  candidates=[c for c in rr['whole_contexts'] if bad[c['label']]==0]
  assert candidates,ident+' lacks a fully observed connected contributing core'
  # Largest observed core uses the existing complete-context inventory; keep
  # all viable alternatives in the pool, not one tiny repeatedly used crop.
  c=candidates[0];a,b,x0,x1=c['bbox_yxyx'];crop=z[a:b,x0:x1].copy();obs=observed[a:b,x0:x1];core=labels[a:b,x0:x1]==c['label'];h,w=crop.shape
  yy,xx=np.indices(crop.shape);xy=np.stack((xx*25.,-yy*25.),axis=-1)
  values,report=F.sample_earth_cell_means(crop,25.,obs,xy,xy,allow_unobserved=True)
  inside=np.isfinite(values);assert np.isnan(values[~inside]).all();safe=ndimage.binary_erosion(obs,np.ones((3,3),bool))[1:-1,1:-1];assert np.array_equal(inside,safe)
  if not fixture:
   # A real fully observed small subwindow exercises the unchanged legacy path.
   pts=np.argwhere(ndimage.minimum_filter(obs.astype(np.uint8),size=9,mode='constant')>0);cy,cx=pts[len(pts)//2];zz=crop[cy-3:cy+4,cx-3:cx+4];y,x=np.indices(zz.shape);maps=np.stack((x*25.,-y*25.),-1)
   va,qa=old.sample_earth_cell_means(zz,25.,np.ones(zz.shape,bool),maps,maps);vb,qb=F.sample_earth_cell_means(zz,25.,np.ones(zz.shape,bool),maps,maps)
   vc,qc=F.sample_earth_cell_means(zz,25.,np.ones(zz.shape,bool),maps,maps,allow_unobserved=True)
   assert np.array_equal(va,vb) and qa==qb and np.array_equal(vb,vc);fixture=True
  # Exact cell integral at aligned centres has separable[1,6,1]/8 weights.
  expected=ndimage.convolve1d(ndimage.convolve1d(crop.astype(float),np.array([1.,6.,1.])/8,axis=0),np.array([1.,6.,1.])/8,axis=1)[1:-1,1:-1]
  error=float(np.max(np.abs(values[inside]-expected[inside])));assert error<1e-4
  p=out/(ident+'.npz')
  with p.open('xb') as f:np.savez_compressed(f,source_height_m=crop,observed=obs,connected_core=core,sampled_height_m=values,sampled_observed=inside);f.flush();os.fsync(f.fileno())
  with np.load(p) as f:assert np.array_equal(f['source_height_m'],crop) and np.array_equal(f['sampled_height_m'],values,equal_nan=True)
  rows.append(dict(id=ident,source=entry,source_window_yxyx=c['bbox_yxyx'],selected_core=c,selection='largest existing whole-context component with no known non-terrain core samples',viable_context_pool=candidates,pool_count=len(candidates),known_water_screen=ident+'_mapped_water' in wm,approved_cells=int(eligible.sum()),observed_cells=int(observed.sum()),connected_core_cells=int(core.sum()),sampled_core_unavailable_cells=int(np.sum(core[1:-1,1:-1]&~inside)),sampled_unknown_cells=int((~inside).sum()),payload=str(p),payload_sha256=sha(p),sampling=report,independent_integral_error_m=error,limitations=['Conditioned graph is organization evidence only; source elevations are unchanged original GIS.','Known-water absence does not certify dry ground; scientific imagery remains required.','This selection supplies actual-target guidance, not a reconstruction of missing Earth beds.']))
  print(ident,len(candidates),c['branch_area_km2'],c['context_area_km2'],int((~inside).sum()),flush=True)
 save(out/'READBACK.json',dict(status='OBSERVATION_SAMPLER_PASS_CONNECTED_SELECTIONS_PENDING_VISUAL_REVIEW',references=rows,legacy_default_arrays_and_report_exact=True,other_existing_functions_exact=len(fa)-1,producer_sha256=sha(F.__file__),accepted_pilot_sha256=ledger['profile_repair_review']['surface_sha256'],terrain_attempts=0,layouts=0,physical_steps=0,limitations=['Current legacy whole-window placement is not automatically admitted; actual target coverage and source ownership still need the opt-in adapter.','No Cëaroi terrain or Earth hole has been fitted.']))
