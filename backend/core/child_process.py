"""Processos auxiliares que o jogo sobe e que terminam junto com ele."""

import ctypes
import logging
import signal
import sys
from collections.abc import Callable
from ctypes import wintypes
from typing import Any

logger = logging.getLogger(__name__)

# Fica no módulo enquanto o processo vive: o Windows encerra o grupo quando o
# último identificador do job fecha
_job_handle: Any = None


def end_with_this_process(pid: int) -> None:
    """Põe o processo num Job Object que o Windows encerra junto com este processo."""
    if sys.platform != "win32":
        return

    class BasicLimits(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_int64),
            ("PerJobUserTimeLimit", ctypes.c_int64),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class ExtendedLimits(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", BasicLimits),
            ("IoInfo", ctypes.c_uint64 * 6),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    global _job_handle
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    kernel32.SetInformationJobObject.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]

    job_object_extended_limit_information = 9
    kill_on_job_close = 0x2000
    if _job_handle is None:
        _job_handle = kernel32.CreateJobObjectW(None, None)
        limits = ExtendedLimits()
        limits.BasicLimitInformation.LimitFlags = kill_on_job_close
        kernel32.SetInformationJobObject(
            _job_handle,
            job_object_extended_limit_information,
            ctypes.byref(limits),
            ctypes.sizeof(limits),
        )
    process_set_quota, process_terminate = 0x0100, 0x0001
    kernel32.OpenProcess.restype = wintypes.HANDLE
    process_handle = kernel32.OpenProcess(
        process_set_quota | process_terminate, False, pid
    )
    assigned = process_handle and kernel32.AssignProcessToJobObject(
        _job_handle, process_handle
    )
    if process_handle:
        kernel32.CloseHandle(process_handle)
    if not assigned:
        logger.warning("O processo %s não ficou preso a este", pid)


def parent_death_signal() -> Callable[[], object] | None:
    """
    O `preexec_fn` com que o Linux encerra o filho quando este processo morre. No
    Windows o mesmo papel é do `end_with_this_process`, chamado depois da criação.
    """
    if sys.platform != "linux":
        return None
    libc = ctypes.CDLL(None, use_errno=True)
    set_parent_death_signal = 1
    return lambda: libc.prctl(set_parent_death_signal, signal.SIGKILL)
