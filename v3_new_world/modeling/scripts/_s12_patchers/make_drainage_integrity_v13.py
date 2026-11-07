"""Same-line read-only raw-graph blocking; all v12 behavior unchanged.
Reuse exact E4 D8/E7 Dinf kernels; no new solver, runner or source reader.
"""
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'l3_drainage_integrity_v12.py').read_text(encoding='utf-8')
fn=r'''def iter_raw_route_blocks(surface_m, seeds, metric, block_shape):
    """Yield exact whole-frame receiver IDs from bounded numerical blocks.

    One-cell read overlap supplies ONLY the existing local kernel stencil;
    it does not qualify banks, physical-process support, or geographic extent.
    All terrain families still need 6-12 qualified varied GIS/imagery examples
    before/after shaping. This function changes no terrain or acceptance gate.
    metric may be registered arrays or a callable(y0,y1,x0,x1) for bounded reads.
    Current graph indices remain int32, matching inherited integrity code.
    """
    import cearoi_erosion_v4 as d8_engine
    import cearoi_erosion_v7 as dinf_engine
    z=np.asarray(surface_m);s=np.asarray(seeds)
    if z.ndim!=2 or s.shape!=z.shape or s.dtype.kind!='b' or not all(z.shape):raise ValueError('Registered nonempty terrain/seeds required')
    if len(block_shape)!=2 or any(type(n) is not int or n<1 for n in block_shape):raise ValueError('Positive integer block shape required')
    h,w=z.shape
    if z.size>np.iinfo(np.int32).max:raise ValueError('Inherited int32 graph extent exceeded')
    d8=njit(cache=False)(d8_engine.steepest_receivers.py_func);dinf=njit(cache=False)(dinf_engine.dinf_receivers.py_func)
    for y0 in range(0,h,block_shape[0]):
        y1=min(h,y0+block_shape[0])
        for x0 in range(0,w,block_shape[1]):
            x1=min(w,x0+block_shape[1]);a=max(0,y0-1);b=min(h,y1+1);c=max(0,x0-1);d=min(w,x1+1)
            bed=np.ascontiguousarray(z[a:b,c:d],np.float64);seed=np.ascontiguousarray(s[a:b,c:d]);bh,bw=bed.shape
            if not np.isfinite(bed).all():raise ValueError('Nonfinite read support')
            vectors=metric(a,b,c,d) if callable(metric) else {k:metric[k][a:b,c:d] for k in ('gyy','gxy','gyx','gxx')}
            args=[]
            for k in ('gyy','gxy','gyx','gxx'):
                v=np.asarray(vectors[k]);
                if v.shape!=bed.shape or not np.isfinite(v).all():raise ValueError('Registered finite metric required')
                args.append(np.ascontiguousarray(v,np.float32).ravel())
            if np.any(args[0]*args[3]-args[1]*args[2]==0):raise ValueError('Degenerate metric')
            raw,_=d8(bed.ravel(),np.zeros(bed.size,bool),*args,bh,bw,False)
            rec=dinf(bed.ravel(),seed.ravel(),*args,bh,bw,False,dinf_engine._F_CDY,dinf_engine._F_CDX,dinf_engine._F_DDY,dinf_engine._F_DDX)
            core=np.s_[y0-a:y1-a,x0-c:x1-c]
            def take(q,remap=False):
                v=q.reshape(bed.shape)[core].copy()
                if remap:
                    valid=v>=0;v[valid]=(v[valid]//bw+a)*w+(v[valid]%bw+c)
                return v
            yield (y0,y1,x0,x1),take(raw,True),tuple(take(q,i<2) for i,q in enumerate(rec))

'''
marker='if __name__ == "__main__":\n    main()';assert old.count(marker)==1;new=old.replace(marker,fn+marker);target=p/'l3_drainage_integrity_v13.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
