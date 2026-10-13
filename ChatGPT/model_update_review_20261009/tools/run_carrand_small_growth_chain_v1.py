"""Finish61 separate small regions serially, then resume the held Region121."""
import ctypes
from ctypes import wintypes
from datetime import datetime,timezone
import os
import shutil
import subprocess
import sys
import time
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save
from launch_carrand_scoped_worker_v5 import bound,validate_policy
import run_carrand_region121_growth_chain_v1 as parent_protocol

CHAIN=E+'carrand_small_growth_chain_v1/'
HOLD=E+'carrand_region121_growth_chain_v1/HOLD_carrand_remaining_fine_v1.json'


def now():return datetime.now(timezone.utc).isoformat()


def parent_hold():
    parent_protocol.parent_hold()
    launch=read(E+'carrand_small_growth_chain_v1_launch.json')
    hold=read(HOLD);ack=read(HOLD.replace('HOLD_','ACK_'))
    assert hold['controller_pid']==launch['parent_controller_pid']==40604
    assert ack['hold']==ref(HOLD) and ack['next_step']==94 and not ack['worker_active']
    assert not (ROOT/HOLD.replace('HOLD_','RELEASE_')).exists()
    assert not (ROOT/E/'carrand_region121_growth_chain_v1/STOPPED.json').exists()
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.GetProcessTimes.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(wintypes.FILETIME)]*4)]
    kernel.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)]
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    handle=kernel.OpenProcess(0x1000,False,40604)
    if not handle:raise ctypes.WinError(ctypes.get_last_error())
    try:
        created,exited,kern,user=[wintypes.FILETIME() for _ in range(4)];code=wintypes.DWORD()
        if not kernel.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exited),ctypes.byref(kern),ctypes.byref(user)):raise ctypes.WinError(ctypes.get_last_error())
        if not kernel.GetExitCodeProcess(handle,ctypes.byref(code)):raise ctypes.WinError(ctypes.get_last_error())
        assert code.value==259 and (created.dwHighDateTime<<32)|created.dwLowDateTime==launch['parent_creation_filetime']
    finally:kernel.CloseHandle(handle)


def boundary(next_region):
    while True:
        pending=[]
        for path in sorted((ROOT/CHAIN).glob('HOLD_*.json')):
            hold=read(path.relative_to(ROOT).as_posix());assert hold['controller_pid']==os.getpid() and hold['reason']
            release=path.with_name(path.name.replace('HOLD_','RELEASE_',1))
            if release.exists():
                assert read(release.relative_to(ROOT).as_posix())['hold']==ref(path.relative_to(ROOT).as_posix())
                continue
            ack=path.with_name(path.name.replace('HOLD_','ACK_',1))
            if not ack.exists():
                save(ack.relative_to(ROOT).as_posix(),dict(controller_pid=os.getpid(),acknowledged_utc=now(),hold=ref(path.relative_to(ROOT).as_posix()),
                    next_region=next_region,worker_active=False,numerical_job_interrupted=False))
            pending.append(path)
        if not pending:return
        time.sleep(2)


def terminal(region):
    path=E+'carrand_small_region_%03d_full_c050_v2.json'%region;r=read(path)
    assert r['passed'] and r['accounting']['active_processes']==0 and not r['changed']
    c=read(bound(r['result']['control']).relative_to(ROOT).as_posix())
    assert c['passed'] and all(c['checks'].values()) and c['raw_growth_complete']
    assert c['initial_region']==region and c['completed_steps']==c['inherited_total_steps']==300 and c['chunk_steps']==50
    assert len(c['checkpoints'])==6
    for row in c['checkpoints']:bound(row['checkpoint']);bound(row['commit'])
    return dict(initial_region=region,receipt=ref(path),control=r['result']['control'],seconds=r['seconds'],
        peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'],output_bytes=r['final_output_bytes'],final_checkpoint=c['final_checkpoint'])


def main():
    root=ROOT/CHAIN;root.mkdir(exist_ok=False);region=None;completed=[]
    try:
        deadline=time.monotonic()+30
        while not (ROOT/E/'carrand_small_growth_chain_v1_launch.json').exists():
            if time.monotonic()>deadline:raise TimeoutError('Launch identity was not published')
            time.sleep(.1)
        parent_hold()
        proof=read(E+'carrand_small_growth_equivalence_v1.json');assert proof['passed'] and proof['accounting']['active_processes']==0 and not proof['changed']
        comparison=read(bound(proof['result']['control']).relative_to(ROOT).as_posix());assert comparison['exact_whole_schedule_equivalence']
        baselines=[terminal(i) for i in (66,7)]
        cfg=read(P+'carrand_small_region_007_full_c050_v2.json');validate_policy(cfg)
        batch=read(bound(cfg['inputs']['resampling_batch']).relative_to(ROOT).as_posix())
        # Largest remaining first; every region keeps its complete original schedule.
        regions=[r['initial_region'] for r in sorted(batch['regions'],key=lambda r:(-r['model_cells'],r['initial_region'])) if r['initial_region'] not in (66,7)]
        assert len(regions)==len(set(regions))==61
        deps=read(bound(cfg['inputs']['provenance_dependencies']).relative_to(ROOT).as_posix())
        pins={r['path']:r for r in [*deps['sources'],*cfg['inputs'].values()]}
        for name in ('run_carrand_small_growth_chain_v1.py','prepare_carrand_small_growth_v2.py','run_carrand_region121_growth_chain_v1.py','run_carrand_northern_growth_chain_v2.py'):
            pins[T+name]=ref(T+name)
        pins=[pins[k] for k in sorted(pins)]
        for r in pins:bound(r)
        save(CHAIN+'START.json',dict(schema='carrand-small-growth-chain-v1',controller_pid=os.getpid(),started_utc=now(),regions=regions,
            verified_baselines=baselines,checkpoint_comparison=proof['result']['control'],parent_hold=ref(HOLD),parent_next_step=94,
            sources=pins,policy=cfg['execution']['policy'],serial=True,automatic_retry=False,stop_on_failure=True,
            initial_run_release_required=True,on_success='After all63 smaller regions finish300 steps, release only Region121 at94; its parent holds remain.'))
        while not (root/'RUN_RELEASE.json').exists():time.sleep(2)
        assert read(CHAIN+'RUN_RELEASE.json')['start']==ref(CHAIN+'START.json')
        for index,region in enumerate(regions):
            boundary(region);parent_hold()
            for r in pins:bound(r)
            reserve=(len(regions)-index)*268435456+1073741824;free=shutil.disk_usage(ROOT).free
            if free<reserve:raise ValueError('Insufficient disk for all remaining maximum-budget outputs')
            save(CHAIN+'REGION_%03d_START.json'%region,dict(initial_region=region,started_utc=now(),free_bytes=free,reserved_maximum_bytes=reserve))
            rc=subprocess.call([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'prepare_carrand_small_growth_v2.py'),str(region)],cwd=ROOT)
            if rc:raise ValueError('Profile preparation failed: '+str(rc))
            rc=subprocess.call([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+'carrand_small_region_%03d_full_c050_v2.json'%region],cwd=ROOT)
            if rc:raise ValueError('Bounded full growth failed: '+str(rc))
            result=terminal(region);completed.append(result)
            save(CHAIN+'REGION_%03d_RESULT.json'%region,dict(passed=True,finished_utc=now(),**result))
        save(CHAIN+'COMPLETE.json',dict(passed=True,finished_utc=now(),regions=[*baselines,*completed],completed_regions=63,
            all_inherited_steps_completed=True,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False))
        parent_hold()
        release=HOLD.replace('HOLD_','RELEASE_');pending=release+'.pending'
        save(pending,dict(hold=ref(HOLD),released_utc=now(),small_regions_completion=ref(CHAIN+'COMPLETE.json'),
            reason='All63 smaller regions completed their original300-step schedules with retained checkpoints. Resume Region121 at94; later whole fits and terrain integration remain.'))
        os.rename(ROOT/pending,ROOT/release)
        save(CHAIN+'PARENT_RELEASED.json',dict(passed=True,release=ref(release),recorded_utc=now()))
    except BaseException as error:
        save(CHAIN+'STOPPED.json',dict(passed=False,attempted_region=region,completed_regions=completed,error=repr(error),
            stopped_utc=now(),automatic_retry=False,parent_release_not_authorized=True));raise


if __name__=='__main__':main()
