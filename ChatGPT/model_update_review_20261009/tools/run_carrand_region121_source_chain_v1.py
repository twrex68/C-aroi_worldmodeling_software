"""Complete the measured regional source export serially; no automatic retry."""
import ctypes
from ctypes import wintypes
from datetime import datetime,timezone
import os
import subprocess
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from prepare_carrand_region121_source_v2 import prepare
from launch_carrand_scoped_worker_v5 import bound

CHAIN=E+'carrand_region121_source_chain_v1/'
REGIONAL=E+'carrand_region143_growth_chain_v1/'
NORTHERN=E+'carrand_northern_growth_chain_v2/'


def live(pid,expected):
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.GetProcessTimes.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(wintypes.FILETIME)]*4)]
    kernel.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)]
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    h=kernel.OpenProcess(0x1000,False,pid)
    if not h:raise ctypes.WinError(ctypes.get_last_error())
    try:
        c,e,k,u=[wintypes.FILETIME() for _ in range(4)];code=wintypes.DWORD()
        if not kernel.GetProcessTimes(h,ctypes.byref(c),ctypes.byref(e),ctypes.byref(k),ctypes.byref(u)):raise ctypes.WinError(ctypes.get_last_error())
        if not kernel.GetExitCodeProcess(h,ctypes.byref(code)):raise ctypes.WinError(ctypes.get_last_error())
        assert code.value==259 and (c.dwHighDateTime<<32)|c.dwLowDateTime==expected
    finally:kernel.CloseHandle(h)


def holds():
    launch=read(E+'carrand_region143_growth_chain_v1_launch.json')
    live(4500,134363345526766463);live(28784,launch['parent_creation_filetime'])
    for chain,token,pid in ((REGIONAL,'carrand_region121_source_v1',4500),(NORTHERN,'carrand_region143_fine_v1',28784)):
        hold=chain+'HOLD_'+token+'.json';ack=read(chain+'ACK_'+token+'.json')
        assert ack['controller_pid']==pid and not ack['worker_active'] and ack['hold']==ref(hold)
        assert not (ROOT/(chain+'RELEASE_'+token+'.json')).exists()
        assert not (ROOT/(chain+'STOPPED.json')).exists()


def main():
    root=ROOT/CHAIN;root.mkdir(exist_ok=False);part=0;completed=[3]
    try:
        holds();pilot,pr=passed('carrand_fit_region_121_source_part_03_v2')
        control=read(pilot['result']['control']['path']);assert control['passed'] and control['part']==3
        plan,pl=passed('carrand_fit_region_121_source_plan_v2');doc=read(plan['result']['control']['path']);assert doc['passed'] and len(doc['parts'])==11
        cfg=read(P+'carrand_fit_region_121_source_part_03_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
        pins={r['path']:r for r in [*deps['sources'],*cfg['inputs'].values()]}
        for n in ('prepare_carrand_region121_source_v2.py','run_carrand_region121_source_chain_v1.py'):pins[T+n]=ref(T+n)
        pins=list(pins.values())
        save(CHAIN+'START.json',dict(controller_pid=os.getpid(),started_utc=datetime.now(timezone.utc).isoformat(),pilot=pr,plan=pl,sources=pins,
            growth_hold=ref(REGIONAL+'HOLD_carrand_region121_source_v1.json'),serial=True,automatic_retry=False,parts=11))
        for row in doc['parts']:
            part=row['part']
            if part==3:continue
            holds()
            for r in pins:bound(r)
            rp=prepare('part',part)
            save(CHAIN+'PART_%02d_START.json'%part,dict(part=part,profile=ref(P+(ROOT/rp).stem+'.json'),started_utc=datetime.now(timezone.utc).isoformat()))
            code=subprocess.call([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',rp],cwd=ROOT)
            assert code==0,('Bounded source part failed',part,code)
            r,rr=passed((ROOT/rp).stem);c=read(r['result']['control']['path']);assert c['passed'] and c['part']==part
            for tile in c['tiles']:bound(tile['payload'])
            completed.append(part)
            save(CHAIN+'PART_%02d_RESULT.json'%part,dict(passed=True,part=part,receipt=rr,control=r['result']['control'],seconds=r['seconds'],
                peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'],finished_utc=datetime.now(timezone.utc).isoformat()))
        save(CHAIN+'COMPLETE.json',dict(passed=True,parts=sorted(completed),completed_utc=datetime.now(timezone.utc).isoformat(),full_buffer_verification_pending=True,terrain_grown=False))
    except BaseException as error:
        save(CHAIN+'STOPPED.json',dict(passed=False,part=part,completed_parts=sorted(completed),error=repr(error),automatic_retry=False,stopped_utc=datetime.now(timezone.utc).isoformat()))
        raise


if __name__=='__main__':main()
