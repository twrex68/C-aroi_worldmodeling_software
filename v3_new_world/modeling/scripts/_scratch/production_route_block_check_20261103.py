"""Qualification of computational partition invariance on saved fine terrain.
No terrain step, new geographic scope or full-production compliance claim.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,time,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_route_block_check_20261103';work=ev/'_w_prb_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import l3_source_support_v23 as S
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B','_s12_patchers/make_drainage_integrity_v13.py'],check=True,stdout=log,stderr=log)
  import l3_drainage_integrity_v12 as I0
  import l3_drainage_integrity_v13 as I
  functions=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
  before,after=functions(I0),functions(I);assert all(after[k]==v for k,v in before.items())
  p=read(ev/'repair25_approved_cycle_20261101.json')['profile_repair_review'];src=root/p['surface'];assert sha(src)==p['surface_sha256']
  with np.load(src) as f:z=f['height_m']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']);metric=g.geom_grid(np.arange(h),np.arange(w));seed=np.zeros(z.shape,bool);seed[tuple(ar['anchor_yx'])]=True
  start=time.perf_counter();raw=S.raw_drainage_transfer(z,np.ones(z.shape,bool),metric)['receivers'];args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  rec=njit(cache=False)(E.dinf_receivers.py_func)(z.ravel(),seed.ravel(),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX);rec=[q.reshape(z.shape) for q in rec];mono_seconds=time.perf_counter()-start
  results=[]
  for shape in ((512,w),(384,640)):
   start=time.perf_counter();count=0;cross=0;cells=0;maximum=0
   # Provider uses the identical registered metric; it creates no new grid.
   provider=lambda a,b,c,d:{k:metric[k][a:b,c:d] for k in ('gyy','gxy','gyx','gxx')}
   for box,d8,dinf in I.iter_raw_route_blocks(z,seed,provider,shape):
    y0,y1,x0,x1=box;sl=np.s_[y0:y1,x0:x1];assert np.array_equal(d8,raw[sl]);assert all(np.array_equal(q,v[sl]) for q,v in zip(dinf,rec));count+=1;cells+=d8.size;maximum=max(maximum,(min(h,y1+1)-max(0,y0-1))*(min(w,x1+1)-max(0,x0-1)))
    for index in (0,1):
     q=dinf[index];valid=(q>=0)&(dinf[index+2]>0);ry=np.maximum(q,0)//w;rx=np.maximum(q,0)%w;cross+=int(np.sum(valid&((ry<y0)|(ry>=y1)|(rx<x0)|(rx>=x1))))
   assert cells==z.size;results.append(dict(block_shape=list(shape),blocks=count,cells_checked=cells,max_read_block_cells=maximum,positive_dinf_cross_block_edges=cross,exact_d8_and_all_six_dinf_arrays=True,seconds=time.perf_counter()-start))
  refused=False
  try:next(I.iter_raw_route_blocks(z,seed,metric,(0,32)))
  except ValueError:refused=True
  assert refused and sha(src)==p['surface_sha256']
  report=dict(status='PARTITION_INVARIANCE_PASS_NOT_PRODUCTION_RELEASE',surface_sha256=sha(src),inherited_functions_ast_exact=len(before),monolithic_seconds=mono_seconds,partitions=results,invalid_partition_refused=True,
   code_sha256=sha(Path(I.__file__)),terrain_attempts=0,physical_steps=0,layouts=0,
   limitations=['Global graphs/metric and saved terrain were still resident for independent comparison. This does not prove bounded-memory global routing or an external-memory solver.','Numerical one-cell read support only; no claim of sufficient bank/process support.','Not wired into the production runner; bank/profile admission remains red on this saved context.','Timings include compilation and route computation, not source qualification, terrain fitting, global accumulation or full-pipeline runtime.'])
  (out/'READBACK.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
