"""Read Windows process identities without assuming a prior controller is alive."""
import ctypes
from ctypes import wintypes as W
import datetime
import json
import os
from carrand_controller_identity_v1 import PROCESSENTRY32W


def process_identity(pid):
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
    k.GetProcessTimes.argtypes=[W.HANDLE,*([ctypes.POINTER(W.FILETIME)]*4)];k.GetProcessTimes.restype=W.BOOL
    k.GetExitCodeProcess.argtypes=[W.HANDLE,ctypes.POINTER(W.DWORD)];k.GetExitCodeProcess.restype=W.BOOL
    k.CloseHandle.argtypes=[W.HANDLE];k.CloseHandle.restype=W.BOOL
    h=k.OpenProcess(0x1000,False,pid)
    if not h:
        error=ctypes.get_last_error()
        if error==87:return dict(pid=pid,present=False,open_process_error=error)
        raise ctypes.WinError(error)
    try:
        times=[W.FILETIME() for _ in range(4)];status=W.DWORD()
        if not k.GetProcessTimes(h,*[ctypes.byref(t) for t in times]):raise ctypes.WinError(ctypes.get_last_error())
        if not k.GetExitCodeProcess(h,ctypes.byref(status)):raise ctypes.WinError(ctypes.get_last_error())
        return dict(pid=pid,present=True,creation_filetime=(times[0].dwHighDateTime<<32)|times[0].dwLowDateTime,exit_code=status.value,live=status.value==259)
    finally:k.CloseHandle(h)


def snapshot():
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD];k.CreateToolhelp32Snapshot.restype=W.HANDLE
    k.Process32FirstW.argtypes=[W.HANDLE,ctypes.POINTER(PROCESSENTRY32W)];k.Process32FirstW.restype=W.BOOL
    k.Process32NextW.argtypes=[W.HANDLE,ctypes.POINTER(PROCESSENTRY32W)];k.Process32NextW.restype=W.BOOL
    k.CloseHandle.argtypes=[W.HANDLE];k.CloseHandle.restype=W.BOOL
    h=k.CreateToolhelp32Snapshot(2,0)
    if h==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
    all_pids=set();python=[]
    try:
        row=PROCESSENTRY32W();row.dwSize=ctypes.sizeof(row);ok=k.Process32FirstW(h,ctypes.byref(row))
        while ok:
            all_pids.add(row.th32ProcessID)
            if row.szExeFile.lower() in ('python.exe','pythonw.exe'):
                python.append(dict(pid=row.th32ProcessID,parent_pid=row.th32ParentProcessID,name=row.szExeFile,identity=process_identity(row.th32ProcessID)))
            ok=k.Process32NextW(h,ctypes.byref(row))
    finally:k.CloseHandle(h)
    prior=process_identity(21780)
    if not prior['present']:assert 21780 not in all_pids
    else:prior['matches_prior_controller']=prior['creation_filetime']==134363945879720415
    return dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),observer_pid=os.getpid(),
                prior_controller=prior,python_processes=python)


def require_quiescent():
    s=snapshot();prior=s['prior_controller']
    assert not (prior.get('matches_prior_controller') and prior.get('live')),s
    assert {r['pid'] for r in s['python_processes']}=={os.getpid()},s
    return s


if __name__=='__main__':print(json.dumps(require_quiescent()))
