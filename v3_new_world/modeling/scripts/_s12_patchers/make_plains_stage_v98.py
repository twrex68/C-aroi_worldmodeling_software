"""Exact incremental source-window coverage; no different terrain selection.
REUSE CHECK: F97/F74 greedy coverage maximizes newly supported samples with
row-major ties. Repeated whole-frame cumsums are replaced by local updates.
Opt-in only; same source windows, footprint, core priority and equations.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v97.py').read_text(encoding='utf-8');new=old
a='retained=None, regional_bed_m=None, refresh_mutable_source_gradients=False):'
assert new.count(a)==1
new=new.replace(a,'retained=None, regional_bed_m=None, refresh_mutable_source_gradients=False, bounded_cover=False):')
a='    while np.any(free&~coverage):\n'
b='    owner=np.zeros(base.shape,np.int16) if retained is None else prior_owner.copy();best=np.full(base.shape,np.inf);texture=np.zeros(base.shape)\n'
start=new.index(a,new.index('def prepare_distinct_earth_target_neighbourhoods'))
end=new.index(b,start);legacy=new[start:end]
new=new[:start]+'''    if type(bounded_cover) is not bool:raise ValueError('Bounded cover must be boolean')
    if bounded_cover:
        for cy,cx in _incremental_source_cover(free,coverage,ry,rx):add(cy,cx,False)
    else:
'''+''.join('    '+line if line.strip() else line for line in legacy.splitlines(keepends=True))+new[end:]
a='north_step_m, feature_key, *, context_observer=None):'
assert new.count(a)==1
new=new.replace(a,'north_step_m, feature_key, *, context_observer=None, bounded_allocation=False):')
a='    arrays,context=prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,centres,feature_key)'
assert new.count(a)==1
new=new.replace(a,'''    if type(bounded_allocation) is not bool:raise ValueError('Bounded allocation must be boolean')
    arrays,context=prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,centres,feature_key,bounded_cover=bounded_allocation)''')
a="        np.ones((h,w-1)),np.ones((h-1,w)),rectangular_direct=True)"
assert new.count(a)==1
new=new.replace(a,"""        (np.broadcast_to(np.array(1.),(h,w-1)) if bounded_allocation else np.ones((h,w-1))),
        (np.broadcast_to(np.array(1.),(h-1,w)) if bounded_allocation else np.ones((h-1,w))),
        rectangular_direct=True,rectangular_bounded=bounded_allocation)""")
new+='''

def _incremental_source_cover(free, coverage, ry, rx):
    """Exact legacy greedy windows and row-major ties, with local updates.

    ALL terrain subclasses still need 6-12 varied GIS/imagery references and
    actual saved morphology/no-copy comparisons. Coverage is not fidelity.
    This yields centres only, with no changed geographic/source selection.
    """
    import heapq
    if free.shape!=coverage.shape or free.ndim!=2 or free.dtype.kind!='b' or coverage.dtype.kind!='b':
        raise ValueError('Source cover masks')
    if not isinstance(ry,int) or not isinstance(rx,int) or min(ry,rx)<1:raise ValueError('Source cover radii')
    kh,kw=2*ry+1,2*rx+1;h,w=free.shape
    if h<kh+4 or w<kw+4:raise ValueError('No acquired source window covers target')
    missing=free&~coverage
    if not missing.any():return
    integral=np.pad(missing.astype(np.int64),((1,0),(1,0)))
    np.cumsum(integral,axis=0,out=integral);np.cumsum(integral,axis=1,out=integral)
    counts=(integral[kh:,kw:]-integral[:-kh,kw:]-integral[kh:,:-kw]+integral[:-kh,:-kw]).astype(np.int32)
    del integral
    counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
    ch,cw=counts.shape;block=256;nbx=(cw+block-1)//block;nby=(ch+block-1)//block
    versions=np.zeros(nbx*nby,np.int64);heap=[]
    def refresh(by,bx):
        key=by*nbx+bx;versions[key]+=1
        ya,xa=by*block,bx*block;part=counts[ya:min(ya+block,ch),xa:min(xa+block,cw)]
        yy,xx=np.unravel_index(np.argmax(part),part.shape);value=int(part[yy,xx])
        heapq.heappush(heap,(-value,(ya+yy)*cw+xa+xx,key,int(versions[key])))
    for by in range(nby):
        for bx in range(nbx):refresh(by,bx)
    remaining=int(missing.sum())
    while remaining:
        while True:
            minus,index,key,version=heapq.heappop(heap)
            if version==versions[key]:break
        if minus>=0:raise ValueError('No acquired source window covers remaining target')
        a,b=divmod(index,cw)
        removed=missing[a:a+kh,b:b+kw].copy();amount=int(removed.sum())
        if amount!=-minus:raise ValueError('Incremental source coverage lost exact counts')
        missing[a:a+kh,b:b+kw]=False;remaining-=amount
        # Only windows intersecting newly covered samples can change counts.
        ya,yb=max(0,a-kh+1),min(ch,a+kh);xa,xb=max(0,b-kw+1),min(cw,b+kw)
        prefix=np.pad(removed.astype(np.int32),((1,0),(1,0)))
        np.cumsum(prefix,axis=0,out=prefix);np.cumsum(prefix,axis=1,out=prefix)
        yy=np.arange(ya,yb)-a;xx=np.arange(xa,xb)-b
        top=np.clip(yy,0,kh);bottom=np.clip(yy+kh,0,kh)
        left=np.clip(xx,0,kw);right=np.clip(xx+kw,0,kw)
        delta=prefix[bottom[:,None],right]-prefix[top[:,None],right]-prefix[bottom[:,None],left]+prefix[top[:,None],left]
        counts[ya:yb,xa:xb]-=delta
        counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
        if np.any(counts[ya:yb,xa:xb]<0):raise ValueError('Negative incremental coverage')
        for by in range(ya//block,(yb-1)//block+1):
            for bx in range(xa//block,(xb-1)//block+1):refresh(by,bx)
        yield a+ry,b+rx
'''
ast.parse(new);target=p/'l3_plains_stage_v98.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
