"""Recompute geographic spacings and outlet levels and install verified drainage controls for district construction."""
import argparse
import json
import os
import traceback
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.lp_drawn_channel_stages import NETWORK,NETWORK_SHA256
from world_model.lp_river_meanders import TRANSFORM
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
EV=HERE.parent

def main(work,out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    built=HERE/'build_r1/out';meta=load_json(built/'GRADES.json');head=meta['lake_stage_m']
    points=built/'all-drawn-receiver-grades-50m.npz';marked=built/'both-marked-outlet-grades-50m.npz'
    for p in (points,marked):assert file_identity(p)==meta['files'][p.name]
    with np.load(store/'water/24-74/absolute-channel-network.npz') as f:
        h=dict(zip(map(tuple,f['native_yx']),f['water_surface_m']))
        marine=set(map(tuple,f['marine_contacts_yx']))
    with np.load(points) as f:
        a=f['stations'];off=f['offsets'];sources=f['source_yx'];targets=f['receiver_yx']
    graph=dict(zip(map(tuple,sources),map(tuple,targets)))
    assert len(graph)==len(h)==len(off)-1==6235
    cache={p:p for p in marine};max_pitch=0.;max_err=0.
    for p in sorted(graph,key=h.__getitem__):
        q=graph[p];assert q in cache and h[p]>h.get(q,0.);cache[p]=cache[q]
    for p,q,l,r in zip(sources,targets,off,off[1:]):
        d,la,lo,z=a[l:r].T
        physical=1000*gc_km(la[:-1],lo[:-1],la[1:],lo[1:])
        max_pitch=max(max_pitch,float(physical.max()))
        max_err=max(max_err,float(abs(np.diff(d)-physical).max()))
        assert (np.diff(z)<=0).all() and z[0]==h[tuple(p)] and z[-1]==h.get(tuple(q),0.)
        if tuple(q) in marine:
            assert np.any((np.diff(z)==0)&(z[1:]==0)) and not np.any((np.diff(z)==0)&(z[1:]>0))
        else:assert np.all(np.diff(z)<0)
    assert file_identity(NETWORK)['sha256']==NETWORK_SHA256
    with np.load(NETWORK) as f:lake=f['lake_contacts_yx']
    tr=NativeTransform.from_json(data/TRANSFORM)
    entrances=[]
    for p in lake:
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            q=tuple(p+[dy,dx])
            if q not in h:continue
            from world_model.lp_channel_stage_profiles import sample_receiver
            boundary=(p+q)/2
            v=sample_receiver(tr.latlon(*p),tr.latlon(*boundary),1.,0.);v[:,3]=head
            u=sample_receiver(tr.latlon(*boundary),tr.latlon(*q),1.,0.)
            u[:,0]+=v[-1,0];u[:,3]=h[q]+(head-h[q])*u[:,3]
            z=np.vstack((v,u[1:]));z[0,3]=head;z[-1,3]=h[q]
            assert np.all(np.diff(z[:,3])<=0) and np.any(np.diff(z[:,3])<0)
            dd=1000*gc_km(z[:-1,1],z[:-1,2],z[1:,1],z[1:,2])
            assert max(dd)<=50.000001 and abs(dd-np.diff(z[:,0])).max()<1e-5
            entrances.append((p,q,z))
    assert len({tuple(p) for p,_,_ in entrances})==len(lake)
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    lp=work/'lake-approaches-50m.npz';np.savez_compressed(lp,lake_yx=[a for a,b,z in entrances],channel_yx=[b for a,b,z in entrances],
        stations=np.concatenate([z for a,b,z in entrances]),offsets=np.r_[0,np.cumsum([len(z) for a,b,z in entrances])])
    ms=[]
    with np.load(marked) as f:
        arr=f['stations'];offsets=f['offsets']
        for l,r in zip(offsets,offsets[1:]):
            d,la,lo,z=arr[l:r].T
            np.testing.assert_allclose(z,head*(1-d/d[-1]),rtol=0,atol=1e-9)
            assert z[0]==head and z[-1]==0 and np.all(np.diff(z)<0)
            dd=1000*gc_km(la[:-1],lo[:-1],la[1:],lo[1:])
            max_err=max(max_err,float(abs(np.diff(d)-dd).max()))
            max_pitch=max(max_pitch,float(dd.max()))
            ms.append(dict(length_km=float(d[-1]/1000),stations=len(z),mean_fall_m_per_km=float(head*1000/d[-1])))
    assert len(ms)==2 and max_pitch<50.000001 and max_err<1e-5
    prefix='drainage/northeastern-lake/fine-grades-v1/'
    storepaths={prefix+p.name:p for p in (points,marked,lp,built/'GRADES.json')}
    stats=dict(native_receivers=len(graph),sample_records=meta['graded_stream_station_records'],lake_native_contacts=len(lake),
          lake_to_channel_faces=len(entrances),actual_receiving_ocean_cells=len({cache[p] for p in graph}),marked_routes=ms,
          maximum_step_m=max_pitch,max_chainage_error_m=max_err,source_lake_stage_m=head,files=list(storepaths),
          coastal_tile_override='water/northeastern-drawn-river/24-74/estuary-50m.tif',
          scope='Drainage-grade samples. Read constructed terrain at its actual grid positions; all other bed geometry remains district work.')
    result=publish(store,'northeastern-lake-complete-water-grade-controls-v1',{k:(p,file_identity(p)) for k,p in storepaths.items()},stats,policy,work)
    for name,p in storepaths.items():assert file_identity(p)==file_identity(store/name)
    (out/'VERIFIED.json').write_text(json.dumps(dict(status='PASS',release=result,**stats),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
