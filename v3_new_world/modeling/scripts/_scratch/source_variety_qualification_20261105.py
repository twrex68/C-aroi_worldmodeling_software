"""Existing F102/F103 selector fixtures and cached GIS coverage inventory.
REUSE CHECK: extend production_cover_qualification_20261103 and F102 observer
fixtures; use accepted source_extent_proposal_20261101_r2 metadata/arrays.
No target terrain, new bank eligibility, acquisition or erosion is produced.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,runpy,ast,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'source_variety_qualification_20261105';work=ev/'_w_svq_20261105'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v103.py'))
 import l3_plains_stage_v102 as old
 import l3_plains_stage_v103 as F
 functions=lambda m:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(m.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
 aa,bb=functions(old),functions(F);changed={'prepare_distinct_earth_target_neighbourhoods','prepare_holistic_earth_seed'}
 same=[k for k in aa if k not in changed];assert all(aa[k]==bb[k] for k in same)
 cases=[]
 for h,w,fh,fw in ((5,8,2,3),(13,19,7,5),(48,48,11,11)):
  y,x=np.indices((h,w));counts=((7*y+3*x)%17).astype(np.uint32);fy,fx=np.indices((fh,fw));fp=(fy+fx)%3!=0
  direct=np.array([[np.sum(counts[a:a+fh,b:b+fw][fp],dtype=np.uint64) for b in range(w-fw+1)] for a in range(h-fh+1)],dtype=np.int64)
  assert np.array_equal(F._earth_source_reuse_exposure(counts,fp),direct);cases.append([h,w,fh,fw])
 one=np.ones((5,5),np.uint32);fp=np.ones((3,3),bool)
 assert np.all(F._earth_source_reuse_exposure(one*123,fp)==123*F._earth_source_reuse_exposure(one,fp))
 try:F._earth_source_reuse_exposure(-one.astype(int),fp)
 except ValueError:pass
 else:raise AssertionError('Negative source-use counts accepted')
 h,w=250,1000;y=np.arange(h)[:,None];x=np.arange(w)[None,:];base=200.+.003*x-.002*y
 free=np.zeros((h,w),bool);free[2:-2,2:-2]=True;centres=[[120,xx] for xx in (120,270,420,570,720,870)]
 banks=[]
 for i in range(6):
  n=480 if i<5 else 240;sy=np.arange(n)[:,None];sx=np.arange(n)[None,:]
  banks.append(dict(id='analytic_'+str(i),height_m=30*np.sin((sx+i*7)/37)+20*np.cos((sy+i*3)/53),step_m=25.,accepted_window_yx=[120,120] if i<5 else [0,0]))
 args=(base,free,banks,np.full(h,24.9),25.,centres,'source_frequency_fixture');before=[b['height_m'].copy() for b in banks]
 a,qa=old.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True)
 b,qb=F.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True)
 assert qa==qb and all(np.array_equal(a[k],b[k]) for k in a);del a,b
 c,qc=F.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True,source_reuse_policy='frequency_area')
 assert all(np.array_equal(b['height_m'],v) for b,v in zip(banks,before))
 assert len(qc['placements'])==len(qa['placements']) and {p['reference_id'] for p in qc['placements']}=={b['id'] for b in banks}
 assert all(p['source_reuse_policy']=='frequency_area' and p['source_prior_exposure_sum']>=p['source_reused_support_cells'] for p in qc['placements'])
 assert all(p['eligible_source_cells']==banks[p['bank_index']]['height_m'].size for p in qc['placements'])
 assert c['context_owner'].shape==base.shape and all(np.isfinite(v).all() for v in c.values());del c
 write('FIXTURES.json',dict(status='PASS',direct_integer_sum_cases=cases,frequency_123_distinguished=True,legacy_arrays_and_receipts_bit_exact=True,inherited_functions_exact=len(same),new_selection=qc,source_inputs_unchanged=True,producer_sha256=sha(F.__file__)))
 print('selector fixtures passed',flush=True)
 src=ev/'source_extent_proposal_20261101_r2';r=read(src/'READBACK.json');assert sha(src/'source_context.npz')==r['payload_sha256'];rows=[]
 with np.load(src/'source_context.npz') as d:
  for ref in r['references']:
   ident=ref['id'];z=d[ident+'_height_m'];mask=d[ident+'_proposed'];archive=Path(ref['source']['path'])
   rows.append(dict(id=ident,cached_shape=list(z.shape),cached_area_km2=z.size*.025**2,finite_cells=int(np.isfinite(z).sum()),approved_cells=int(mask.sum()),approved_area_km2=float(mask.sum()*.025**2),cached_outside_approved_cells=int(np.sum(~mask&np.isfinite(z))),native_source=ref['source'],native_archive_exists=archive.exists(),native_archive_bytes=archive.stat().st_size,geometry=ref['geometry'],imagery=ref['imagery'],limitations=ref['limitations'],broader_cached_context_eligible=False))
 accepted=read(ev/'repair25_approved_cycle_20261101.json')['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 write('READBACK.json',dict(status='SELECTOR_ACCOUNTING_QUALIFIED_NOT_VARIETY_OR_TERRAIN',references=rows,accepted_pilot_unchanged=True,new_footprints_adopted=False,terrain_attempts=0,layouts=0,physical_steps=0,source_context_sha256=r['payload_sha256'],limits='Broader cached context is discovery material, not accepted subclass eligibility; selection costs alone do not establish non-repetition.'))
 print('cached coverage inventory saved',flush=True)
