"""Publish membership progress only after owned metadata and hold verification."""
import ctypes
from ctypes import wintypes
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import diagnose_carrand_metadata_runtime_v1 as diagnostic
import run_carrand_small_growth_chain_v1 as chain


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def held(cfg):
    chain.parent_hold()
    hold=load_json(bound(cfg['inputs']['boundary_hold']))
    ack=load_json(bound(cfg['inputs']['boundary_ack']))
    assert hold['controller_pid']==ack['controller_pid']==40240 and ack['next_region']==16 and not ack['worker_active']
    assert ack['hold']==cfg['inputs']['boundary_hold']
    release=ROOT/cfg['inputs']['boundary_hold']['path'].replace('HOLD_','RELEASE_')
    assert not release.exists()
    root=ROOT/chain.CHAIN;assert not (root/'STOPPED.json').exists()
    start=load_json(root/'START.json')
    for r in start['sources']:bound(r)
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.GetProcessTimes.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(wintypes.FILETIME)]*4)]
    kernel.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)];kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    handle=kernel.OpenProcess(0x1000,False,40240)
    if not handle:raise ctypes.WinError(ctypes.get_last_error())
    try:
        created,exit_time,kern,user=[wintypes.FILETIME() for _ in range(4)];code=wintypes.DWORD()
        assert kernel.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exit_time),ctypes.byref(kern),ctypes.byref(user))
        assert kernel.GetExitCodeProcess(handle,ctypes.byref(code))
        assert code.value==259 and (created.dwHighDateTime<<32)|created.dwLowDateTime==134363472110596369
    finally:kernel.CloseHandle(handle)


def worker(report,profile):
    cfg=load_json(profile);held(cfg)
    proof=load_json(bound(cfg['inputs']['verification']));assert proof['passed'] and proof['full_prepared_fit_membership_complete']
    directory=report.parent/'diagnostic';directory.mkdir(exist_ok=False)
    diagnostic.worker(directory/'worker.json',profile)
    result=load_json(directory/'worker.json');doc=load_json(bound(result['control']))
    held(cfg)
    checks=dict(all_metadata_and_assets_pass=doc['passed'] and all(doc['checks'].values()),
        complete_prepared_membership_verified=proof['full_prepared_fit_membership_complete'],
        current_child_boundary_and_parent_holds_exact=True,all_controller_source_pins_unchanged=True,
        no_numerical_retry=True)
    path=report.parent/'CARRAND_PREPARED_MEMBERSHIP_DELIVERY_v1.json'
    write_new_json(path,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],diagnostic=result['control'],
        asset_count=doc['asset_count'],metadata_files=doc['metadata_files'],json_files=doc['json_files'],python_sources=doc['python_sources'],
        resume_region=16,remaining_small_regions=60,whole_fits_complete=False,terrain_complete=False,
        scope='Stable prepared-membership milestone verified inside the owned bounded worker. Historical runtime-hold evidence remains history; the current child and parents were separately checked live before and after the scan. Commit before releasing only the membership hold.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(path)))
