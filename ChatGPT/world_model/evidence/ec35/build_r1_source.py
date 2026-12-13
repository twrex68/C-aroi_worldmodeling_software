"""Construct exact variable-width coastal footprints for the five held eastern parcels."""
import os
from pathlib import Path
import subprocess
import tempfile
import traceback

import numpy as np
import rasterio

from coast import HERE,HELD,NAME,gather,frames,coordinates,receiving_west,trace,bounds,PREC
from install import geotiff
from edge_install import interval_area
from world_model.evidence.la33.verify import neighbour_faces
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.lp_production_store import publish


def construct(store,root,policy,tile,site,old,eastern,folder,out):
    row=site['source'];declared.require_inside('lp',row['native_bbox'],root=root)
    bind=load_json(store/row['construction'])
    f=row['frame'];bands=frames(f,site['contacts']);y,x=coordinates(bands)
    target,west,coasts=receiving_west(store,old,site['contacts'],bands)
    sid=bind['id']; prior_batch='eastern-contact-refit-v1-'+sid
    oldmf=load_json(store/'releases'/(prior_batch+'.json'))
    path=oldmf['summary']['result'];assert file_identity(store/path)==oldmf['files'][path]
    previous=load_json(store/path)
    prev=np.array([])
    if previous['status']=='REFIT_CORE_VERIFIED':
        npz=(Path(path).parent/'terrain.npz').as_posix()
        assert file_identity(store/npz)==oldmf['files'][npz]
        with np.load(store/npz) as packet:prev=packet['land_height_m']
    with rasterio.open(store/row['terrain']) as ds:z0=ds.read(1)
    np.savez(folder/'input.npz',original=z0,previous=prev,target=target)
    write(folder/'input.json',dict(frame=f,seam=bands[1]['row0']))
    subprocess.run([str(root/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(HERE/'form.py'),str(folder)],check=True)
    form=load_json(folder/'form.json');write(out/(sid+'-form.json'),form)
    if form['status']!='PASS':return dict(status='HOLD',site=sid,reason='registered relief or band crossing',latest=form['history'][-1])
    z=np.load(folder/'ground.npy');assert np.array_equal(z[:,-1],z0[:,-1]) and np.isfinite(z).all()
    arrows,oldterminal=trace(z,bands,store/bind['source_terrain'],old[bind['source_tile']]['frame'],west)
    with np.load(store/bind['source_packet']) as q,rasterio.open(store/bind['source_terrain']) as ds:
        dry=np.isfinite(ds.read(1));rec=q['receiver'];ids=np.arange(dry.size).reshape(dry.shape)
        end=np.where(dry,rec,ids).ravel()
        for _ in range(len(end).bit_length()):end=end[end]
        assert np.array_equal(end.reshape(dry.shape),oldterminal),'Previous eastern catchment changed'
    key=NAME+sid
    prefix='terrain/eastern-coastal-joins/'+key+'/'
    restart='restart/eastern-coastal-joins/'+key+'/'
    files={};items={};charts=[];area=0.
    for i,g in enumerate(bands):
        start=g['row0'];stop=start+g['H'];name=f'{sid}-{i+1}'
        npz=folder/(name+'.npz');tif=folder/(name+'.tif')
        np.savez_compressed(npz,land_height_m=z[start:stop],water_surface_m=np.full_like(z[start:stop],np.nan),
                            latitude=y[start:stop],longitude=x[start],receiver_in_join=arrows['receiver_in_join'][start:stop],
                            outlet_coast=arrows['outlet_coast'][start:stop],terminal_in_coast=arrows['terminal_in_coast'][start:stop],
                            external_receivers=arrows['external_receivers'])
        geotiff(tif,npz,dict(id=name,frame=g,district=row['district'],block=row['block']))
        for rel,local in ((prefix+tif.name,tif),(restart+npz.name,npz)):
            files[rel]=(local,file_identity(local))
        bb=bounds(g);size=interval_area(bb['W'],bb['S'],bb['E'],bb['N'])
        charts.append(dict(terrain=prefix+tif.name,restart=restart+npz.name,frame=g,area_km2=size))
        area+=size;items[name]=dict(row,terrain=str(tif),frame=g)
    context={k:v for k,v in eastern.items() if k!=tile}|old
    for chart in charts:
        a=bounds(chart['frame'])
        for other in context.values():
            b=bounds(other['frame'])
            assert min(a['E'],b['E'])-max(a['W'],b['W'])<=PREC or min(a['N'],b['N'])-max(a['S'],b['S'])<=PREC,other['tile']
    joins=neighbour_faces(items,context|items,store)
    assert len(joins)>=4 and max(j['max_step_m'] for j in joins)<=.800001,joins
    a=bounds(f);region=interval_area(a['W'],a['S'],a['E'],a['N'])
    overlap=sum(interval_area(*c['intersection']) for c in site['contacts'])
    assert abs(region-overlap-area)<1.e-7
    result=dict(status='QUALIFIED',site=sid,tile=tile,district=row['district'],block=row['block'],charts=charts,
                samples=z.size,area_km2=area,old_conflict_area_km2=overlap,original_east=bind['source_terrain'],
                original_west=[c['source'] for c in site['contacts']],coasts=[bind['source_terrain'],*coasts],joins=joins,
                westward_samples=int(np.count_nonzero(arrows['outlet_coast'])),registered_windows=form['selection'],
                registry=declared.record()['registry_sha256'],source_site=file_identity(store/row['terrain']))
    write(folder/'verified.json',result)
    report=restart+'verified.json';files[report]=(folder/'verified.json',file_identity(folder/'verified.json'))
    for source in (HERE/'build.py',HERE/'form.py',HERE/'coast.py'):
        digest=file_identity(source);files[restart+source.name]=(source,digest)
    receipt=publish(store,key,files,dict(report=report,site=sid,area_km2=area,samples=z.size),policy,folder)
    assert all(file_identity(store/r)==ident for r,(_,ident) in files.items())
    return dict(site=sid,status='CONSTRUCTED',manifest=receipt['manifest'],area_km2=area,samples=z.size)


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    old,eastern,sites=gather(store);holds=load_json(HELD)['held'];results=[]
    for tile in holds:
        key=NAME+tile.rsplit('-',1)[-1];release=store/'releases'/(key+'.json')
        if release.exists():
            summary=load_json(release)['summary']
            results.append(dict(status='REOPENED',manifest=release.name,site=summary['site']))
        else:
            with tempfile.TemporaryDirectory(dir=args.work) as tmp:
                try:res=construct(store,root,policy,tile,sites[tile],old,eastern,Path(tmp),args.out)
                except (AssertionError,ValueError) as exc:
                    res=dict(status='HOLD',site=tile,reason=str(exc),trace=traceback.format_exc())
                results.append(res)
        write(args.out/'RESULTS.json',results)


if __name__=='__main__':dispatch(main)
