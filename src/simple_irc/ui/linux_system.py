# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""What Linux says about the computer, for /battery, /pc and /pcuptime (release 9.49.2).

Read straight from the files Linux keeps about itself, in /proc and /sys: nothing
is run, and nothing has to be installed. Anything missing or odd in them is None."""

from __future__ import annotations

from pathlib import Path

POWER = Path("/sys/class/power_supply")
PROC = Path("/proc")
NO_BATTERY = "This computer has no battery: it runs on mains power."
STATES = {
    "charging": "charging",
    "discharging": "not plugged in",
    "full": "plugged in",
    "not charging": "plugged in",
}


def word(path: Path) -> str:
    """What one of the files says, or "" if it is not there or cannot be read."""
    try:
        return path.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""


def orca_running() -> bool:
    """Whether Orca, the screen reader, is running (release 9.49.5)."""
    return reader_running("orca")


def cthulhu_running() -> bool:
    """Whether Cthulhu, the compatible Linux screen reader, is running (release 9.61)."""
    return reader_running("cthulhu")


def reader_running(name: str) -> bool:
    """Whether a named screen reader process is running."""
    try:
        return any(word(folder / "comm") == name for folder in PROC.iterdir() if folder.name.isdecimal())
    except OSError:
        return False


def screen_reader_running() -> bool:
    """Whether Orca or Cthulhu is running."""
    return orca_running() or cthulhu_running()


def battery() -> str:
    """What you hear for /battery: the computer's own, not a mouse's or a keyboard's."""
    try:
        supplies = sorted(POWER.iterdir())
    except OSError:
        return NO_BATTERY
    for supply in supplies:
        if word(supply / "type") != "Battery" or word(supply / "scope") == "Device":
            continue
        percent = word(supply / "capacity")
        amount = f" {percent} percent" if percent.isdecimal() else ""
        state = STATES.get(word(supply / "status").lower(), "")
        said = ", ".join(part for part in (amount, state) if part)
        return f"Battery{'' if amount else ' '}{said}." if said else "Linux did not say about the battery."
    return NO_BATTERY


def uptime() -> float | None:
    """Seconds since the computer started."""
    try:
        return float(word(PROC / "uptime").split()[0])
    except (IndexError, ValueError):
        return None


def memory() -> tuple[int, int, int] | None:
    """(percent used, total, free), in bytes."""
    amounts: dict[str, int] = {}
    for line in word(PROC / "meminfo").splitlines():
        name, _, rest = line.partition(":")
        number = rest.split()[0] if rest.split() else ""
        if number.isdecimal():
            amounts[name] = int(number) * 1024  # the file counts in kB
    total, free = amounts.get("MemTotal", 0), amounts.get("MemAvailable", -1)
    if total <= 0 or not 0 <= free <= total:
        return None
    return round(100 * (total - free) / total), total, free
