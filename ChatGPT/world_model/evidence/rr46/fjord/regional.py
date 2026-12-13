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
from world_model.obligations.epoch import permits_fjord_checkpoint,require_fjord_epoch,supports_local_wave,fjord_product_tag
from batches import committed_indices,save_group,verified_installation
from faces import fit_faces
from fine import FineGeography,constrain,DIGEST
from build import previous as prior_pair,NO
from regional_support import shelf

def completed(reg):
    """Read the latest verified regional installation and any completed intervening batches."""
    proven,queue=verified_installation(STORE,reg)
    if not proven:raise ValueError('No independently checked five-plate installation')
    result={tuple(r['tile']):r for r in queue['completed']}
    deferred={tuple(r['tile']):r for r in queue['deferred']}
    # The shelf-aware revision can build the former R13 halo deferral.
    deferred={k:v for k,v in deferred.items() if '250 m outer shelf' not in v['reason']}
    here=Path(os.environ.get('CEAROI_FJORD_ROUND',HERE))
    for provisional in sorted(here.glob('regional_r*/out/BUILT.json')):
        receipt=here/(provisional.parents[1].name+'_owner.result.json')
        if not receipt.is_file() or load_json(receipt)['exit_code']!=0:continue
        batch=load_json(provisional)
        if not supports_local_wave(batch,reg):continue
        for rec in batch['products']:result[tuple(rec['tile'])]=rec
        for rec in batch['deferred']:deferred[tuple(rec['tile'])]=rec
    loaded=committed_indices(STORE,reg)
    for group in loaded:
        for rec in group.get('deferred',[]):deferred[tuple(rec['tile'])]=rec
    from lineage import active_products
    result=active_products(list(result.values())+[v for group in loaded for v in group['products']])
    return result,deferred,proven['queue']

def produce(a):
    started=time.monotonic()
    base=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=base)
    reg=declared.record()['registry_sha256']
    require_fjord_epoch(reg)
    assert reg==load_json(HERE.parent/'rr46/BINDING_INPUTS.json')['registry_sha256']
    previous,parked,starting_index=completed(reg)
    plan=load_json(HERE/'sites_r2/out/SITES.json');bykey={tuple(r['tile']):r for r in plan['queue']}
    from sites import verify_production_inputs
    verify_production_inputs(plan)
    # Complete the exposed coastal rock in the F2 review and use the ruled outer
    # shelf as a fixed receiving bed on the first mixed LP-F5 window.
    first=[(-97,-59),(-52,119)]
    todo=[bykey[key] for key in first if key in bykey and previous.get(key,{}).get('version',0)<4 and key not in parked]
    queued={tuple(r['tile']) for r in todo}
    # A complete exact source screen can skip known mixed-control halos while
    # leaving their locations explicit for regional joins.
    screen=HERE/'eligibility_r2/out/ELIGIBILITY.json'
    if screen.is_file():
        screened=load_json(screen)
        assert permits_fjord_checkpoint(screened['registry'],reg)
        for r in screened['sites']:
            if r['status'] not in ('Built','Passes ordinary marine construction screen'):
                parked[tuple(r['tile'])]=r
    groups=[[c for c in plan['queue'] if c['plate']==p and tuple(c['tile']) not in previous
             and tuple(c['tile']) not in parked and tuple(c['tile']) not in queued] for p in range(1,6)]
    for j in range(max(map(len,groups))):
        for group in groups:
            if j<len(group):todo.append(group[j])
    geo=FineGeography(base,signed_profiles());policy=load_json(POLICY)
    reviewed=load_json(APPROVED);ref=Path(reviewed['terrain'])
    results=[];deferred=[];payloads={};staged=[];active=previous.copy()
    def checkpoint():
        save(a.out/'BUILT.json',dict(status='PASS',registry=reg,starting_verified_index=starting_index,
            products=results,deferred=deferred,started_with=len(previous),source_candidates=len(todo),seconds=time.monotonic()-started))
    with tempfile.TemporaryDirectory(dir=a.work) as batch_dir, rasterio.open(STORE/MASTER) as ds,rasterio.open(ref) as accepted:
        root_batch=Path(batch_dir)
        for site in todo:
            if staged and (len(staged)>=24 or time.monotonic()-started>425.):break
            if time.monotonic()-started>490.:break
            rc=tuple(site['tile'])
            candidate,reason=tile(geo,ds,accepted,rc,regional=True)
            if candidate is None:
                deferred.append(dict(tile=list(rc),plate=site['plate'],branch=site['branch'],reason=reason))
                continue
            data,aff,metrics,masks=candidate
            fitted,reason=fit_faces(geo,ds,accepted,rc,active,data,aff,metrics,masks)
            if fitted is None:
                deferred.append(dict(tile=list(rc),plate=site['plate'],branch=site['branch'],reason=reason));continue
            land,district=geo.d110.window(aff,(SIZE,SIZE))
            base_pair=prior_pair(ds,aff,(SIZE,SIZE));shelf_pair=shelf(STORE,aff,(SIZE,SIZE),ds.crs)
            has=shelf_pair[0]!=NO;base_pair[:,has]=shelf_pair[:,has]
            ref_pair=prior_pair(accepted,aff,(SIZE,SIZE))
            constrain(data,base_pair,ref_pair,land&~district,metrics,masks)
            missing=land&district&(data[0]==NO)
            if missing.any():
                deferred.append(dict(tile=list(rc),plate=site["plate"],branch=site["branch"],reason="Local detailed district contains unjoined water or missing ground",cells=int(missing.sum())));continue
            token=f"p{site['plate']}-r{rc[0]}-c{rc[1]}-d110"
            local=root_batch/token;local.mkdir()
            tif=local/'terrain.tif';write(tif,data,ds.crs,aff)
            with rasterio.open(tif) as raster:np.testing.assert_array_equal(raster.read(),data)
            ident=file_identity(tif)
            adapter=Path(__file__).resolve().parent
            producer={p.name:file_identity(p) for p in (adapter/'build.py',adapter/'eligible.py',HERE/'banks.py',
                HERE/'bay.py',HERE/'regional_support.py',HERE/'fine.py',Path(__file__),HERE/'faces.py',adapter/'batches.py',
                HERE.parent/'fv31/form.py',HERE.parent/'fv32/relief.py',HERE.parent/'rr46/EPOCH_BRIDGE.json',
                HERE.parent/'rr46/BINDING_INPUTS.json',HERE.parent.parent/'obligations/epoch.py')}
            suffix=fjord_product_tag(ident,producer,reg,plan['source'],previous.get(rc,{}).get('terrain'))
            prefix='fjords/v5/'+token+'-'+suffix
            terrain='terrain/'+prefix+'/terrain.tif';mask='restart/'+prefix+'/owned.npz'
            packed=local/'owned.npz';np.savez_compressed(packed,**masks)
            rec=dict(**site,**metrics,source_plan=plan['source'],terrain=terrain,identity=ident,
                ownership=mask,approved=file_identity(ref),registry=reg,stage_m=0.,pitch_m=50.,context_m=8000.,
                bounds=[aff.c,aff.f-SIZE*50.,aff.c+SIZE*50.,aff.f],prior_same_window=previous.get(rc,{}).get('terrain'),
                producer=producer)
            doc=local/'restart.json';save(doc,rec)
            files={terrain:(tif,ident),mask:(packed,file_identity(packed)),'restart/'+prefix+'/restart.json':(doc,file_identity(doc))}
            payloads.update(files);staged.append(rec);active[rc]=dict(**rec,_pending_source=tif)
        if staged or deferred:
            results=save_group(STORE,root_batch,payloads,staged,reg,policy,deferred)
    checkpoint()
    if not results and todo and not deferred:raise ValueError('Dispatch made no progress')

if __name__=='__main__':
    dispatch(produce)
