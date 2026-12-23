# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Starting where you left off (release 8.5): with "When the program starts, go back to the
channel or private chat I was in when I closed it" ticked on the Window tab, closing the
program keeps the server and channel, or private conversation (release 8.9), you were in,
and the next start makes that server the one in front and, once it connects, joins that
channel if it needs to and goes to it.

Rejoining every channel (release 9.17): with "When the program starts, join again every
channel I was in when I closed it" ticked, closing keeps every channel you are in on every
server, and the next start joins them again along with each server's saved channels. A
server that was not connected when you closed keeps the channels it had before."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame


def remember(frame: MainFrame) -> None:
    """Closing: keep where you are, if you chose that: a channel, or a private conversation
    (release 8.9). A direct chat (DCC) is not kept."""
    if not frame.settings.start_where_left:
        return
    conn = frame.servers.active
    channel = conn.channel if conn is not None and conn.channel else ""
    usable = conn is not None and bool(conn.profile.id) and bool(channel) and channel[:1] != "="
    place = (conn.profile.id, channel) if usable and conn is not None else ()
    if place != frame.settings.last_place:
        frame.change_settings(last_place=place)


def choose(frame: MainFrame) -> None:
    """Starting: put the server you left off on in front, and have it go to the place."""
    if not frame.settings.start_where_left or len(frame.settings.last_place) != 2:
        return
    server, channel = frame.settings.last_place
    for conn in frame.servers.connections:
        if conn.profile.id == server:
            frame.servers.active = conn
            conn.start_place = channel
            if channel[:1] not in ("#", "&"):
                conn.open_query(channel)  # gone to once the server welcomes you (release 8.9)
            return


def remember_channels(frame: MainFrame) -> None:
    """Closing: keep every channel you are in, on every server, if you chose that (release 9.17)."""
    if not frame.settings.rejoin_all:
        return
    old = frame.settings.last_channels
    kept: list[tuple[str, str]] = []
    for conn in frame.servers.connections:
        server = conn.profile.id
        if not server:
            continue
        if conn.registered:
            channels = conn.places_to_keep()
        elif conn.last_joined:
            channels = list(conn.last_joined)  # closed while reconnecting after a drop
        else:
            channels = [channel for place, channel in old if place == server]  # not connected this time
        for channel in channels:
            if channel[:1] in ("#", "&") and (server, channel) not in kept:
                kept.append((server, channel))
    if tuple(kept) != old:
        frame.change_settings(last_channels=tuple(kept))


def choose_channels(frame: MainFrame) -> None:
    """Starting: give each server the channels it had when you closed, to join once it connects."""
    if not frame.settings.rejoin_all:
        return
    kept = frame.settings.last_channels
    for conn in frame.servers.connections:
        conn.start_channels = [channel for place, channel in kept if place == conn.profile.id]
