"""
mem_probe_v1.py -- [PROPOSED utility, builder_D47 scratch] peak-memory probe with no installs.

No `resource` module exists on Windows and `psutil` is not installed (confirmed absent in this
environment; R15-11/R119-2 forbid installing it). This reads the current process's
PeakWorkingSetSize via the Windows `psapi.dll` GetProcessMemoryInfo call through ctypes
(stdlib only, no install) -- the OS task-info fallback the brief names.
"""
import ctypes
from ctypes import wintypes


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


_K32 = ctypes.windll.kernel32
_PSAPI = ctypes.windll.psapi
_K32.GetCurrentProcess.restype = wintypes.HANDLE
_PSAPI.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wintypes.DWORD]
_PSAPI.GetProcessMemoryInfo.restype = wintypes.BOOL


def peak_working_set_mb():
    """Current process's peak working-set size in MB, via psapi.dll (ctypes, no install)."""
    counters = PROCESS_MEMORY_COUNTERS()
    counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
    h_process = _K32.GetCurrentProcess()
    ok = _PSAPI.GetProcessMemoryInfo(h_process, ctypes.byref(counters), counters.cb)
    if not ok:
        return None
    return counters.PeakWorkingSetSize / (1024.0 * 1024.0)


if __name__ == "__main__":
    import numpy as np
    a = np.zeros((2000, 2000), dtype=np.float64)  # ~32 MB, to see the probe move
    print("peak working set (MB):", peak_working_set_mb())
    del a
