"""Global step/history survival across fresh immutable journal segments."""
import importlib.util
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
import saral_driver_growth_state_v4 as STATE
from carrand_segmented_growth_v2 import segment,ref


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    spec=importlib.util.spec_from_file_location('segment_floor_engine',bound(cfg['inputs']['engine']));engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    H,W=19,27;y,x=np.mgrid[:H,:W];start=(500-7*y+np.sin(x*.7)*4).astype(np.float64)
    p=np.zeros((H,W),bool);p[[0,-1]]=True;p[:,[0,-1]]=True;p[5:8,4]=True;low=start-.02;low[::3]=-np.inf
    geom=dict(gyy=np.full((H,W),.7,np.float32),gxy=np.zeros((H,W),np.float32),gyx=np.zeros((H,W),np.float32),gxx=np.full((H,W),1.3,np.float32),area_km2=np.full((H,W),.91))
    common=dict(engine=engine,z_in=start,geom=geom,prot=p,outl=p.copy(),K=np.full((H,W),.001),D=np.full((H,W),.3),U=np.zeros((H,W)),acc=np.zeros((H,W)),track=~p,
        sig='segmented-floor-proof-v1',max_steps=3,dt=1e5,no_stop=True,chunk_steps=1,checkpoint_max_blob_bytes=126*1048576,bed_floor=low)
    reference,reference_report=STATE.grow(path=report.parent/'reference.npz',**common)
    try:STATE.grow(path=report.parent/'first.npz',pause_after_steps=1,**common)
    except SystemExit as e:
        if e.code!=86:raise
    current=report.parent/'first.journal'/'commit-000001.json';links=[];states=[]
    for done in (2,3):
        parent=load_json(current);blob=current.parent/parent['blob']['path'];dest=report.parent/('segment'+str(done));dest.mkdir()
        with segment(dest/'growth.npz',ref(current),ref(blob),report.parent,268435456) as (store,link):
            try:result,rep=STATE.grow(path=dest/'growth.npz',pause_after_steps=done,**common)
            except SystemExit as e:
                if e.code!=86:raise
            commits=store.recover();assert len(commits)==2;states.append([c['state']['done'] for c in commits]);links.append(ref(link))
        current=dest/'growth.journal'/'commit-000002.json'
    parent=load_json(current);refcommit=load_json(report.parent/'reference.journal'/'commit-000003.json')
    with np.load(current.parent/parent['blob']['path'],allow_pickle=False) as f:actual={k:f[k] for k in f.files}
    with np.load(report.parent/'reference.journal'/refcommit['blob']['path'],allow_pickle=False) as f:expected={k:f[k] for k in f.files}
    checks={k+'_exact':np.array_equal(actual[k],expected[k]) for k in ('z64','initial_pits','hist','records','sig','done','stopped')}
    checks.update(global_steps_contiguous=states==[[1,2],[2,3]],final_result_exact=np.array_equal(reference,actual['z64'].astype(np.float32)),
        signatures_unchanged=parent['signature']==refcommit['signature'],parent_links_preserved=len(links)==2)
    dest=report.parent/'CARRAND_SEGMENTS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],links=links,
        final_commit=ref(current),final_blob=ref(current.parent/parent['blob']['path']),global_steps=states,exact_recovery_verified=all(checks.values()),
        scope='Small active-floor witness: unchanged growth across two fresh segments exactly matches three-step reference in float64, histories, ledgers, original pits and signature. Full-grid fresh recovery is separately verified.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
