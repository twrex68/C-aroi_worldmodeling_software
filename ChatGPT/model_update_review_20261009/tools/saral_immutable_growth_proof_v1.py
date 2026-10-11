"""Real driver growth/recovery with every published checkpoint retained."""
import shutil,sys
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays
from verify_saral_driver_controls_v1 import driver,job,execute
import saral_driver_controls_v1 as SARAL
import saral_driver_growth_state_v2 as STATE


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def history(part):
    root=part.with_suffix('.journal');first=load_json(root/'commit-000001.json')
    store=STATE._store(part,first['signature']);commits=store.recover()
    rows=[dict(done=r['state']['done'],record=ref(root/f"commit-{r['sequence']:06}.json"),state=ref(root/r['blob']['path'])) for r in commits]
    return dict(path=root.relative_to(ROOT).as_posix(),signature=first['signature'],checkpoints=rows),ROOT/rows[-1]['state']['path']


def worker(report,profile):
    p=load_json(profile)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    phase=p['phase'];sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v7 as E5
    import cearoi_s12_sheet_geom_v2 as SGEO
    d=driver(ROOT/p['inputs']['candidate_driver']['path'],E5);d['SARAL_STATE']=STATE
    ctl=read(p['inputs']['source']);a=arrays(ctl['payload']);c=SARAL.from_fields(a,np.s_[:,:]);bbox=ctl['native_bbox']
    j=job(a,SGEO.sheet_geom('lp',7572,8192),bbox,report.parent/'growth',c,600)
    j['no_stop']=False;j['sig']='exact-saral-immutable-growth-v1';j['growth_state']=dict(chunk_steps=25)
    part=Path(j['work'])/'tile_0000_part.npz';copied=[]
    if phase=='resume':
        prior=read(p['inputs']['interrupted_receipt']);assert prior['exit_code']==86 and prior['reason'] is None and prior['accounting']['active_processes']==0
        journal=prior['result']['journal']
        for row in journal['checkpoints']:
            for key in ('record','state'):
                r=row[key];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        shutil.copytree(ROOT/journal['path'],part.with_suffix('.journal'))
        copied=journal['checkpoints']
    elif phase=='interrupt':j['growth_state']['pause_after_steps']=75
    try:z,meta=execute(d,j)
    except SystemExit as exc:
        if phase!='interrupt' or exc.code!=86:raise
        journal,last=history(part)
        with np.load(last,allow_pickle=False) as f:done=int(f['done']);finite=np.isfinite(f['z64']).all();precise=f['z64'].dtype==np.float64
        write_new_json(report,dict(passed=False,planned_interruption=True,journal=journal,checks=dict(saved_at_75=done==75,float64=bool(precise),finite=bool(finite),all_three_states_retained=[r['done'] for r in journal['checkpoints']]==[25,50,75])))
        raise
    if phase=='interrupt':raise ValueError('Expected planned interruption')
    journal,last=history(part)
    with np.load(last,allow_pickle=False) as f:saved={k:f[k] for k in f.files}
    baseline=read(p['inputs']['baseline']);old=arrays(baseline['payload'])
    checkpoints=journal['checkpoints'];steps=[r['done'] for r in checkpoints]
    checks=dict(raw_growth_unchanged=np.array_equal(z,old['z_raw']),same_convergence=meta['steps']==baseline['metadata']['steps']==220,
        all_fixed_banks_and_water_exact=np.array_equal(z[c['fixed']],c['target'][c['fixed']]),all_nine_published_states_retained=steps==[25,50,75,100,125,150,175,200,220],
        no_rolling_checkpoint_created=not part.exists(),final_state_float64=saved['z64'].dtype==np.float64,full_220_step_history=len(saved['hist'])==220)
    every_state=True;histories_prefix=True
    for row in checkpoints:
        with np.load(ROOT/row['state']['path'],allow_pickle=False) as f:
            every_state&=f['z64'].dtype==np.float64 and np.isfinite(f['z64']).all() and int(f['done'])==row['done'] and len(f['hist'])==row['done']
            histories_prefix&=np.array_equal(f['hist'],saved['hist'][:row['done']])
    checks['every_retained_state_readable_and_complete']=bool(every_state);checks['every_history_is_exact_final_prefix']=bool(histories_prefix)
    try:STATE._store(part,'0'*64).recover()
    except Exception as exc:
        from world_model.contracts import ContractError
        if not isinstance(exc,ContractError):raise
        checks['changed_signature_refused']=True
    else:checks['changed_signature_refused']=False
    if phase=='resume':
        reference=read(p['inputs']['reference']);ref_arrays=arrays(reference['payload']);checks['resumed_native_delivery_exact']=np.array_equal(z,ref_arrays['z_raw'])
        with np.load(ROOT/reference['journal']['checkpoints'][-1]['state']['path'],allow_pickle=False) as f:
            for key in ('z64','initial_pits','hist','records','sig','done','stopped'):checks['resumed_'+key+'_exact']=np.array_equal(saved[key],f[key])
        checks['copied_25_50_75_states_unchanged']=all(a['state']['sha256']==b['state']['sha256'] and a['record']['sha256']==b['record']['sha256'] for a,b in zip(copied,checkpoints))
    out=report.parent/'SARAL_IMMUTABLE_DRIVER_CORE_v1.npz'
    with out.open('xb') as f:np.savez_compressed(f,z_raw=z,native_bbox=np.array(bbox),fixed=c['fixed'])
    rec=dict(passed=all(checks.values()),phase=phase,inputs=p['inputs'],checks={k:bool(v) for k,v in checks.items()},metadata=meta,journal=journal,payload=ref(out),scope='Actual D47 core growth/resampling and immutable checkpoint retention. Original D45/D46 arrays unchanged. This is not proof of later full-component fits, all terrain stages or full-chain recovery.')
    write_new_json(report.parent/'SARAL_IMMUTABLE_DRIVER_v1.json',rec);write_new_json(report,rec)
