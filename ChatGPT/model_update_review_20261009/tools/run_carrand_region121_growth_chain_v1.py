"""Finish Region 121 serially, then release the held regional controller.

No retries or concurrent numerical jobs. Initial RUN_RELEASE and subsequent
HOLD/ACK/RELEASE records provide explicit safe checkpoint boundaries.
"""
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
import run_carrand_northern_growth_chain_v2 as protocol

CHAIN=E+'carrand_region121_growth_chain_v1/'
HOLD=E+'carrand_region143_growth_chain_v1/HOLD_carrand_region121_growth_v1.json'


def now():return datetime.now(timezone.utc).isoformat()


def parent_hold():
    launch=read(E+'carrand_region121_growth_chain_v1_launch.json')
    hold=read(HOLD);ack=read(HOLD.replace('HOLD_','ACK_'))
    assert hold['controller_pid']==launch['parent_controller_pid']==4500
    assert ack['hold']==ref(HOLD) and ack['next_step']==58 and not ack['worker_active']
    assert not (ROOT/HOLD.replace('HOLD_','RELEASE_')).exists()
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.GetProcessTimes.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(wintypes.FILETIME)]*4)]
    kernel.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)]
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    handle=kernel.OpenProcess(0x1000,False,4500)
    if not handle:raise OSError(ctypes.get_last_error(),'Parent controller absent')
    try:
        created,exited,kern,user=[wintypes.FILETIME() for _ in range(4)];code=wintypes.DWORD()
        if not kernel.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exited),ctypes.byref(kern),ctypes.byref(user)):raise ctypes.WinError(ctypes.get_last_error())
        if not kernel.GetExitCodeProcess(handle,ctypes.byref(code)):raise ctypes.WinError(ctypes.get_last_error())
        stamp=(created.dwHighDateTime<<32)|created.dwLowDateTime
        assert code.value==259 and stamp==launch['parent_creation_filetime'],'Parent controller changed or exited'
    finally:kernel.CloseHandle(handle)
    return launch


def terminal(stem,step):
    rp=E+stem+'.json';r=read(rp)
    assert r['passed'] and r['accounting']['active_processes']==0 and not r['changed']
    c=read(bound(r['result']['control']).relative_to(ROOT).as_posix())
    assert c['passed'] and c['full_growth_step_verified'] and c['initial_region']==121 and c['completed_steps']==step and c['inherited_total_steps']==600
    assert c['fixed_bank_cells']==10358 and all(c['checks'].values())
    for k in ('checkpoint','commit','parent_link'):bound(c[k])
    return rp,r,c


def main():
    root=ROOT/CHAIN;root.mkdir(exist_ok=False);step=3;last=2;parent='carrand_fit_region_121_segment_002_v1'
    try:
        # Launcher publishes process identity immediately after spawning us.
        deadline=time.monotonic()+30
        while not (ROOT/E/'carrand_region121_growth_chain_v1_launch.json').exists():
            if time.monotonic()>deadline:raise TimeoutError('Launch identity was not published')
            time.sleep(.1)
        launch=parent_hold();rp,_,_=terminal(parent,2)
        cfg=read(P+parent+'.json');validate_policy(cfg)
        deps=read(bound(cfg['inputs']['provenance_dependencies']).relative_to(ROOT).as_posix())
        pins={r['path']:r for r in [*deps['sources'],*cfg['inputs'].values()]}
        for p in (T+'prepare_carrand_region121_growth_v1.py',T+'run_carrand_region121_growth_chain_v1.py',
                  T+'run_carrand_northern_growth_chain_v2.py',P+parent+'.json',P+'carrand_northern_execution_policy_v4.json'):
            pins[p]=ref(p)
        pins=[pins[k] for k in sorted(pins)]
        for r in pins:bound(r)
        save(CHAIN+'START.json',dict(schema='carrand-region121-growth-chain-v1',controller_pid=os.getpid(),started_utc=now(),first_step=3,last_step=600,
            parent_receipt=ref(rp),regional_hold=ref(HOLD),sources=pins,policy=cfg['execution']['policy'],
            serial=True,automatic_retry=False,stop_on_failure=True,initial_run_release_required=True,
            on_success='Release the exact held regional controller for step 58. Raw regional growth is not final terrain.'))
        while not (root/'RUN_RELEASE.json').exists():time.sleep(2)
        release=read(CHAIN+'RUN_RELEASE.json');assert release['start']==ref(CHAIN+'START.json')
        protocol.CHAIN=CHAIN
        for step in range(3,601):
            protocol.boundary_hold(step);parent_hold()
            for r in pins:bound(r)
            free=shutil.disk_usage(ROOT).free;reserve=(601-step)*268435456+1073741824
            if free<reserve:raise ValueError('Insufficient disk to preserve all remaining bounded outputs')
            save(CHAIN+'STEP_%03d_START.json'%step,dict(step=step,started_utc=now(),parent_receipt=ref(E+parent+'.json'),free_bytes=free,reserved_maximum_bytes=reserve))
            rc=subprocess.call([sys.executable,'-B',str(ROOT/T/'prepare_carrand_region121_growth_v1.py'),'segment','--step',str(step),'--parent',parent],cwd=ROOT)
            if rc:raise ValueError('Profile preparation failed: '+str(rc))
            stem='carrand_fit_region_121_segment_%03d_v1'%step
            rc=subprocess.call([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+stem+'.json'],cwd=ROOT)
            if rc:raise ValueError('Bounded numerical step failed: '+str(rc))
            rp,r,c=terminal(stem,step)
            save(CHAIN+'STEP_%03d_RESULT.json'%step,dict(passed=True,step=step,finished_utc=now(),receipt=ref(rp),control=r['result']['control'],
                checkpoint=c['checkpoint'],commit=c['commit'],parent_link=c['parent_link'],seconds=r['seconds'],peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'],output_bytes=r['final_output_bytes']))
            last=step;parent=stem
        save(CHAIN+'COMPLETE.json',dict(passed=True,finished_utc=now(),completed_steps=last,final_receipt=ref(E+parent+'.json'),raw_growth_complete=True,terrain_complete=False,hydrology_complete=False))
        parent_hold()
        save(HOLD.replace('HOLD_','RELEASE_'),dict(hold=ref(HOLD),released_utc=now(),regional_completion=ref(CHAIN+'COMPLETE.json'),reason='All 600 original Region 121 raw steps verified; resume regional step 58; northern remains held until regional completion. Whole fits remain.'))
        save(CHAIN+'REGIONAL_RELEASED.json',dict(passed=True,release=ref(HOLD.replace('HOLD_','RELEASE_')),recorded_utc=now()))
    except BaseException as error:
        save(CHAIN+'STOPPED.json',dict(passed=False,attempted_step=step,last_completed_step=last,parent_stem=parent,error=repr(error),stopped_utc=now(),automatic_retry=False,regional_release_not_authorized=True));raise


if __name__=='__main__':main()
