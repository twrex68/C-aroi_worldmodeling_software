"""Restartable regional dispatch for approved fjord relief, source plate by source plate."""
import os
import tempfile
import time
from pathlib import Path
import numpy as np
import rasterio
from build import (APPROVED,HERE,MASTER,POLICY,SIZE,STORE,Geography,dispatch,file_identity,
    load_json,publish,save,signed_profiles,tile,write)
from world_model.obligations import declared

def completed(reg):
    """Read the latest verified regional installation and any completed intervening batches."""
    catalog=[]
    for path in (STORE/'restart/fjords/v5').glob('northern-*/installation.json'):
        doc=load_json(path)
        if doc['registry']==reg:catalog.append((doc['plots'],doc,path))
    if not catalog:raise ValueError('No independently checked five-plate installation')
    _,proven,path=max(catalog,key=lambda row:row[0])
    queue=load_json(STORE/proven['queue'])
    result={tuple(r['tile']):r for r in queue['completed']}
    deferred={}
    for provisional in sorted(HERE.glob('regional_r*/out/BUILT.json')):
        batch=load_json(provisional)
        for rec in batch['products']:result[tuple(rec['tile'])]=rec
        for rec in batch['deferred']:deferred[tuple(rec['tile'])]=rec
    return result,deferred,str(path)

def produce(a):
    started=time.monotonic()
    base=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=base)
    reg=declared.record()['registry_sha256']
    assert reg==load_json(HERE.parent/'br33/BINDING_INPUTS.json')['registry_sha256']
    previous,parked,starting_index=completed(reg)
    plan=load_json(HERE/'sites_r2/out/SITES.json');bykey={tuple(r['tile']):r for r in plan['queue']}
    # Complete the exposed coastal rock in the F2 review and use the ruled outer
    # shelf as a fixed receiving bed on the first mixed LP-F5 window.
    first=[(-97,-59),(-52,119)]
    todo=[bykey[key] for key in first if key in bykey and previous.get(key,{}).get('version',0)<4 and key not in parked]
    queued={tuple(r['tile']) for r in todo}
    groups=[[c for c in plan['queue'] if c['plate']==p and tuple(c['tile']) not in previous
             and tuple(c['tile']) not in parked and tuple(c['tile']) not in queued] for p in range(1,6)]
    for j in range(max(map(len,groups))):
        for group in groups:
            if j<len(group):todo.append(group[j])
    geo=Geography(base,signed_profiles());policy=load_json(POLICY)
    reviewed=load_json(APPROVED);ref=Path(reviewed['terrain'])
    results=[];deferred=[]
    def checkpoint():
        save(a.out/'BUILT.json',dict(status='PASS',registry=reg,starting_verified_index=starting_index,
            products=results,deferred=deferred,started_with=len(previous),seconds=time.monotonic()-started))
    with rasterio.open(STORE/MASTER) as ds,rasterio.open(ref) as accepted:
        for site in todo:
            if results and (len(results)>=24 or time.monotonic()-started>425.):break
            if time.monotonic()-started>490.:break
            rc=tuple(site['tile'])
            candidate,reason=tile(geo,ds,accepted,rc,regional=True)
            if candidate is None:
                deferred.append(dict(tile=list(rc),plate=site['plate'],branch=site['branch'],reason=reason))
                checkpoint();continue
            data,aff,metrics,masks=candidate
            token=f"p{site['plate']}-r{rc[0]}-c{rc[1]}-v4"
            with tempfile.TemporaryDirectory(dir=a.work) as tmp:
                local=Path(tmp);tif=local/'terrain.tif';write(tif,data,ds.crs,aff)
                with rasterio.open(tif) as raster:np.testing.assert_array_equal(raster.read(),data)
                ident=file_identity(tif);suffix=ident['sha256'][:10]
                prefix='fjords/v5/'+token+'-'+suffix
                terrain='terrain/'+prefix+'/terrain.tif';mask='restart/'+prefix+'/owned.npz'
                packed=local/'owned.npz';np.savez_compressed(packed,**masks)
                rec=dict(**site,**metrics,source_plan=plan['source'],terrain=terrain,identity=ident,
                    ownership=mask,approved=file_identity(ref),registry=reg,stage_m=0.,pitch_m=50.,context_m=8000.,
                    bounds=[aff.c,aff.f-SIZE*50.,aff.c+SIZE*50.,aff.f],prior_same_window=previous.get(rc,{}).get('terrain'),
                    producer={p.name:file_identity(p) for p in (HERE/'build.py',HERE/'banks.py',
                        HERE/'bay.py',HERE/'regional_support.py',HERE/'regional.py',HERE.parent/'fv31/form.py',HERE.parent/'fv32/relief.py')})
                doc=local/'restart.json';save(doc,rec)
                files={terrain:(tif,ident),mask:(packed,file_identity(packed)),'restart/'+prefix+'/restart.json':(doc,file_identity(doc))}
                pub=publish(STORE,'fjord-v5-'+token+'-'+suffix,files,
                    dict(scope='Approved fjord with connected bay, coastal rock and existing shelf',registry=reg),policy,local)
                results.append(dict(**rec,release=pub['manifest']))
                checkpoint()
    checkpoint()
    if not results and todo and not deferred:raise ValueError('Dispatch made no progress')

if __name__=='__main__':
    dispatch(produce)
