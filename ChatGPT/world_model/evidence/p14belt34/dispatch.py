"""Reconstruct the side slopes from the common pre-grade surface by writer."""
from pathlib import Path
import hashlib,os,time
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter
from world_model.evidence.p612.valley import drain, interface, deliver
from world_model.production_research.floodplain import bend_frame, ease
from world_model.production_research.belt import landforms, smooth_support, fit

def dispatch(parent_data,data,src,start,mx,my,run,save,read,digest):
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
    dy,dx=y-axis[data['station'],0], x-axis[data['station'],1]
    st=data['station']
    frame=bend_frame(axis*50.,50.)
    distance=np.hypot(dy,dx)*50.
    lateral=(dy*frame[st,0]+dx*frame[st,1])*50.
    weight=ease((310-np.maximum(abs(y+data['lo'][0]),abs(x+data['lo'][1])))/85.)
    background=data['before']-data['stage'][st]-4.8-.00076*distance
    wet0=np.isfinite(parent_data['water'])
    belt=(weight>0)&(distance<13*data['radius'][st])&~wet0
    support=np.maximum(abs(y+data['lo'][0]),abs(x+data['lo'][1]))<=365
    bend=np.zeros(len(ids))
    bend[support]=smooth_support(y[support],x[support],frame[st[support],2],9.)
    fabric=np.zeros(len(ids))
    fabric[support]=smooth_support(y[support],x[support],background[support]/1.43,4.)
    def project(raw,wet):
        # Two-cell halo beyond all possible modified stencils.
        clip=tuple(slice(-v-320,-v+321) for v in data['lo'])
        fixed=raw.copy()
        old=np.where(wet0,parent_data['water'],parent_data['ground'])
        fixed.flat[ids]=old
        editable=np.zeros_like(valid)
        editable.flat[ids]=belt
        fixed[clip]=fit(fixed[clip].copy(),raw[clip].copy(),editable[clip].copy(),
                              valid[clip].copy(),wet[clip].copy())
        return fixed
    total=0.
    started=time.perf_counter()
    def part(k):
        t=time.perf_counter()
        z=parent_data['ground'][k].copy()
        s=parent_data['water'][k]
        use=belt[k]
        i=k[use]
        j=st[i]
        r=data['radius'][j]
        z[use]=landforms(z[use],data['stage'][j],distance[i]-r,r,data['depth'][j],
                     lateral[i],bend[i],fabric[i],weight[i])
        return z,s,time.perf_counter()-t

    if run.name.startswith('build'):
        z,s,_=part(np.arange(len(ids)))
        wet=np.zeros(shape,bool)
        wet.flat[ids]=np.isfinite(s)
        raw=np.full(shape,np.nan)
        raw.flat[ids]=np.where(np.isfinite(s),s,z)

        np.savez_compressed(out/"UNCONSTRAINED.npz",ground=z)
        fixed=project(raw,wet)
        stations=np.zeros(shape,np.int32)
        stations.flat[ids]=st
        data['flow_out'],data['sediment_out']=deliver(fixed,valid,wet,stations,len(axis))
        data['ground']=np.where(np.isfinite(s),z,fixed.ravel()[ids])
        diff=abs(data['ground']-parent_data['ground'])
        lift=(fixed-raw).ravel()[ids]
        def receivers(z):
            t=np.flatnonzero((weight>0)&~wet0)
            t=ids[t]
            best=np.zeros(len(t))
            rec=np.zeros(len(t),np.int32)
            flat=z.ravel()
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if not (dx or dy):continue
                    delta=dy*shape[1]+dx
                    slope=(flat[t]-flat[t+delta])/(50*np.hypot(dx,dy))
                    take=slope>best
                    rec[take]=delta
                    best[take]=slope[take]
            return rec
        raw.flat[ids]=np.where(wet0,parent_data['water'],parent_data['ground'])
        mismatch=int((receivers(raw)!=receivers(fixed)).sum())
        np.savez_compressed(out/'SURFACE.npz',**data)
        save('BUILD.json',dict(proposal=digest(out/"UNCONSTRAINED.npz"),receiver_changes=mismatch,surface=digest(out/'SURFACE.npz'),changed=int((diff>0).sum()),
             outside=int(((diff>0)&(weight==0)).sum()),maximum=float(diff.max()),
             lifted=int((lift>0).sum()),max_lift=float(lift.max())))
        return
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
                parent=run.parent/'prefix_r3/out'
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

        fixed=project(raw,wet).ravel()[ids]
        dt=time.perf_counter()-begin
        after=np.where(np.isfinite(result[1]),result[0],fixed)
        for actual,expected in [(after,data['ground']),(result[1],data['water'])]:
            np.testing.assert_array_equal(actual.view('u8'),expected.view('u8'))
        history.append(dict(span_km=span,keys=keys,shared_reads=shared,overlap_cells=int((seen>1).sum()),
                            repaired=int((after!=result[0]).sum()),repair_seconds=dt))
    save('REPLAY.json',dict(pid=os.getpid(),resumed=3,orders=history,cell_math_seconds=total,
        elapsed_seconds=time.perf_counter()-started,all_equal=True))
