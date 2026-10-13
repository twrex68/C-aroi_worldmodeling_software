"""Read exact Windows controller identity without loading PowerShell modules."""
import ctypes
from ctypes import wintypes as W
import json
import os
from prepare_carrand_region143_context_v3 import ROOT,E,P,read


class PROCESSENTRY32W(ctypes.Structure):
    _fields_=[('dwSize',W.DWORD),('cntUsage',W.DWORD),('th32ProcessID',W.DWORD),
              ('th32DefaultHeapID',ctypes.c_size_t),('th32ModuleID',W.DWORD),('cntThreads',W.DWORD),
              ('th32ParentProcessID',W.DWORD),('pcPriClassBase',W.LONG),('dwFlags',W.DWORD),('szExeFile',W.WCHAR*260)]


def snapshot(controller_pid=21780,creation_filetime=134363945879720415):
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
    k.GetProcessTimes.argtypes=[W.HANDLE,ctypes.POINTER(W.FILETIME),ctypes.POINTER(W.FILETIME),ctypes.POINTER(W.FILETIME),ctypes.POINTER(W.FILETIME)]
    k.GetProcessTimes.restype=W.BOOL;k.GetExitCodeProcess.argtypes=[W.HANDLE,ctypes.POINTER(W.DWORD)];k.GetExitCodeProcess.restype=W.BOOL
    k.CloseHandle.argtypes=[W.HANDLE];k.CloseHandle.restype=W.BOOL
    handle=k.OpenProcess(0x1000,False,controller_pid)
    if not handle:raise ctypes.WinError(ctypes.get_last_error())
    try:
        created,exited,kernel,user=(W.FILETIME() for _ in range(4));status=W.DWORD()
        if not k.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exited),ctypes.byref(kernel),ctypes.byref(user)):raise ctypes.WinError(ctypes.get_last_error())
        if not k.GetExitCodeProcess(handle,ctypes.byref(status)):raise ctypes.WinError(ctypes.get_last_error())
        actual=(created.dwHighDateTime<<32)|created.dwLowDateTime
        assert actual==creation_filetime and status.value==259,(actual,status.value)
    finally:k.CloseHandle(handle)
    k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD];k.CreateToolhelp32Snapshot.restype=W.HANDLE
    k.Process32FirstW.argtypes=[W.HANDLE,ctypes.POINTER(PROCESSENTRY32W)];k.Process32FirstW.restype=W.BOOL
    k.Process32NextW.argtypes=[W.HANDLE,ctypes.POINTER(PROCESSENTRY32W)];k.Process32NextW.restype=W.BOOL
    handle=k.CreateToolhelp32Snapshot(2,0)
    if handle==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
    processes=[]
    try:
        row=PROCESSENTRY32W();row.dwSize=ctypes.sizeof(row);ok=k.Process32FirstW(handle,ctypes.byref(row))
        while ok:
            if row.szExeFile.lower() in ('python.exe','pythonw.exe'):
                processes.append(dict(pid=row.th32ProcessID,parent_pid=row.th32ParentProcessID,name=row.szExeFile))
            ok=k.Process32NextW(handle,ctypes.byref(row))
    finally:k.CloseHandle(handle)
    return dict(controller_pid=controller_pid,creation_filetime=actual,controller_live=True,observer_pid=os.getpid(),python_processes=processes)


def held(name):
    result=snapshot();chain=E+'carrand_continuation_chain_v2/'
    ack=read(chain+'ACK_'+name+'.json')
    assert ack['controller_pid']==result['controller_pid'] and not ack['worker_active']
    assert not (ROOT/(chain+'RELEASE_'+name+'.json')).exists()
    assert {r['pid'] for r in result['python_processes']}<={result['controller_pid'],os.getpid()},result
    return result


if __name__=='__main__':
    result=held('texture_context_v1')
    plan=read(E+'carrand_texture_raw_context_plan_v1.work/CARRAND_TEXTURE_RAW_CONTEXT_PLAN_v1.json')
    result.update(parts=len(plan['parts']),tiles=len(plan['tiles']),export_cells=plan['export_cells'],context_cells=plan['context_cells'],
        export_attempts=[p.name for p in (ROOT/E).glob('carrand_texture_raw_context_part_*')],
        export_profiles=[p.name for p in (ROOT/P).glob('carrand_texture_raw_context_part_*')])
    print(json.dumps(result))
