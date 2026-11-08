"""Prove exact window selection, then measure full-frame allocation coverage.
Analytic fixtures only; no Earth terrain field or candidate is produced.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,runpy,time,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_cover_qualification_20261103';work=ev/'_w_pcq_20261103'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_plains_stage_v97 as old
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v98.py'))
 import l3_plains_stage_v98 as new
 def functions(mod):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(mod.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 aa=functions(old);bb=functions(new);changed=('prepare_distinct_earth_target_neighbourhoods','prepare_holistic_earth_seed')
 same=[k for k in aa if k not in changed];assert all(aa[k]==bb[k] for k in same)
 def legacy(free,covered,ry,rx):
  cover=covered.copy();result=[];kh,kw=2*ry+1,2*rx+1
  while np.any(free&~cover):
   missing=free&~cover;integral=np.pad(missing.astype(np.int64),((1,0),(1,0))).cumsum(0).cumsum(1)
   counts=integral[kh:,kw:]-integral[:-kh,kw:]-integral[kh:,:-kw]+integral[:-kh,:-kw]
   counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
   a,b=np.unravel_index(np.argmax(counts),counts.shape)
   if counts[a,b]<=0:raise ValueError('Uncoverable')
   result.append((int(a+ry),int(b+rx)));cover[a:a+kh,b:b+kw]|=free[a:a+kh,b:b+kw]
  return result
 rng=np.random.default_rng(418);cases=[]
 for h,w,ry,rx in ((20,23,2,3),(65,78,9,6),(273,519,17,23),(601,541,23,29)):
  for mode in ('full','holes','retained'):
   free=np.zeros((h,w),bool);free[2:-2,2:-2]=True
   if mode=='holes':free&=rng.random(free.shape)>.37
   covered=np.zeros_like(free)
   if mode=='retained':covered[2:h//2,2:w//2]=True
   expected=legacy(free,covered,ry,rx);actual=list(new._incremental_source_cover(free,covered,ry,rx))
   assert actual==expected
   cases.append(dict(shape=[h,w],radii=[ry,rx],mode=mode,windows=len(actual),centres_exact=True))
 empty=np.zeros((20,20),bool);assert list(new._incremental_source_cover(empty,empty,3,3))==[]
 invalid=empty.copy();invalid[0,0]=True
 try:list(new._incremental_source_cover(invalid,empty,3,3))
 except ValueError:pass
 else:raise AssertionError('Out-of-support sample accepted')
 # Full placement on analytic source fixtures: stable RNG sequence, source
 # windows, ownership, sampled differences and reports must remain bit exact.
 h,w=460,1380;free=np.zeros((h,w),bool);free[2:-2,2:-2]=True
 y=np.arange(h)[:,None];x=np.arange(w)[None,:];base=200+.003*x-.002*y
 centres=[[130,160],[130,690],[130,1220],[330,160],[330,690],[330,1220]]
 yy=np.arange(480)[:,None];xx=np.arange(480)[None,:]
 banks=[dict(id='analytic_'+str(i),height_m=30*np.sin((xx+i*7)/37)+20*np.cos((yy+i*3)/53)+.05*xx-.03*yy,step_m=25.,accepted_window_yx=[120,120]) for i in range(6)]
 args=(base,free,banks,np.full(h,24.9),25.,centres,'allocation_fixture')
 a,qa=old.prepare_distinct_earth_target_neighbourhoods(*args)
 b,qb=new.prepare_distinct_earth_target_neighbourhoods(*args,bounded_cover=True)
 assert qa==qb and set(a)==set(b) and all(np.array_equal(a[k],b[k]) for k in a)
 write('FIXTURES.json',dict(status='PASS',greedy_cases=cases,full_source_placement_bit_exact=True,source_windows=len(qa['placements']),inherited_functions_exact=len(same),producer_sha256=sha(new.__file__)))
 print('small exact allocation checks passed',flush=True)
 del a,b,base,free,banks,qa,qb
 frames=read(ev/'production_single_grid_20261103_r3/READBACK.json')['candidate_frames']
 frame=next(x['frame'] for x in frames if x['id']=='parent_tributary');h,w=frame['H'],frame['W']
 free=np.ones((h,w),bool);free[:2]=False;free[-2:]=False;free[:,:2]=False;free[:,-2:]=False;coverage=np.zeros_like(free)
 # Same full valid domain and qualified 6-km windows; no target centres or
 # source choices adopted. This is a memory/runtime fixture only.
 ry=rx=117;started=time.perf_counter();windows=list(new._incremental_source_cover(free,coverage,ry,rx));elapsed=time.perf_counter()-started
 for cy,cx in windows:coverage[cy-ry:cy+ry+1,cx-rx:cx+rx+1]=True
 assert np.all(coverage[free]) and not coverage[~free].any()
 write('READBACK.json',dict(status='FULL_FRAME_COVER_ALLOCATION_QUALIFIED_NOT_TERRAIN',frame_cells=h*w,covered_cells=int(free.sum()),
  coverage_seconds=elapsed,windows=len(windows),exact_small_fixture='FIXTURES.json',source_choices_adopted=False,
  natural_banks_qualified=False,terrain_attempts=0,layouts=0,producer_sha256=sha(new.__file__)))
 print(json.dumps(dict(seconds=elapsed,windows=len(windows))),flush=True)
