"""Bounded phases of the actual driver recovery proof on the graded source."""
import shutil,sys
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,write_new_json,file_identity
from adopt_saral_feature_cuts_v2 import read,arrays
from verify_saral_driver_controls_v1 import driver,job,execute
import saral_driver_controls_v1 as SARAL
import saral_driver_growth_state_v1 as STATE

def worker(report,profile):
    p=load_json(profile)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    phase=p['phase'];sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v7 as E5
    import cearoi_s12_sheet_geom_v2 as SGEO
    d=driver(ROOT/p['inputs']['candidate_driver']['path'],E5);d['SARAL_STATE']=STATE
    ctl=read(p['inputs']['source']);a=arrays(ctl['payload']);c=SARAL.from_fields(a,np.s_[:,:]);b=ctl['native_bbox']
    j=job(a,SGEO.sheet_geom('lp',7572,8192),b,report.parent/'growth',c,600);j['no_stop']=False;j['sig']='exact-saral-driver-growth-v1';j['growth_state']=dict(chunk_steps=25)
    part=Path(j['work'])/'tile_0000_part.npz'
    if phase=='resume':
        previous=read(p['inputs']['interrupted_receipt']);assert previous['exit_code']==86 and previous['accounting']['active_processes']==0 and previous['reason'] is None and not previous['changed']
        state=ROOT/p['inputs']['interrupted_state']['path'];shutil.copyfile(state,part)
    elif phase=='interrupt':j['growth_state']['pause_after_steps']=75
    try:z,m=execute(d,j)
    except SystemExit as exc:
        if phase!='interrupt' or exc.code!=86:raise
        with np.load(part) as f:done=int(f['done']);finite=np.isfinite(f['z64']).all();precise=f['z64'].dtype==np.float64
        write_new_json(report,dict(passed=False,planned_interruption=True,checks=dict(saved_at_requested_step=done==75,finite=bool(finite),float64=precise),state=dict(path=part.relative_to(ROOT).as_posix(),**file_identity(part))))
        raise
    if phase=='interrupt':raise ValueError('Missing planned interruption')
    with np.load(part) as f:saved={k:f[k] for k in f.files}
    baseline=read(p['inputs']['baseline']);base=arrays(baseline['payload'])
    checks=dict(legacy_unchunked_result_bit_exact=np.array_equal(z,base['z_raw']),same_stop_as_legacy=m['steps']==baseline['metadata']['steps']==220,all_fixed_exact=np.array_equal(z[c['fixed']],c['target'][c['fixed']]),saved_state_float64=saved['z64'].dtype==np.float64,saved_done_equals_stop=int(saved['done'])==m['steps'],full_history_kept=len(saved['hist'])==m['steps'])
    if phase=='resume':
        ref=read(p['inputs']['reference']);rr=arrays(ref['payload'])
        checks['resumed_native_delivery_exact']=np.array_equal(z,rr['z_raw'])
        with np.load(ROOT/ref['state']['path']) as f:
            for k in ('z64','initial_pits','hist','records','sig','done','stopped'):checks['resumed_'+k+'_exact']=np.array_equal(saved[k],f[k])
    out=report.parent/'SARAL_RECOVERED_DRIVER_CORE_v1.npz'
    with out.open('xb') as f:np.savez_compressed(f,z_raw=z,native_bbox=np.array(b),fixed=c['fixed'])
    rec=dict(passed=all(checks.values()),phase=phase,checks={k:bool(v) for k,v in checks.items()},metadata=m,state=dict(path=part.relative_to(ROOT).as_posix(),**file_identity(part)),payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),scope='Actual D46 _tile_job resampling and 220-step converged evolution, with exact driver checkpoint recovery. Does not establish complete-component fits, final terrain or hydraulics.')
    write_new_json(report.parent/'SARAL_DRIVER_RECOVERY_v1.json',rec);write_new_json(report,rec)
