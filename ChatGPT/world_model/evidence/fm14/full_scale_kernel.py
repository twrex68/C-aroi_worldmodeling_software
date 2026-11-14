"""Extend ca14's analytical flood proof to the registered inland array dimensions.

REUSE CHECK: unchanged drainage_contracts._interval_flood and ca14/measure_kernel.
Only a temporary monotone plane is used, with chunked independent edge checks.
No producer, source grid, generated terrain artifact or layout is involved.
"""
import argparse,ctypes,hashlib,json,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in
            ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
    memory=Memory();memory.length=ctypes.sizeof(memory)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory))
    assert memory.available>=24*1024**3,'Need 24 GiB available before the 16 GiB bounded proof'
    import numpy as np
    from world_model.drainage_contracts import _interval_flood
    h,w=4179,2839;n=h*w
    origin=np.broadcast_to((100.+.5*(h-1-np.arange(h)))[:,None],(h,w)).astype(np.float32).ravel()
    lower=origin.copy();upper=origin.copy()
    ports=np.zeros(n,bool);ports[-w:]=True
    vectors=tuple(np.full(n,value,dtype=np.float64) for value in (.05,0.,0.,.031))
    # Touch a caller reserve matching the measured iterative flood-entry census.
    # This is a planning surrogate, not a measured full producer live set.
    caller_target=4950462216-141*n
    analytical_bytes=sum(v.nbytes for v in (origin,lower,upper,ports,*vectors))
    ballast=np.empty(caller_target-analytical_bytes,dtype=np.uint8);ballast.fill(1)
    start=time.perf_counter()
    levels,receiver,order,drops=_interval_flood(origin,lower,upper,ports,vectors,h,w,.005)
    kernel_seconds=time.perf_counter()-start
    checked=0;minimum_drop=float('inf')
    for lo in range(0,n,200000):
        hi=min(n,lo+200000);ids=np.arange(lo,hi);rr=receiver[lo:hi]
        assert np.array_equal(levels[lo:hi],origin[lo:hi])
        assert np.array_equal(rr<0,ports[lo:hi])
        edge=rr>=0;ii=ids[edge];jj=rr[edge]
        assert np.all(jj<n)
        dy=jj//w-ii//w;dx=jj%w-ii%w
        assert np.all(np.maximum(abs(dy),abs(dx))==1)
        length=np.hypot(dy*.05,dx*.031)*1000.
        fall=origin[ii].astype(float)-origin[jj].astype(float)
        expected=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
        assert np.allclose(drops[ii],expected,rtol=1e-14,atol=1e-14)
        assert np.all(expected>0) and np.all(levels[ii].astype(float)-levels[jj]>=expected)
        if len(ii):minimum_drop=min(minimum_drop,float(expected.min()))
        checked+=len(ii)
    assert len(order)==n and checked==n-w
    # A finite graph with strict descent on every edge and only declared ports
    # as terminals has no cycles, so all cells reach a port independently of order.
    report=dict(passed=True,shape=[h,w],cells=n,checked_edges=checked,ports=w,
        exact_levels_cells=n,all_cells_reach_ports=True,reachability_proof='Strict descent on every edge of a finite graph; only ports are terminals.',
        minimum_declared_drop_m=minimum_drop,kernel_seconds=kernel_seconds,
        caller_reserve_bytes=caller_target,analytical_caller_bytes=analytical_bytes,ballast_bytes=ballast.nbytes,
        named_kernel_bytes=141*n,available_physical_bytes_before=memory.available,
        code_sha256=hashlib.sha256((a.root/'ChatGPT/world_model/drainage_contracts.py').read_bytes()).hexdigest(),
        temporary_analytical_only=True,saved_terrain=False,source_grids=False,constructor_called=False,
        full_producer_measured=False,limitations=['Single monotone plane, including compilation, not the real inland field.',
            'Heap storage reserves capacity but untouched pages are not a worst-frontier RSS measurement.',
            'Caller ballast is a conservative overlap surrogate from the small census, not actual full-size producer objects.',
            'No iterative searches, native descriptor/tree/FFT/filter workspaces or journal publication measured.'])
    (a.out/'FULL_SCALE.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
