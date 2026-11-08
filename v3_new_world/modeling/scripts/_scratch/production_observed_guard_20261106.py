"""REUSE CHECK: extend the existing exact cached-source replay qualification. Check F116 default/guarded arrays against the same actual-grid artifact and refuse the stopped full journal before sampling. No new terrain or source field."""
from pathlib import Path
import os,json,hashlib,contextlib,runpy,time,sys,traceback,ast
import numpy as np
from scipy import ndimage
from collections import Counter
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_observed_guard_20261106_r2';work=ev/'_w_pog_20261106_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v116.py'))
 import l3_plains_stage_v115 as old
 import l3_plains_stage_v116 as F
 import cearoi_s12_sheet_geom_v3 as G
 funcs=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 aa,bb=funcs(old),funcs(F);assert all(v==bb[k] for k,v in aa.items() if k not in ('_prepare_observed_earth_neighbourhoods','prepare_distinct_earth_target_neighbourhoods'))
 previous=ev/'production_observed_placement_20261106_r5';report=read(previous/'READBACK.json');inputs=read(previous/'INPUTS.json')
 assert sha(previous/'guidance.npz')==report['payload_sha256']
 receipts=[json.loads(line) for line in (previous/'placements.jsonl').read_text().splitlines()];assert len(receipts)==len(report['placements'])
 sr=read(ev/'production_single_support_20261103/READBACK.json');y0,y1,x0,x1=inputs['window_yxyx']
 path=ev/'production_single_support_20261103/read_support.npz';assert sha(path)==sr['payload_sha256']
 with np.load(path) as f:base=f['baseline_m'][y0:y1,x0:x1].copy()
 path=ev/'production_fitting_support_20261106/fitting_support.npz';assert sha(path)==inputs['support_sha256']
 with np.load(path) as f:free=f['adaptation_allowed'][y0:y1,x0:x1].copy()
 free[:2]=False;free[-2:]=False;free[:,:2]=False;free[:,-2:]=False
 g=G.sheet_geom('lp',frame=sr['frame']);lat,_=g.latlon(np.arange(y0,y1),np.zeros(y1-y0));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000;dy=float(np.max(np.asarray(dy)))*1000
 banks=[]
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
 for row in read(ev/'production_source_observations_20261106/READBACK.json')['references']:
  entry=row['source'];ident=row['id']
  for k in ('grid','binding','routing'):assert sha(entry[k])==entry[k+'_sha256']
  with np.load(entry['grid']) as f:z=f['height_m']
  with np.load(entry['binding']) as f:e=f['eligible']
  with np.load(entry['routing']) as f:labels=f['labels']
  banks.append(dict(id=ident,height_m=z,eligible=e,observed=e&~water.get(ident+'_mapped_water',np.zeros(z.shape,bool)),labels=labels,step_m=25.,contexts=row['viable_context_pool'],primary_label=row['selected_core']['label']))
 manifest={r['unit_id']:sha(previous/('sample_%04d.npz'%r['unit_id'])) for r in receipts};calls=[]
 def loader(record):
  uid=record['unit_id'];path=previous/('sample_%04d.npz'%uid);assert sha(path)==manifest[uid]
  with np.load(path) as f:
   saved=json.loads(str(f['record_json']));assert saved==record;sample=f['sampled_m']
  calls.append(uid);return sample,record['sampling']
 def no_reintegration(*args,**kw):raise AssertionError('Completed source sample recomputed')
 F.sample_earth_cell_means=no_reintegration
 start=time.perf_counter();arrays,replay=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,[[250,300],[250,900],[250,1500],[750,300],[750,900],[750,1500]],'LP-E024:actual_observed_adapter',observed_contexts=True,retained=dict(placements=receipts,sample_loader=loader))
 assert calls==list(range(1,len(receipts)+1))
 with np.load(previous/'guidance.npz') as f:
  for key,value in arrays.items():assert np.array_equal(f[key],value),key
 calls.clear()
 guarded,guard_report=F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,[[250,300],[250,900],[250,1500],[750,300],[750,900],[750,1500]],'LP-E024:actual_observed_adapter',observed_contexts=True,retained=dict(placements=receipts,sample_loader=loader),require_distinct_observed_units=True)
 assert guard_report==replay and all(np.array_equal(guarded[k],v) for k,v in arrays.items())
 assert calls==list(range(1,len(receipts)+1));calls.clear()
 stopped=[json.loads(line)['record'] for line in (ev/'production_observed_landscape_20261106_recovery2/samples.jsonl').read_text().splitlines()]
 try:F.prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,[[250,300],[250,900],[250,1500],[750,300],[750,900],[750,1500]],'LP-E024:actual_observed_adapter',observed_contexts=True,retained=dict(placements=stopped,sample_loader=loader),require_distinct_observed_units=True)
 except ValueError as error:assert 'Repeated rigid observed source core before sampling' in str(error)
 else:raise AssertionError('Repeated full-source preparation admitted')
 assert not calls
 owner=arrays['context_owner'];core=arrays['core_owner'];assert np.array_equal(owner>0,free);assert np.array_equal(owner[core>0],core[core>0])
 counts=Counter((r['reference_id'],r['source_label']) for r in receipts if r['complete_core']);assert max(counts.values())==1
 for r in receipts:
  y0,y1,x0,x1=r['bbox_yxyx'];m=core[y0:y1,x0:x1]==r['unit_id'];assert int(m.sum())==r['core_cells']
  if r['complete_core']:assert ndimage.label(m,np.ones((3,3),bool))[1]==1
 assert {r['reference_id'] for r in receipts if r['primary_comparison']}=={b['id'] for b in banks}
 with (out/'READBACK.json').open('x') as f:
  json.dump(dict(status='OBSERVED_REUSE_GUARD_AND_EXACT_DEFAULT_PASS',source_report_sha256=sha(previous/'READBACK.json'),guidance_sha256=report['payload_sha256'],complete_core_count=len(counts),repeated_core_count=0,reference_count=len(banks),allowed_cells=int(free.sum()),core_cells=int((core>0).sum()),boundary_context_count=sum(not r['complete_core'] for r in receipts),replayed_samples=len(receipts),sampler_calls=0,repeated_full_journal_refused_before_loader=True,guarded_and_legacy_arrays_and_reports_exact=True,all_five_saved_arrays_bit_exact=True,unchanged_functions=len(aa)-2,elapsed_seconds=time.perf_counter()-start,sample_sha256=manifest,terrain_attempts=0,layouts=0,limitations=['Guidance only; no scalar target landscape or drainage solve.','No repeated selected complete source cores in this actual-grid section; not a final regional novelty certificate.','Frame-edge contexts do not prove complete receiving banks.']),f,indent=2);f.flush();os.fsync(f.fileno())
