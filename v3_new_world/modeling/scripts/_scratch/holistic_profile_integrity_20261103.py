"""Saved-step regression of integrity11; no new erosion/candidate attempt.
REUSE CHECK: extend integrity10 through its patcher; reuse accepted checkpoint,
source23 routes, frozen six-source evidence and existing owner. Never overwrite.
"""
import os,json,hashlib,contextlib,subprocess,sys,time
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';tag=os.environ.get('CEAROI_REPAIR_TAG','');out=ev/('holistic_profile_integrity_20261103'+tag);work=ev/('_w_hpp_20261103'+tag);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_drainage_integrity_v11.py'],check=True,stdout=log,stderr=log)
  import numpy as np
  import l3_drainage_integrity_v11 as I
  import cearoi_s12_sheet_geom_v3 as G
  import test_drainage_integrity_v11 as tests
  resumed=os.environ.get('CEAROI_REPAIR_RESUME');previous=read(ev/resumed/'READBACK.json') if resumed else None
  if previous:assert previous['code_sha256']==sha(I.__file__)
  fixtures=read(ev/resumed/'FIXTURES.json') if previous else tests.run()
  with (out/'FIXTURES.json').open('x',encoding='utf-8') as f:json.dump(fixtures,f,indent=2)
  ledger=read(ev/'repair25_approved_cycle_20261101.json');cp=rf/'hp25_20261103_r2/step_001.npz';beforepath=ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz'
  assert sha(cp)==ledger['physical_first_step_review']['surface_sha256'] and sha(beforepath)==ledger['fine_connected_profile_review']['surface_sha256']
  with np.load(cp) as d:z=d['height_m'];analysis=d['analysis'];protected=d['protected']
  with np.load(beforepath) as d:before=d['height_m']
  with np.load(ev/'holistic_seed_20261102/support.npz') as d:floor=d['minimum_m'];valid=d['valid']
  assert valid.all() and z.size<=ledger['cell_cap']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;geom=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  refs=[q['id'] for q in read(ev/'holistic_physical_readback_20261103/READBACK.json')['comparisons']]
  solver_input=z
  if previous:
   assert sha(ev/resumed/'diagnostic_surface.npz')==previous['payload_sha256']
   with np.load(ev/resumed/'diagnostic_surface.npz') as d:solver_input=d['height_m']
  t=time.perf_counter();result,report=I.repair_required_profiles(before,solver_input,analysis,np.full(z.shape,anchor,np.int32),protected,floor,geom,refs,max_rounds=64 if previous else 8);elapsed=time.perf_counter()-t
  if previous:report.update(resumed_surface_sha256=previous['payload_sha256'],prior_history=previous['history'],continuation_cut_volume_m_km2=report['geometric_removed_m_km2'])
  report.update(geometric_removed_m_km2=float(np.sum((z-result)*geom['area_km2'])),changed_cells=int(np.count_nonzero(result-z)),maximum_cut_m=float(np.max(z-result)))
  payload=out/'diagnostic_surface.npz'
  with payload.open('xb') as f:np.savez_compressed(f,height_m=result,analysis=analysis,protected=protected);f.flush();os.fsync(f.fileno())
  report.update(source_sha256=sha(cp),reference_sha256=sha(beforepath),payload_sha256=sha(payload),kernel_seconds=elapsed,code_sha256=sha(I.__file__),reference_ids=refs,source_comparison_evidence='holistic_physical_readback_20261103/READBACK.json',source_acceptance='physical_first_step_review in repair25 ledger',layouts=0,physical_steps=0,terrain_attempts=0,analysis_change_range_m=[float((result-z)[analysis].min()),float((result-z)[analysis].max())])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in report.items() if k!='history'}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
