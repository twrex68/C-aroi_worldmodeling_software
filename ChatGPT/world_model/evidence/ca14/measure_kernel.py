"""Bounded unchanged-kernel timing, analytical inputs with no saved terrain.

REUSE CHECK: measure drainage_contracts._interval_flood directly within the
existing component size. Earlier independent path-relaxation regressions
establish behavior; this adds measured scale and all-cell bound/path checks.
"""
import argparse,hashlib,json,time
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
from world_model.drainage_contracts import _interval_flood
records=[]
for size,warmup in ((128,True),(128,False),(256,False),(512,False)):
    y,x=np.mgrid[:size,:size];n=size*size
    origin=(100.+.5*(size-1-y)+.01*abs(x-size/2)).astype(np.float32)
    fixed=np.ones(origin.shape,bool);fixed[1:-1,1:-1]=False
    ports=np.zeros_like(fixed);ports[-1,:]=True
    lo=(origin-1.-np.sin(x*.23)*np.cos(y*.19)).astype(np.float32);hi=origin+2
    lo[fixed]=hi[fixed]=origin[fixed]
    vectors=tuple(np.full(n,value) for value in (.05,0.,0.,.031))
    start=time.perf_counter()
    levels,receiver,order,drops=_interval_flood(origin.ravel(),lo.ravel(),hi.ravel(),ports.ravel(),vectors,size,size,.005)
    seconds=time.perf_counter()-start
    assert len(order)==n and np.isfinite(levels).all()
    assert np.all(levels>=lo.ravel()) and np.all(levels<=hi.ravel())
    assert np.array_equal(levels[fixed.ravel()],origin[fixed])
    assert np.array_equal(receiver<0,ports.ravel())
    edge=receiver>=0;ids=np.flatnonzero(edge);dy=receiver[edge]//size-ids//size;dx=receiver[edge]%size-ids%size
    assert np.all(np.maximum(abs(dy),abs(dx))==1)
    assert np.all(drops[edge]>0) and np.all(levels[edge].astype(float)-levels[receiver[edge]]>=drops[edge])
    reached=ports.ravel().copy()
    for node in np.argsort(levels):
        if receiver[node]>=0:reached[node]=reached[receiver[node]]
    assert reached.all()
    records.append(dict(shape=[size,size],cells=n,compile_warmup=warmup,kernel_seconds=seconds,
        fixed_cells=int(fixed.sum()),reached_cells=int(reached.sum()),checked_witness_edges=int(edge.sum()),
        returned_array_bytes=sum(v.nbytes for v in (levels,receiver,order,drops))))
code=a.root/'ChatGPT/world_model/drainage_contracts.py'
result=dict(passed=True,code_sha256=hashlib.sha256(code.read_bytes()).hexdigest(),records=records,
    scientific_terrain=False,saved_terrain=False,source_grids=False,full_size_constructor_called=False,
    maximum_fixture_cells=262144,production_code_changed=False,full_run_seconds_estimate=None,
    limitations=['Temporary single-flood analytical cases, not whole producers or requested-terrain bisections.',
        'Different relief and heap frontiers can change cost; no certified full-size duration or peak follows.',
        'First128 case includes compilation; later cases use the already compiled kernel.'])
(a.out/'KERNEL_SCALE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
