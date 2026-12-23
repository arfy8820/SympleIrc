# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""macOS desktop services used by local slash commands."""

from __future__ import annotations

import re
import subprocess
import time
from ctypes import CDLL, c_bool, c_double, c_int, c_uint32
from functools import lru_cache


def command(*arguments: str) -> str:
    try:
        return subprocess.run(
            arguments, capture_output=True, text=True, errors="replace", timeout=8, check=True
        ).stdout.strip(" \r\n")
    except subprocess.CalledProcessError as error:
        raise OSError(error.stderr.strip() or "macOS did not answer") from error
    except subprocess.TimeoutExpired as error:
        raise OSError("macOS did not answer in time") from error


@lru_cache(maxsize=1)
def idle_function():
    graphics = CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
    call = graphics.CGEventSourceSecondsSinceLastEventType
    call.argtypes, call.restype = (c_int, c_uint32), c_double
    return call


def idle_seconds() -> float:
    return idle_function()(0, 0xFFFFFFFF)  # combined session state, any input event


def locked() -> bool:
    # The session dictionary exposes this value on macOS versions that report screen lock.
    from ctypes import c_void_p

    from simple_irc.ui.mac_accessibility import method, ns_string

    graphics = CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
    session = graphics.CGSessionCopyCurrentDictionary
    session.argtypes, session.restype = (), c_void_p
    if not (info := session()):
        return False
    try:
        value = method(b"objectForKey:", c_void_p, c_void_p)(info, ns_string("CGSSessionScreenIsLocked"))
        return bool(method(b"boolValue", c_bool)(value))
    finally:
        method(b"release", None)(info)


def battery() -> str:
    output = command("/usr/bin/pmset", "-g", "batt")
    reading = re.search(r"(\d+)%;\s*([^;\n]+)", output)
    if reading is None:
        return "This computer has no battery: it runs on mains power."
    percent, state = reading.groups()
    state = {"discharging": "not plugged in", "charged": "plugged in", "AC attached": "plugged in"}.get(
        state.strip(), state.strip()
    )
    return f"Battery {percent} percent, {state}."


class Volume:
    def __enter__(self) -> Volume:
        return self

    def __exit__(self, *details: object) -> None:
        pass

    @property
    def level(self) -> int:
        value = command("/usr/bin/osascript", "-e", "output volume of (get volume settings)")
        if not value.isdecimal():
            raise OSError("the current audio output has no adjustable volume")
        return int(value)

    @level.setter
    def level(self, percent: int) -> None:
        command("/usr/bin/osascript", "-e", f"set volume output volume {max(0, min(100, percent))}")

    @property
    def muted(self) -> bool:
        return command("/usr/bin/osascript", "-e", "output muted of (get volume settings)") == "true"

    @muted.setter
    def muted(self, on: bool) -> None:
        command("/usr/bin/osascript", "-e", f"set volume output muted {'true' if on else 'false'}")


def uptime() -> float | None:
    try:
        start = re.search(r"sec\s*=\s*(\d+)", command("/usr/sbin/sysctl", "-n", "kern.boottime"))
        return max(0, time.time() - int(start.group(1))) if start else None
    except OSError:
        return None


def memory() -> tuple[int, int, int] | None:
    try:
        total = int(command("/usr/sbin/sysctl", "-n", "hw.memsize"))
        output = command("/usr/bin/vm_stat")
        page = re.search(r"page size of (\d+)", output)
        pages = dict(re.findall(r"^Pages (free|inactive|speculative):\s*(\d+)\.", output, re.M))
        if not page or len(pages) != 3 or total <= 0:
            return None
        free = min(total, sum(map(int, pages.values())) * int(page.group(1)))
        return round(100 * (total - free) / total), total, free
    except (OSError, ValueError):
        return None


def wifi() -> str:
    from ctypes import c_char_p, c_long, c_void_p

    from simple_irc.ui.mac_accessibility import method, runtime

    CDLL("/System/Library/Frameworks/CoreWLAN.framework/CoreWLAN")
    client = method(b"sharedWiFiClient", c_void_p)(runtime().objc_getClass(b"CWWiFiClient"))
    interface = method(b"interface", c_void_p)(client)
    rssi = method(b"rssiValue", c_long)(interface)
    if rssi >= 0:
        return "No active Wi-Fi connection was reported."
    name = method(b"ssid", c_void_p)(interface)
    if not name:
        return f"Wi-Fi signal {rssi} dBm. macOS did not share the network name."
    network = method(b"UTF8String", c_char_p)(name).decode("utf-8")
    return f"Connected to {network}, signal {rssi} dBm."
