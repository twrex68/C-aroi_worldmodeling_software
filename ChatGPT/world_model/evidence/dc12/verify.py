"""Reopen all boundary arrays and propagate incoming area through receiving charts."""
from collections import defaultdict
import json,hashlib
import numpy as np
from graph import R,route,edges,fixtures

def verify(D,out,read,write,verified,raster,river):
    fixtures()
    inventory=D/'inventory_r4/out'
    rows=read(inventory/'plain.json')
    paths=read(inventory/'other.json')
    index={}
    counts={}
    def records(job):
        return [json.loads(s) for s in (D/job/'out/records.jsonl').read_text().splitlines()]
    incoming=defaultdict(list)
    for r in records('east_r3'):
        assert r['saved_external_cells']==r['external_cells']
        with np.load(D/'east_r3/out'/(r['name']+'.npz')) as f:
            for (name,i,last),area in zip(r['external'],f['export_km2'],strict=True):
                incoming[name].append((i,last,float(area)))
    prior=[r for r in records('plains_r2') if 'error' not in r]
    assert len(prior)==923
    for batch,group in [
        ('plains_r2',prior),('east_r3',records('east_r3')),('islands_r1',records('islands_r1')),
        ('charts_r1',[r for r in records('charts_r1') if r['name'] in {'chart'+str(i) for i in (7,8,9,10,11,12,15,17,18,19)}]),
        ('detail_r1',records('detail_r1')),('remaining_r1',records('remaining_r1'))]:
        counts[batch]=0
        for r in group:
            name=r['name']
            assert name not in index and r['failed']==r['sinks']==0 and r['dry']>0
            if batch=='islands_r1':assert r['exits']==r['catalog_exits']
            path=D/batch/'out'/(name+'.npz')
            with np.load(path) as f:
                assert f['failed'].size==f['sinks'].size==0
                ids=f['edge']
                assert ids.size==r['edge_samples'] and np.all(ids[1:]>ids[:-1])
                assert np.isfinite(f['area']).all() and (f['area']>=0).all()
                assert (f['terminal']>=0).all() and f['receiver'].shape==ids.shape
            counts[batch]+=r['dry']
            index[name]=dict(batch=batch,dry=r['dry'],edges=len(ids),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    with np.load(D/'charts_r1/out/chart7.npz') as f:
        assert np.isclose(f['area'].max(),next(r for r in records('charts_r1') if r['name']=='chart7')['area_km2'])
        transfer=float(f['area'].max())
    with np.load(verified(paths[9])) as f:
        p=f['coords'].astype(int)
        z=f['height'].astype(float)
        n,h,w=z.shape
        t=int(f['terminal_index'])
        wet=f['terminal_wet'].astype(bool)
        z[t,~f['terminal_valid'].astype(bool)]=np.nan
        dry=np.isfinite(z)
        dry[t,wet]=False
        mp={tuple(q):i for i,q in enumerate(p.tolist())}
        i=mp[1783,5385]
        assert z[i,44,6]==112.73879279125505
        links=np.array([[[mp.get((a+y,b+x),-1) for x in (-1,0,1)] for y in (-1,0,1)] for a,b in p.tolist()],np.int32)
        lat=f['lat']-(p[:,0,None]*h+np.arange(h)+.5-h/2)*f['dy']
        rec=route(z,dry,R*np.deg2rad(float(f['dx']))*np.cos(np.deg2rad(lat)),float(R*np.deg2rad(f['dy'])),links)
        start=(i*h+44)*w+6
        end=start
        while rec[end]>=0:
            assert z.flat[rec[end]]<z.flat[end]
            end=rec[end]
        assert end//(h*w)==t and wet.flat[end%(h*w)] and z.flat[end]==0
        incoming['chart9'].append((start,end,transfer))
    def correct(name,rec):
        with np.load(D/index[name]['batch']/'out'/(name+'.npz')) as f:
            edge=f['edge']
            flux=f['area']
            terminal=f['terminal']
            np.testing.assert_array_equal(rec[edge],f['receiver'])
            positions=dict(zip(edge.tolist(),range(len(edge))))
            for i,last,volume in incoming[name]:
                assert terminal[positions[i]]==last and volume>0
                while True:
                    if i in positions:flux[positions[i]]+=volume
                    if rec[i]<0:break
                    i=int(rec[i])
                assert i==last
            np.savez_compressed(out/(name+'.npz'),edge=edge,area=flux,receiver=f['receiver'],terminal=terminal)
    correct('chart9',rec)
    for r in prior:
        name=r['name']
        if name not in incoming:continue
        _,h,w=r['shape']
        z=np.full((h,w),np.nan)
        dry=np.zeros_like(z,bool)
        for k,(y,x,a,b) in r['packets'].items():
            with np.load(verified(rows[k]['path'])) as f:
                l=f['land_height_m']
                s=f['water_surface_m']
                section=np.s_[y:y+a,x:x+b]
                valid=np.isfinite(l)|np.isfinite(s)
                z[section][valid]=np.where(np.isfinite(l),l,s)[valid]
                dry[section]|=np.isfinite(l)
        da,db=r['step']
        lat=r['origin'][0]+np.arange(h)*da
        _,_,rec=edges(name,z,dry,np.isfinite(z)&~dry,lat,-R*np.deg2rad(da),db)
        correct(name,rec)
    assert all((out/(k+'.npz')).exists() for k in incoming)
    counts['estuary']=read(D/'detail_r1/out/estuary.json')['increment']
    assert sum(counts.values())==485628878
    aff,(ground,stage)=raster(river)
    with np.load(verified(paths[6])) as ctl:
        i,j,h,w=map(int,ctl['site_box'])
    name='b24_74_00'
    with np.load(verified(rows[name]['path'])) as f:
        height,width=f['land_height_m'].shape
        assert height==h and name not in incoming
        sel=np.s_[i:i+h,j+w:j+w+width]
        ground[sel]=f['land_height_m']
        stage[sel]=f['water_surface_m']
    boundary=np.zeros_like(ground,bool)
    boundary[i:i+h,j:j+w]=True
    boundary[i+1:i+h-1,j+1:j+w-1]=False
    boundary[sel][[0,-1],:]=True
    boundary[sel][:,[0,-1]]=True
    wet=np.isfinite(stage)
    lat=aff[5]+(np.arange(len(stage))+.5)*aff[4]
    r,data,rec=edges('estuary',np.where(wet,stage,ground),np.isfinite(ground)&~wet,wet,lat,-R*np.deg2rad(aff[4]),aff[0],border=boundary)
    assert r['failed']==0 and r['dry']==index[name]['dry']+counts['estuary']
    np.savez_compressed(out/'estuary.npz',**data)
    index[name]['combined_edges']=r['edge_samples']
    assert len(index)==993
    for k in [*incoming,'estuary']:
        path=out/(k+'.npz')
        with np.load(path) as f:
            assert np.isfinite(f['area']).all() and (f['terminal']>=0).all()
        index[name if k=='estuary' else k]['updated_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    write('index.json',index)
    write('totals.json',dict(counts=counts,dry=sum(counts.values()),records=len(index),edge_samples=sum(r.get('combined_edges',r['edges']) for r in index.values()),
        corrected_groups=len(incoming),crossings=sum(map(len,incoming.values())),hill_area_km2=transfer,hill_terminal=int(end)))

