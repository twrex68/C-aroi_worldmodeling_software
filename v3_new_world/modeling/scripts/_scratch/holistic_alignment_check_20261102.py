"""Bounded saved-seed receiving preparation; no erosion or source resampling.
REUSE CHECK: F80 saved seed, F81 opt-in derived plane/SS1 ordering, retained
same-terminal ports, registered G3 geometry; existing owned process v3.
"""
import os,json,hashlib,contextlib,sys,subprocess,ast
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_alignment_20261102';work=ev/'_w_ha';out.mkdir();work.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def record(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['receiving_preparation']['author_reply']
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v81.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v81 as F
  parent=Path(F.__file__).with_name('l3_plains_stage_v80.py')
  funcs=lambda p:{n.name:ast.dump(n) for n in ast.parse(p.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
  old,new=funcs(parent),funcs(Path(F.__file__));assert all(new[k]==v for k,v in old.items())
  opts=[dict(id=str(i),method=m,connection_extent_m=length,authored_controls_clear=True,extent_within_approval=True,reference_coverage=True) for i,m,length in [(0,'whole_bed_affine_profile',1000.),(1,'extended_carve',100000.)]]
  a,b=F.order_earth_fit_options(opts,'qualification');c,d=F.order_earth_fit_options(list(reversed(opts)),'qualification');assert a==c and b==d
  choices={F.order_earth_fit_options(opts,str(k))[0][0]['id'] for k in range(20)};assert choices=={'0','1'}
  blocked=[dict(x,authored_controls_clear=False) for x in opts]
  try:F.order_earth_fit_options(blocked,'qualification')
  except ValueError:pass
  else:raise AssertionError('Ineligible options accepted')
  src=ev/'holistic_seed_20261102';r=read(src/'READBACK.json');receiving=ev/'holistic_receiving_qualification_20261102';rr=read(receiving/'READBACK.json')
  assert sha(src/'seed.npz')==r['seed_sha256']==rr['seed_sha256']
  assert sha(receiving/'ports.npz')==rr['ports_sha256']
  with np.load(src/'seed.npz') as q:z=q['seed_m'];analysis=q['analysis'];mutable=q['mutable']
  with np.load(src/'support.npz') as q:floor=q['minimum_m']
  with np.load(receiving/'ports.npz') as q:pairs=q['eligible_ports'];ends=q['eligible_fixed_ring_ends']
  i=int(np.argmin(z.ravel()[pairs[:,1]]));anchor=np.unravel_index(int(ends[i]),z.shape)
  assert anchor[0] in (0,z.shape[0]-1) or anchor[1] in (0,z.shape[1]-1)
  # Previous all-stencil census proves no encoded authored features in frame.
  census=rr['interpolation_stencil_controls'];assert set(census['source_cls'])=={'12'}
  for k in ('protect','source_design_fixed','source_fixed_bank','source_valley_active','pass_col','canyon_trunk'):assert set(census[k])=={'False'}
  g=G.sheet_geom('lp',frame=r['frame']);lat,_=g.latlon(np.arange(z.shape[0]),np.zeros(z.shape[0]));dy,dx=g.nt.step_km(lat)
  step_x=float(np.mean(dx)*1000);step_y=float(np.mean(dy)*1000);ids=[q['id'] for q in r['qualification']]
  aligned,report=F.prepare_earth_receiving_alignment(z,analysis,np.zeros(z.shape,bool),anchor,float(z[anchor]),step_x,step_y,ids)
  assert aligned[anchor]==z[anchor] and not np.any(aligned<floor)
  delta=aligned-z;curvature=max(float(np.max(abs(np.diff(delta,n=2,axis=k)))) for k in (0,1));assert curvature<1e-10
  option=dict(id='pilot_alignment',method='whole_bed_affine_profile',connection_extent_m=report['connection_extent_m'],authored_controls_clear=True,extent_within_approval=True,reference_coverage=True)
  ordered,policy=F.order_earth_fit_options([option],'rolling_dendritic:holistic:20261102',explicit_method='whole_bed_affine_profile')
  path=out/'alignment.npz'
  with path.open('xb') as f:np.savez_compressed(f,aligned_m=aligned,_meta=json.dumps(dict(producer='l3_plains_stage_v81',profile=report,source_sha256=r['seed_sha256'],canon='Preparation only; not terrain acceptance')));f.flush();os.fsync(f.fileno())
  with np.load(path) as q:assert np.array_equal(q['aligned_m'],aligned)
  report.update(frame=r['frame'],source_directory=str(src),source_seed_sha256=r['seed_sha256'],payload_sha256=sha(path),
   ports_sha256=rr['ports_sha256'],selected_contact_pair=pairs[i].tolist(),selected_ring_end=int(ends[i]),
   independent_max_second_difference_correction_m=curvature,below_floor_cells=0,exact_anchor=True,
   prior_outer_ring_changed_cells=int(np.sum(delta[~mutable]!=0)),source_sampling_repeated=False,
   code_qualification=dict(inherited_functions_ast_exact=True,ordering_independent_of_input_order=True,both_options_seen=True,ineligible_refused=True),
   fit_order=ordered,fit_policy=policy,producer_sha256=sha(F.__file__),layouts=0,terrain_attempts=0)
  record('READBACK.json',report);print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
