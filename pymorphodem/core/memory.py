"""Cross-platform system RAM telemetry and structured budget exceptions."""
from __future__ import annotations

import ctypes
import os
import sys


class MemoryBudgetExceededError(MemoryError):
    """Raised when a full-grid working-set estimate exceeds the active budget."""

    def __init__(self, message, *, estimated_mib, limit_mib, rows, cols,
                 bytes_per_cell=512, hydrology=False):
        super().__init__(message)
        self.estimated_mib = float(estimated_mib)
        self.limit_mib = float(limit_mib)
        self.rows = int(rows)
        self.cols = int(cols)
        self.bytes_per_cell = int(bytes_per_cell)
        self.hydrology = bool(hydrology)


def _windows_memory_mib():
    class _MemoryStatusEx(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    status = _MemoryStatusEx()
    status.dwLength = ctypes.sizeof(_MemoryStatusEx)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return None
    total = status.ullTotalPhys / (1024.0 ** 2)
    available = status.ullAvailPhys / (1024.0 ** 2)
    return {
        "total_mib": total,
        "available_mib": available,
        "used_mib": max(0.0, total - available),
    }


def _linux_memory_mib():
    info = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as handle:
        for line in handle:
            parts = line.split()
            if len(parts) >= 2 and parts[0].endswith(":"):
                key = parts[0][:-1]
                try:
                    info[key] = float(parts[1]) / 1024.0  # KiB -> MiB
                except ValueError:
                    continue
    total = info.get("MemTotal")
    if total is None or total <= 0:
        return None
    if "MemAvailable" in info:
        available = info["MemAvailable"]
    else:
        available = info.get("MemFree", 0.0) + info.get("Buffers", 0.0) + info.get("Cached", 0.0)
    available = max(0.0, min(total, available))
    return {
        "total_mib": total,
        "available_mib": available,
        "used_mib": max(0.0, total - available),
    }


def _macos_memory_mib():
    # Use libc sysctlbyname / POSIX sysconf without spawning subprocesses.
    total_bytes = ctypes.c_uint64(0)
    size = ctypes.c_size_t(ctypes.sizeof(total_bytes))
    libc = ctypes.CDLL("/usr/lib/libc.dylib")
    if libc.sysctlbyname(b"hw.memsize", ctypes.byref(total_bytes), ctypes.byref(size), None, 0) == 0:
        total = float(total_bytes.value) / (1024.0 ** 2)
    else:
        total = (os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")) / (1024.0 ** 2)
    if total <= 0:
        return None
    avail_bytes = ctypes.c_uint64(0)
    avail_size = ctypes.c_size_t(ctypes.sizeof(avail_bytes))
    page_size = int(os.sysconf("SC_PAGE_SIZE"))
    available = total * 0.5
    if libc.sysctlbyname(b"vm.page_free_count", ctypes.byref(avail_bytes), ctypes.byref(avail_size), None, 0) == 0:
        available = max(0.0, min(total, (float(avail_bytes.value) * page_size) / (1024.0 ** 2)))
    return {
        "total_mib": total,
        "available_mib": available,
        "used_mib": max(0.0, total - available),
    }


def get_system_memory_mib():
    """Return total/available/used physical RAM in MiB, or None if unavailable."""
    try:
        if sys.platform.startswith("win"):
            result = _windows_memory_mib()
        elif sys.platform.startswith("linux"):
            result = _linux_memory_mib()
        elif sys.platform == "darwin":
            result = _macos_memory_mib()
        else:
            return None
        if not result or result["total_mib"] <= 0:
            return None
        return result
    except Exception:
        return None
