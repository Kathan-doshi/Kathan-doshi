from __future__ import annotations
import platform
import psutil


def system_info() -> dict:
    return {
        "system": platform.system(),
        "release": platform.release(),
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "memory_percent": psutil.virtual_memory().percent,
    }


def power_off() -> str:
    # Placeholder implementation. On Linux, requires permissions.
    return "Power off requested (not executed in dev mode)."
