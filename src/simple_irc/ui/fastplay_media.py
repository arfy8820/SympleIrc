# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Read playback state exposed by FastPlay's window and accessibility controls."""

from __future__ import annotations

import re

TITLE_PREFIX = "FastPlay - "
# FastPlay joins position, volume and state with commas on Mac, and appends bitrate after a pipe.
STATE = re.compile(r"(?:^|,\s*)(Playing(?: in reverse)?|Paused|Stopped)(?=\s*(?:\||,|$))")


def playback(title: str, status: str) -> tuple[str, str] | None:
    """Return (track, playback state) only when FastPlay reports a loaded track."""
    track = title.removeprefix(TITLE_PREFIX).strip()
    state = STATE.search(status)
    if not title.startswith(TITLE_PREFIX) or not track or not state or state[1] == "Stopped":
        return None
    return track, "Playing" if state[1].startswith("Playing") else "Paused"
