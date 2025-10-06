from __future__ import annotations
import subprocess
from typing import Optional


def is_vlc_playing() -> bool:
    # Very rough heuristic example
    try:
        out = subprocess.check_output(["pgrep", "vlc"]).decode().strip()
        return bool(out)
    except Exception:
        return False


def set_system_volume_linux(percent: int) -> None:
    # Requires 'pactl'
    percent = max(0, min(150, percent))
    subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{percent}%"]) 

