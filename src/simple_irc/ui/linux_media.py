# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Now playing and /media on Linux (release 9.54), through MPRIS: the way music and
video players on Linux tell the desktop what they play, and take play, pause and skip.
Firefox, Chrome, Chromium, Spotify, VLC, Rhythmbox, Elisa, mpv (with its MPRIS
plugin) and most others take part.

The players are asked over D-Bus, through GLib, with the helper in linux_idle.py, so
nothing has to be installed. Only players already running are asked; none is ever
started.

The answers are written as lines like the ones the Windows script prints (see
now_playing.py), so the same code reads them on every system:

  S, player, Playing/Paused/Stopped, title, artist, album, site, address
  NONE                     no player is open
  F, player                the player did not do that
  SH or SX, player, True/False        shuffle, or shuffle not changed as asked
  RP or RX, player, None/List/Track   repeat, or repeat not changed as asked
  U, player                the player cannot do that
  TL, player, status, seconds in, seconds long"""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from simple_irc.ui.linux_idle import Ask, Boxed, bus_ask
from simple_irc.ui.song_links import song_link

PREFIX = "org.mpris.MediaPlayer2."
PATH = "/org/mpris/MediaPlayer2"
ROOT = "org.mpris.MediaPlayer2"
PLAYER = "org.mpris.MediaPlayer2.Player"
PROPERTIES = "org.freedesktop.DBus.Properties"
# The player needs a moment to change song before it is asked what plays then.
WAIT_SECONDS = {"pause": 0.6, "play": 0.6, "next": 1.5, "back": 1.5, "sleep": 0.3}
METHODS = {"pause": "PlayPause", "play": "PlayPause", "next": "Next", "back": "Previous", "sleep": "Pause"}
# Whether the player says it can do each one; a player that does not say is tried.
ABLE = {
    "pause": "CanControl",
    "play": "CanControl",
    "next": "CanGoNext",
    "back": "CanGoPrevious",
    "sleep": "CanPause",
}
REPEAT_SAID = {"None": "None", "Playlist": "List", "Track": "Track"}  # MPRIS -> as Windows says it
REPEAT_NEXT = {"None": "Playlist", "Playlist": "Track", "Track": "None"}  # off, all, this song, in turn
MICROSECONDS = 1_000_000


@dataclass
class Player:
    service: str
    name: str
    properties: dict[str, object] = field(default_factory=dict)

    @property
    def status(self) -> str:
        status = self.properties.get("PlaybackStatus")
        return status if isinstance(status, str) and status else "Stopped"

    @property
    def metadata(self) -> dict[str, object]:
        found = self.properties.get("Metadata")
        return found if isinstance(found, dict) else {}


def clean(value: object) -> str:
    """One line of text, without tabs or line breaks, from what a player said."""
    if isinstance(value, list):
        value = ", ".join(str(item) for item in value if isinstance(item, str) and item.strip())
    if not isinstance(value, str):
        return ""
    return " ".join(re.sub(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]", " ", value).split())


def _get(ask: Ask, service: str, interface: str, name: str) -> object:
    return ask(False, service, PATH, PROPERTIES, "Get", (interface, name))


def read(ask: Ask, service: str) -> Player:
    """One player, with its name and what it says about what it plays."""
    try:
        name = clean(_get(ask, service, ROOT, "Identity"))
    except OSError:
        name = ""
    # Without a name of its own, the part after the prefix: "vlc", or "firefox" of
    # "firefox.instance_1_23".
    name = name or service.removeprefix(PREFIX).partition(".")[0]
    properties = ask(False, service, PATH, PROPERTIES, "GetAll", (PLAYER,))
    return Player(service, name, properties if isinstance(properties, dict) else {})


def players(ask: Ask = bus_ask) -> list[Player]:
    """Every player that is running and says what it plays. Raises OSError without D-Bus."""
    names = ask(
        False, "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "ListNames", ()
    )
    found = []
    for service in names if isinstance(names, list) else []:
        if isinstance(service, str) and service.startswith(PREFIX):
            try:
                found.append(read(ask, service))
            except OSError:
                continue  # it stopped, or does not answer: the others are still said
    return found


def pick(found: list[Player]) -> Player | None:
    """The one playing, else one paused, else the first: the one /media controls."""
    for wanted in ("Playing", "Paused"):
        for player in found:
            if player.status == wanted:
                return player
    return found[0] if found else None


def row(player: Player) -> str:
    """An S line for one player."""
    data = player.metadata
    title = clean(data.get("xesam:title"))
    address = clean(data.get("xesam:url"))
    site = song_link(address, title)[0] if address else ""
    fields = (
        player.name,
        player.status,
        title,
        clean(data.get("xesam:artist")),
        clean(data.get("xesam:album")),
    )
    return "\t".join(("S", *fields, site, address))


def _whole(value: object) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def answer(
    action: str, delta: int = 0, ask: Ask = bus_ask, wait: Callable[[float], None] = time.sleep
) -> str:
    """Do what /nowplaying, /media or the sleep timer asks, and say how it went in the
    lines above. action is query, pause, play, next, back, sleep, shuffle (on, off or
    status after it), repeat, where, forward or rewind; delta is seconds to jump."""
    found = players(ask)
    if action == "query":
        return "\n".join(row(player) for player in found)
    player = pick(found)
    if player is None:
        return "NONE"
    service, name = player.service, player.name
    word, _, how = action.partition(" ")
    if word in METHODS:
        if player.properties.get(ABLE[word]) is False or (word == "sleep" and player.status != "Playing"):
            return f"F\t{name}"
        try:
            ask(False, service, PATH, PLAYER, METHODS[word], ())
        except OSError:
            return f"F\t{name}"
        wait(WAIT_SECONDS[word])
        try:
            return row(read(ask, service))
        except OSError:
            return row(player)
    if word == "shuffle":
        return _shuffle(ask, player, how)
    if word == "repeat":
        return _repeat(ask, player)
    if word in ("where", "forward", "rewind"):
        return _timeline(ask, player, delta, wait)
    return f"U\t{name}"


def _shuffle(ask: Ask, player: Player, how: str) -> str:
    now = player.properties.get("Shuffle")
    if not isinstance(now, bool):
        return f"U\t{player.name}"
    to = {"on": True, "off": False, "status": now}.get(how, not now)
    try:
        if to != now:
            ask(False, player.service, PATH, PROPERTIES, "Set", (PLAYER, "Shuffle", Boxed(to)))
        after = _get(ask, player.service, PLAYER, "Shuffle")
    except OSError:
        return f"U\t{player.name}"
    return f"{'SH' if after is to else 'SX'}\t{player.name}\t{after is True}"


def _repeat(ask: Ask, player: Player) -> str:
    now = player.properties.get("LoopStatus")
    if not isinstance(now, str) or now not in REPEAT_NEXT:
        return f"U\t{player.name}"
    to = REPEAT_NEXT[now]
    try:
        ask(False, player.service, PATH, PROPERTIES, "Set", (PLAYER, "LoopStatus", Boxed(to)))
        after = _get(ask, player.service, PLAYER, "LoopStatus")
    except OSError:
        return f"U\t{player.name}"
    said = REPEAT_SAID.get(after, "") if isinstance(after, str) else ""
    return f"{'RP' if after == to else 'RX'}\t{player.name}\t{said}"


def _timeline(ask: Ask, player: Player, delta: int, wait: Callable[[float], None]) -> str:
    service, name = player.service, player.name
    length = _whole(player.metadata.get("mpris:length"))
    try:
        # Asked again, as many players do not keep the position in what they sent before.
        position = _whole(_get(ask, service, PLAYER, "Position"))
    except OSError:
        return f"U\t{name}"
    if delta:
        if player.properties.get("CanSeek") is False:
            return f"U\t{name}"
        offset = delta * MICROSECONDS
        if length and position + offset >= length:
            offset = max(0, length - position - MICROSECONDS)  # to near the end, not the next song
        try:
            ask(False, service, PATH, PLAYER, "Seek", (offset,))
        except OSError:
            return f"U\t{name}"
        wait(0.3)
        try:
            position = _whole(_get(ask, service, PLAYER, "Position"))
        except OSError:
            position = max(0, position + offset)
    return f"TL\t{name}\t{player.status}\t{position // MICROSECONDS}\t{length // MICROSECONDS}"
