"""Fresh-process active-floor recovery from preserved step-one evidence."""
import importlib.util
import shutil
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound
import saral_driver_growth_state_v4 as STATE


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    oldcfg=load_json(bound(cfg['inputs']['previous_profile']));previous=load_json(bound(cfg['inputs']['previous_control']));assert previous['passed']
    source=ROOT/previous['checkpoint_continuation']['checkpoint_journal'];first=load_json(source/'commit-000001.json')
    target=report.parent/'recovered.journal';(target/'blobs').mkdir(parents=True,exist_ok=False)
    originals={p:file_identity(p) for p in source.rglob('*') if p.is_file()}
    for relative in ('commit-000001.json',first['blob']['path']):shutil.copyfile(source/relative,target/relative)
    spec=importlib.util.spec_from_file_location('carrand_floor_engine_recovery',bound(cfg['inputs']['engine']));engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    H,W=19,27;N=H*W;y,x=np.mgrid[:H,:W];start=(500-7*y+np.sin(x*.7)*4).astype(np.float64);p=np.zeros((H,W),bool);p[[0,-1]]=True;p[:,[0,-1]]=True;p[5:8,4]=True
    low=start-.02;low[::3]=-np.inf
    geom=dict(gyy=np.full((H,W),.7,np.float32),gxy=np.zeros((H,W),np.float32),gyx=np.zeros((H,W),np.float32),gxx=np.full((H,W),1.3,np.float32),area_km2=np.full((H,W),.91))
    common=dict(engine=engine,z_in=start,geom=geom,prot=p,outl=p.copy(),K=np.full((H,W),.001),D=np.full((H,W),.3),U=np.zeros((H,W)),acc=np.zeros((H,W)),track=~p,
        sig='compiled-floor-v1-'+oldcfg['inputs']['engine']['sha256']+oldcfg['inputs']['provenance_dependencies']['sha256'],max_steps=2,dt=1e5,no_stop=True,chunk_steps=1,checkpoint_max_blob_bytes=126*1048576,bed_floor=low)
    z,rep=STATE.grow(path=report.parent/'recovered.npz',**common)
    refroot=ROOT/previous['checkpoint_reference']['checkpoint_journal'];refrecord=load_json(refroot/'commit-000002.json');newrecord=load_json(target/'commit-000002.json')
    with np.load(refroot/refrecord['blob']['path'],allow_pickle=False) as f:reference=f['z64'];hist=f['hist'];pits=f['initial_pits']
    with np.load(target/newrecord['blob']['path'],allow_pickle=False) as f:current=f['z64'];newhist=f['hist'];newpits=f['initial_pits']
    checks=dict(actual_fresh_process_resumed=rep['exact_state']['resumed'],float64_state_bit_exact=np.array_equal(reference,current),float32_result_exact=np.array_equal(z,reference.astype(np.float32)),
        history_bit_exact=np.array_equal(hist,newhist),initial_pits_exact=np.array_equal(pits,newpits),original_journal_unchanged=all(file_identity(p)==r for p,r in originals.items()),active_floor_retained=bool(np.all(current>=low-1e-10)),
        copied_only_step_one=load_json(target/'commit-000001.json')==first)
    dest=report.parent/'CARRAND_FLOOR_RECOVERY_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],exact_recovery_verified=all(checks.values()),full_growth_step_verified=False,
        exact_state=rep['exact_state'],scope='Active-floor checkpoint recovered in a fresh bounded process from immutable step one, continued through actual erosion and matched uninterrupted float64 state, pit baseline and crest history exactly. Full northern step time/memory/checkpoint bytes remain unmeasured.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
