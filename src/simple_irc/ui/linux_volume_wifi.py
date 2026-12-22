# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The computer's volume (/volume) and Wi-Fi (/wifi) on Linux (release 9.55).

Both ask the tools the desktop already has, so nothing has to be installed:

- Volume: wpctl, for PipeWire, which most Linuxes now use; otherwise pactl, for
  PulseAudio (PipeWire answers it too). It is the default speakers' or
  headphones' volume, as on Windows.
- Wi-Fi: nmcli, for NetworkManager, which GNOME, KDE and most desktops use. It
  only asks what it knows already: it never scans or changes anything.

They are asked in English (LC_ALL=C), so the answers can be read whatever language
the computer speaks."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from collections.abc import Callable, Sequence

WAIT_SECONDS = 5
# Runs a tool and gives what it printed; raises OSError if it cannot run or says no.
Run = Callable[[Sequence[str]], str]
Find = Callable[[str], str | None]
NOT_RUNNING = "the sound system (PipeWire or PulseAudio) is not running"


def run(arguments: Sequence[str]) -> str:
    environment = {**os.environ, "LC_ALL": "C"}
    try:
        done = subprocess.run(
            list(arguments),
            capture_output=True,
            text=True,
            errors="replace",
            timeout=WAIT_SECONDS,
            env=environment,
            check=False,
        )
    except FileNotFoundError as error:
        raise OSError(f"{arguments[0]} is not installed") from error
    except subprocess.SubprocessError as error:
        raise OSError(f"{arguments[0]} did not answer in time") from error
    if done.returncode != 0:
        said = (done.stderr or done.stdout).strip().splitlines()
        raise OSError(said[0] if said else f"{arguments[0]} said no")
    return done.stdout


class Volume:
    """The default speakers' or headphones' volume, like battery_volume.Volume: use with "with"."""

    def __init__(self, run: Run = run, find: Find | None = None) -> None:
        self._run = run
        find = find or shutil.which
        if find("wpctl"):
            self.tool = "wpctl"
        elif find("pactl"):
            self.tool = "pactl"
        else:
            raise OSError("it needs wpctl (PipeWire) or pactl (PulseAudio), and neither is installed")

    def run(self, arguments: Sequence[str]) -> str:
        try:
            return self._run(arguments)
        except OSError as error:
            said = str(error).lower()
            if "connection" in said or "could not connect" in said or "refused" in said:
                raise OSError(NOT_RUNNING) from error
            raise

    def __enter__(self) -> Volume:
        return self

    def __exit__(self, *details: object) -> None:
        pass

    def _wpctl(self) -> tuple[int, bool]:
        said = self.run(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"])
        found = re.search(r"Volume:\s*([0-9.]+)", said)
        if found is None:
            raise OSError("PipeWire did not say the volume")
        return round(float(found.group(1)) * 100), "MUTED" in said

    @property
    def level(self) -> int:
        """0 to 100 (or more, if something else turned it up past 100)."""
        if self.tool == "wpctl":
            return self._wpctl()[0]
        said = self.run(["pactl", "get-sink-volume", "@DEFAULT_SINK@"])
        found = [int(percent) for percent in re.findall(r"(\d+)%", said)]
        if not found:
            raise OSError("PulseAudio did not say the volume")
        return round(sum(found) / len(found))  # the average of left and right

    @level.setter
    def level(self, percent: int) -> None:
        percent = max(0, min(100, percent))
        if self.tool == "wpctl":
            self.run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{percent / 100:.2f}"])
        else:
            self.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{percent}%"])

    @property
    def muted(self) -> bool:
        if self.tool == "wpctl":
            return self._wpctl()[1]
        said = self.run(["pactl", "get-sink-mute", "@DEFAULT_SINK@"])
        return bool(re.search(r"Mute:\s*yes", said))

    @muted.setter
    def muted(self, on: bool) -> None:
        if self.tool == "wpctl":
            self.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "1" if on else "0"])
        else:
            self.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1" if on else "0"])


def fields(line: str) -> list[str]:
    """nmcli's terse line split at its colons; a colon in a name comes as \\:."""
    parts, current, escaped = [], "", False
    for letter in line:
        if escaped:
            current += letter
            escaped = False
        elif letter == "\\":
            escaped = True
        elif letter == ":":
            parts.append(current)
            current = ""
        else:
            current += letter
    parts.append(current)
    return parts


def wifi_text(output: str) -> str:
    """What you hear for /wifi, from nmcli's list of the networks it knows."""
    for line in output.splitlines():
        parts = fields(line)
        if len(parts) >= 3 and parts[0] == "yes":
            name = " ".join(parts[1].split())
            signal = f", signal {parts[2]} percent" if parts[2].isdecimal() else ""
            if not name:
                return f"Connected to a Wi-Fi network that does not say its name{signal}."
            return f"Connected to {name}{signal}."
    return "You are not on Wi-Fi: this computer has no Wi-Fi, or it is not connected."


def wifi(run: Run = run, find: Find | None = None) -> str:
    """What you hear for /wifi. Raises OSError if NetworkManager cannot be asked."""
    if not (find or shutil.which)("nmcli"):
        raise OSError("it needs nmcli (NetworkManager), which is not installed")
    return wifi_text(
        run(["nmcli", "-t", "-f", "ACTIVE,SSID,SIGNAL", "device", "wifi", "list", "--rescan", "no"])
    )
