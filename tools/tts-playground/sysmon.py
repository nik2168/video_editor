"""Samples CPU, RAM, GPU and MLX memory twice a second and publishes them.

GPU figures come from the IOAccelerator registry entry, which needs no sudo on
Apple Silicon. MLX figures are only read once MLX has been imported by a load.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import threading
import time

import psutil

import hub

INTERVAL = 0.5
_extra_pids: dict[str, int] = {}  # label -> pid, e.g. the Kokoro worker
_GPU_RE = {
    "device": re.compile(r'"Device Utilization %"\s*=\s*(\d+)'),
    "renderer": re.compile(r'"Renderer Utilization %"\s*=\s*(\d+)'),
    "tiler": re.compile(r'"Tiler Utilization %"\s*=\s*(\d+)'),
    "mem_used": re.compile(r'"In use system memory"\s*=\s*(\d+)'),
    "mem_alloc": re.compile(r'"Alloc system memory"\s*=\s*(\d+)'),
}


def track_pid(label: str, pid: int | None) -> None:
    if pid:
        _extra_pids[label] = pid
    else:
        _extra_pids.pop(label, None)


def _gpu() -> dict:
    try:
        raw = subprocess.run(
            ["ioreg", "-r", "-d", "1", "-c", "IOAccelerator"],
            capture_output=True, text=True, timeout=2,
        ).stdout
    except Exception:
        return {}
    out = {}
    for key, rx in _GPU_RE.items():
        m = rx.search(raw)
        if m:
            out[key] = int(m.group(1))
    return out


def _thermal() -> dict:
    try:
        raw = subprocess.run(["pmset", "-g", "therm"], capture_output=True, text=True, timeout=2).stdout
    except Exception:
        return {}
    m = re.search(r"CPU_Speed_Limit\s*=\s*(\d+)", raw)
    warn = "No thermal warning" not in raw and "thermal warning level" in raw.lower()
    return {"cpu_speed_limit": int(m.group(1)) if m else 100, "warning": warn}


def _pressure() -> int | None:
    try:
        # Percentage of memory the kernel considers free; low means pressure
        raw = subprocess.run(["sysctl", "-n", "kern.memorystatus_level"], capture_output=True, text=True, timeout=1).stdout
        return 100 - int(raw.strip())
    except Exception:
        return None


def _mlx() -> dict | None:
    mx = sys.modules.get("mlx.core")
    if mx is None:
        return None
    try:
        return {
            "active": mx.get_active_memory(),
            "peak": mx.get_peak_memory(),
            "cache": mx.get_cache_memory(),
        }
    except Exception:
        return None


def _static_info() -> dict:
    def sysctl(name: str) -> str:
        try:
            return subprocess.run(["sysctl", "-n", name], capture_output=True, text=True, timeout=1).stdout.strip()
        except Exception:
            return ""

    gpu_cores = ""
    try:
        raw = subprocess.run(["ioreg", "-r", "-d", "1", "-c", "IOAccelerator"], capture_output=True, text=True, timeout=2).stdout
        m = re.search(r'"gpu-core-count"\s*=\s*(\d+)', raw)
        gpu_cores = m.group(1) if m else ""
    except Exception:
        pass
    return {
        "chip": sysctl("machdep.cpu.brand_string"),
        "cores": psutil.cpu_count(logical=True),
        "perf_cores": sysctl("hw.perflevel0.logicalcpu"),
        "eff_cores": sysctl("hw.perflevel1.logicalcpu"),
        "gpu_cores": gpu_cores,
        "ram_total": psutil.virtual_memory().total,
    }


def _run() -> None:
    me = psutil.Process(os.getpid())
    procs: dict[int, psutil.Process] = {}
    info = _static_info()
    psutil.cpu_percent(percpu=True)
    me.cpu_percent()
    tick = 0
    thermal: dict = {}
    pressure = None
    while True:
        time.sleep(INTERVAL)
        tick += 1
        try:
            vm = psutil.virtual_memory()
            sw = psutil.swap_memory()
            per_core = psutil.cpu_percent(percpu=True)
            if tick % 10 == 1:
                thermal = _thermal()
            if tick % 2 == 1:
                pressure = _pressure()
            processes = [{"label": "server", "rss": me.memory_info().rss, "cpu": me.cpu_percent()}]
            for label, pid in list(_extra_pids.items()):
                p = procs.get(pid)
                if p is None:
                    try:
                        p = procs[pid] = psutil.Process(pid)
                        p.cpu_percent()
                    except psutil.Error:
                        continue
                try:
                    processes.append({"label": label, "rss": p.memory_info().rss, "cpu": p.cpu_percent()})
                except psutil.Error:
                    procs.pop(pid, None)
            hub.publish("system", {
                "t": time.time(),
                "info": info,
                "cpu": {"total": round(sum(per_core) / len(per_core), 1), "cores": per_core},
                "ram": {"total": vm.total, "used": vm.total - vm.available, "available": vm.available,
                        "percent": vm.percent, "wired": getattr(vm, "wired", 0), "pressure": pressure},
                "swap": {"total": sw.total, "used": sw.used},
                "gpu": _gpu(),
                "mlx": _mlx(),
                "processes": processes,
                "thermal": thermal,
            })
        except Exception as exc:  # never let the sampler die
            sys.stderr.write(f"sysmon: {exc}\n")


def start() -> None:
    threading.Thread(target=_run, name="sysmon", daemon=True).start()
