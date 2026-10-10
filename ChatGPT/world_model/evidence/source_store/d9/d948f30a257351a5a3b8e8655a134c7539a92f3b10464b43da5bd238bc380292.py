"""Windows 10/11 Job Object adapter for explicitly owned trusted processes.

Create suspended, assign before resume, forbid breakaway, kill on last job-handle
close. Memory/process limits are kernel enforced. Time/output limits belong to
the polling supervisor. No shell, inherited handles or visible console.
"""
import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
import re
import subprocess

from .contracts import ContractError, positive_int

SIZE_T = c.c_size_t
DWORD = c.c_uint32
HANDLE = c.c_void_p
LARGE = c.c_int64


class BasicLimits(c.Structure):
    _fields_ = [("process_time", LARGE), ("job_time", LARGE), ("flags", DWORD),
                ("min_ws", SIZE_T), ("max_ws", SIZE_T), ("processes", DWORD),
                ("affinity", SIZE_T), ("priority", DWORD), ("scheduling", DWORD)]


class IoCounters(c.Structure):
    _fields_ = [(name, c.c_uint64) for name in ("read_ops", "write_ops", "other_ops", "read_bytes", "write_bytes", "other_bytes")]


class ExtendedLimits(c.Structure):
    _fields_ = [("basic", BasicLimits), ("io", IoCounters), ("process_memory", SIZE_T),
                ("job_memory", SIZE_T), ("peak_process_memory", SIZE_T), ("peak_job_memory", SIZE_T)]


class Accounting(c.Structure):
    _fields_ = [("user", LARGE), ("kernel", LARGE), ("period_user", LARGE), ("period_kernel", LARGE),
                ("page_faults", DWORD), ("total_processes", DWORD), ("active_processes", DWORD), ("terminated", DWORD)]


class BasicAndIo(c.Structure):
    _fields_ = [("basic", Accounting), ("io", IoCounters)]


class StartupInfo(c.Structure):
    _fields_ = [("cb", DWORD), ("reserved", w.LPWSTR), ("desktop", w.LPWSTR), ("title", w.LPWSTR),
                ("x", DWORD), ("y", DWORD), ("xsize", DWORD), ("ysize", DWORD), ("chars_x", DWORD),
                ("chars_y", DWORD), ("fill", DWORD), ("flags", DWORD), ("show", w.WORD),
                ("reserved_count", w.WORD), ("reserved_bytes", c.POINTER(c.c_byte)),
                ("stdin", HANDLE), ("stdout", HANDLE), ("stderr", HANDLE)]


class ProcessInfo(c.Structure):
    _fields_ = [("process", HANDLE), ("thread", HANDLE), ("pid", DWORD), ("tid", DWORD)]


class ProcessList(c.Structure):
    _fields_ = [("assigned", DWORD), ("listed", DWORD), ("pids", SIZE_T * 65)]


class ProcessMemory(c.Structure):
    _fields_ = [("cb", DWORD), ("faults", DWORD)] + [(name, SIZE_T) for name in
                 ("peak_ws", "ws", "peak_paged", "paged", "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile", "private")]


def kernel():
    if os.name != "nt":
        raise ContractError("Windows Job Object adapter requires Windows")
    api = c.WinDLL("kernel32", use_last_error=True)
    signatures = {
        "CreateJobObjectW": ([c.c_void_p, w.LPCWSTR], HANDLE),
        "OpenJobObjectW": ([DWORD, w.BOOL, w.LPCWSTR], HANDLE),
        "SetInformationJobObject": ([HANDLE, c.c_int, c.c_void_p, DWORD], w.BOOL),
        "QueryInformationJobObject": ([HANDLE, c.c_int, c.c_void_p, DWORD, c.c_void_p], w.BOOL),
        "AssignProcessToJobObject": ([HANDLE, HANDLE], w.BOOL),
        "CreateProcessW": ([w.LPCWSTR, w.LPWSTR, c.c_void_p, c.c_void_p, w.BOOL, DWORD,
                            c.c_void_p, w.LPCWSTR, c.POINTER(StartupInfo), c.POINTER(ProcessInfo)], w.BOOL),
        "ResumeThread": ([HANDLE], DWORD), "CloseHandle": ([HANDLE], w.BOOL),
        "TerminateJobObject": ([HANDLE, c.c_uint], w.BOOL), "TerminateProcess": ([HANDLE, c.c_uint], w.BOOL),
        "GetExitCodeProcess": ([HANDLE, c.POINTER(DWORD)], w.BOOL),
        "WaitForSingleObject": ([HANDLE, DWORD], DWORD),
        "OpenProcess": ([DWORD, w.BOOL, DWORD], HANDLE),
        "IsProcessInJob": ([HANDLE, HANDLE, c.POINTER(w.BOOL)], w.BOOL),
        "K32GetProcessMemoryInfo": ([HANDLE, c.c_void_p, DWORD], w.BOOL),
        "CreateFileW": ([w.LPCWSTR, DWORD, DWORD, c.c_void_p, DWORD, DWORD, HANDLE], HANDLE),
        "GetCurrentProcess": ([], HANDLE),
        "GetProcessAffinityMask": ([HANDLE, c.POINTER(SIZE_T), c.POINTER(SIZE_T)], w.BOOL),
    }
    for name, (args, result) in signatures.items():
        fn = getattr(api, name)
        fn.argtypes, fn.restype = args, result
    return api


def checked(result):
    if not result:
        raise c.WinError(c.get_last_error())
    return result


class ExclusiveRunLock:
    """Kernel-held nonshared file lock; a leftover pathname is not a stale lock."""
    def __init__(self, path):
        self.api, self.handle = kernel(), None
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        handle = self.api.CreateFileW(str(path.resolve()), 0xC0000000, 0, None, 4, 0x80, None)
        if handle == c.c_void_p(-1).value:
            raise c.WinError(c.get_last_error())
        self.handle = handle

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if self.handle:
            checked(self.api.CloseHandle(self.handle))
            self.handle = None


def assert_previous_job_stopped(name: str):
    if not isinstance(name, str) or not re.fullmatch(r"world-model-[0-9a-f]{32}", name):
        raise ContractError("Invalid saved owned-job identity")
    api = kernel()
    handle = api.OpenJobObjectW(4, False, name)
    if not handle:
        if c.get_last_error() == 2:
            return
        raise c.WinError(c.get_last_error())
    try:
        accounting = Accounting()
        checked(api.QueryInformationJobObject(handle, 1, c.byref(accounting), c.sizeof(accounting), None))
        if accounting.active_processes:
            raise ContractError("Previous owned tree is still active/stopping; no overlapping restart")
    finally:
        checked(api.CloseHandle(handle))


class WindowsJob:
    def __init__(self, *, memory_bytes: int, process_limit: int, cpu_count: int, name=None):
        for field, value in (("memory_bytes", memory_bytes), ("process_limit", process_limit), ("cpu_count", cpu_count)):
            positive_int(value, field)
        self.api, self.handle, self.process = kernel(), None, None
        self.pid = None
        self.witnesses = {}
        self.sampled_peak_private_bytes = 0
        try:
            if name is not None and not re.fullmatch(r"world-model-[0-9a-f]{32}", name):
                raise ContractError("Invalid owned-job identity")
            self.handle = checked(self.api.CreateJobObjectW(None, name))
            if c.get_last_error() == 183:
                raise ContractError("Owned-job name already exists; refuse attaching to another job")
            limits = ExtendedLimits()
            limits.basic.flags = 0x2000 | 0x200 | 0x8 | 0x10 | 0x20 | 0x400
            limits.basic.processes, limits.job_memory = process_limit, memory_bytes
            available, system = SIZE_T(), SIZE_T()
            checked(self.api.GetProcessAffinityMask(self.api.GetCurrentProcess(), c.byref(available), c.byref(system)))
            bits = [1 << i for i in range(c.sizeof(SIZE_T) * 8) if available.value & (1 << i)]
            if cpu_count > len(bits):
                raise ContractError("Requested CPU count exceeds this process's allowed affinity")
            limits.basic.affinity = sum(bits[:cpu_count])
            limits.basic.priority = 0x4000  # BELOW_NORMAL_PRIORITY_CLASS
            checked(self.api.SetInformationJobObject(self.handle, 9, c.byref(limits), c.sizeof(limits)))
        except BaseException:
            self.close()
            raise

    def start(self, argv: list[str], *, cwd: Path, environment: dict[str, str]):
        if self.process:
            raise ContractError("A job adapter starts exactly one root process")
        if not isinstance(argv, list) or not argv or any(not isinstance(v, str) or "\0" in v for v in argv):
            raise ContractError("Explicit argument list required")
        executable = Path(argv[0])
        if not executable.is_absolute() or not executable.is_file() or executable.suffix.lower() != ".exe":
            raise ContractError("Supply the absolute trusted executable; no PATH or shell resolution")
        if (not isinstance(environment, dict) or not environment
                or any(not isinstance(k, str) or not k or "=" in k or "\0" in k or not isinstance(v, str) or "\0" in v
                       for k, v in environment.items()) or len({k.upper() for k in environment}) != len(environment)):
            raise ContractError("Explicit unambiguous string environment required")
        command = subprocess.list2cmdline(argv)
        if len(command) >= 32767:
            raise ContractError("Windows command line exceeds limit")
        env = c.create_unicode_buffer("\0".join(f"{k}={v}" for k, v in sorted(environment.items(), key=lambda kv: kv[0].upper())) + "\0\0")
        info, process = StartupInfo(), ProcessInfo()
        info.cb = c.sizeof(info)
        checked(self.api.CreateProcessW(str(executable), c.create_unicode_buffer(command), None, None, False,
                                       0x4 | 0x8000000 | 0x400, env, str(Path(cwd).resolve(strict=True)),
                                       c.byref(info), c.byref(process)))
        self.process, self.pid = process.process, process.pid
        try:
            checked(self.api.AssignProcessToJobObject(self.handle, self.process))
            if self.api.ResumeThread(process.thread) == 0xFFFFFFFF:
                raise c.WinError(c.get_last_error())
        except BaseException:
            self.api.TerminateProcess(self.process, 125)  # only this owned, still-suspended/assigned process
            self.api.WaitForSingleObject(self.process, 5000)
            raise
        finally:
            checked(self.api.CloseHandle(process.thread))

    def accounting(self) -> dict:
        processes = ProcessList()
        checked(self.api.QueryInformationJobObject(self.handle, 3, c.byref(processes), c.sizeof(processes), None))
        current_private = 0
        for pid in processes.pids[:processes.listed]:
            if pid not in self.witnesses:
                witness = self.api.OpenProcess(0x100000 | 0x1000 | 0x10, False, pid)
                if not witness:
                    if c.get_last_error() == 87:  # process exited before opening, not a query failure
                        continue
                    raise c.WinError(c.get_last_error())
                belongs = w.BOOL()
                if not self.api.IsProcessInJob(witness, self.handle, c.byref(belongs)) or not belongs.value:
                    self.api.CloseHandle(witness)
                    continue
                self.witnesses[pid] = witness
            memory = ProcessMemory()
            memory.cb = c.sizeof(memory)
            if self.api.K32GetProcessMemoryInfo(self.witnesses[pid], c.byref(memory), c.sizeof(memory)):
                current_private += memory.private
        self.sampled_peak_private_bytes = max(self.sampled_peak_private_bytes, current_private)
        limits, totals = ExtendedLimits(), BasicAndIo()
        checked(self.api.QueryInformationJobObject(self.handle, 9, c.byref(limits), c.sizeof(limits), None))
        checked(self.api.QueryInformationJobObject(self.handle, 8, c.byref(totals), c.sizeof(totals), None))
        return {"active_processes": totals.basic.active_processes, "total_processes": totals.basic.total_processes,
                "reported_peak_job_memory_bytes": limits.peak_job_memory,
                "sampled_peak_private_bytes": self.sampled_peak_private_bytes,
                "applied_memory_limit_bytes": limits.job_memory, "applied_limit_flags": limits.basic.flags,
                "applied_affinity_mask": limits.basic.affinity,
                "cpu_seconds": (totals.basic.user + totals.basic.kernel) / 1e7,
                "io_read_bytes": totals.io.read_bytes, "io_write_bytes": totals.io.write_bytes}

    def exit_code(self):
        if not self.process or self.api.WaitForSingleObject(self.process, 0) == 258:
            return None
        value = DWORD()
        checked(self.api.GetExitCodeProcess(self.process, c.byref(value)))
        return value.value

    def terminate(self):
        checked(self.api.TerminateJobObject(self.handle, 124))

    def wait_stopped(self, seconds=5) -> bool:
        import time
        until = time.monotonic() + seconds
        handles = list(self.witnesses.values()) + ([self.process] if self.process else [])
        for handle in handles:
            remaining = max(0, int((until - time.monotonic()) * 1000))
            if self.api.WaitForSingleObject(handle, remaining) != 0:
                return False
        return True

    def close(self):
        if self.handle:
            self.api.CloseHandle(self.handle)  # KILL_ON_JOB_CLOSE includes every descendant
            self.handle = None
        if self.process:
            self.api.CloseHandle(self.process)
            self.process = None
        for witness in self.witnesses.values():
            self.api.CloseHandle(witness)
        self.witnesses.clear()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
