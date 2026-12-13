"""Reconstruct the side slopes from the common pre-grade surface by writer."""
from pathlib import Path
import hashlib,os,time
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter
from valley import drain,field,interface

def dispatch(data,src,start,mx,my,run,save,read,digest):
    prefix=run.name.startswith('prefix')
    out=run/'out'
    shape=tuple(data['shape'])
    ids=data['ids']
    y,x=np.unravel_index(ids,shape)
    points=(data['native_rows'][y]-start[0],data['native_cols'][x]-start[1])
    valid=np.zeros(shape,bool)
    valid.flat[ids]=True
    loc=np.full(shape,-1,np.int32)
    loc.flat[ids]=np.arange(len(ids))
    axis=data['axis']
    cells=np.ones(shape,bool)
    cells[tuple(axis.T)]=False
    d=distance_transform_edt(cells).ravel()[ids]*50
    st=data['station']
    sea=data['owner']==0
    seed=field(shape,15012).ravel()[ids]
    radius=data['radius'][st]
    level=data['stage'][st]
    depth=data['depth'][st]
    before=data['before']
    total=0.
    started=time.perf_counter()
    def part(k):
        t=time.perf_counter()
        r=radius[k]
        off=np.maximum(0,d[k]-r)
        wet=sea[k]|(d[k]<r)
        mix=1-np.exp(-off/1300)
        rise=.24+.0010*off+1.45*(1-np.exp(-off/260))
        bank=level[k]+np.maximum(.12,rise*(1-mix)+(before[k]-level[k])*mix+
                                 .25*seed[k]*(1-np.exp(-off/100)))
        base=level[k]-depth[k]
        bottom=np.where(sea[k],base,base+depth[k]*.78*np.minimum(1,(d[k]/r)**2))
        return np.where(wet,bottom,bank),np.where(wet,level[k],np.nan),time.perf_counter()-t

    history=[]
    for span,reverse in ((30,False),(80,True)):
        # The native plan owns its original cells. Review context inherits
        # the tile of its nearest trunk station, never another district.
        owner=src[span]['tile_owner'][points].astype(int)
        extra=~data['strip']
        offset=(src[span]['chainage_m'][-1]-data['along'][st[extra]])/(span*1000)
        owner[extra]=np.floor(offset).astype(int)
        assert np.all(owner>=0)
        writer=owner*100+data['owner']
        keys=sorted(np.unique(writer).tolist(),reverse=reverse)
        if prefix and reverse:break
        seen=np.zeros(len(ids),np.int8)
        result=np.full((2,len(ids)),np.nan)
        shared=0
        for pos,key in enumerate(keys):
            mask=writer==key
            core=ids[mask]
            # Same one-cell square halo in increasing flat index order.
            assert not valid[[0,-1]].any() and not valid[:,[0,-1]].any()
            w=shape[1]
            halo=np.unique(core[:,None]+np.array([dy*w+dx for dy in (-1,0,1) for dx in (-1,0,1)]))
            k=loc.ravel()[halo]
            k=k[k>=0]
            shard='part'+str(key)+'.npz'
            if not reverse and pos<3 and not prefix:
                parent=run.parent/'prefix_r1/out'
                manifest=read(parent/'PREFIX.json')
                assert manifest['pid']!=os.getpid()
                assert digest(parent/shard)==manifest['parts'][shard]
                with np.load(parent/shard) as f:
                    np.testing.assert_array_equal(k,f['indexes'])
                    z,s=f['z'],f['s']
            else:
                z,s,spent=part(k)
                total+=spent
            if prefix:
                np.savez_compressed(out/shard,indexes=k,z=z,s=s)
                if pos==2:
                    save('PREFIX.json',dict(pid=os.getpid(),parts={q.name:digest(q) for q in out.glob('part*.npz')}))
                    return
                continue
            common=seen[k]>0
            shared+=int(common.sum())
            for i,v in enumerate((z,s)):
                np.testing.assert_array_equal(result[i,k[common]].view('u8'),v[common].view('u8'))
                result[i,k]=v
            seen[k]+=1
        assert (seen>0).all()
        wet=np.zeros(shape,bool)
        wet.flat[ids]=np.isfinite(result[1])
        raw=np.full(shape,np.nan)
        raw.flat[ids]=np.where(wet.ravel()[ids],result[1],result[0])
        begin=time.perf_counter()
        interface(raw.T,valid.T,wet.T,data['native_cols'])
        fixed=drain(raw,valid,wet).ravel()[ids]
        dt=time.perf_counter()-begin
        after=np.where(np.isfinite(result[1]),result[0],fixed)
        for actual,expected in [(after,data['ground']),(result[1],data['water'])]:
            np.testing.assert_array_equal(actual.view('u8'),expected.view('u8'))
        history.append(dict(span_km=span,keys=keys,shared_reads=shared,overlap_cells=int((seen>1).sum()),
                            repaired=int((after!=result[0]).sum()),repair_seconds=dt))
    save('REPLAY.json',dict(pid=os.getpid(),resumed=3,orders=history,cell_math_seconds=total,
        elapsed_seconds=time.perf_counter()-started,all_equal=True))




