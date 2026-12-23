# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Sharing a server with a friend (release 9.46.2).

/sharelink copies an IRC link to the server you are on and the channel you are in.
/addserver reads such a link, from after the command or from the clipboard, and opens
the Add server window with it filled in. Nothing is added, and nothing connects, until
OK is pressed there. Both are in the File menu."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import wx

from simple_irc.network import known_certificates
from simple_irc.settings.networks import NETWORKS
from simple_irc.settings.server_links import ServerLink, good_channel, make_link, read_address, read_link
from simple_irc.settings.settings_store import (
    DEFAULT_PROFILE,
    ServerProfile,
    default_name,
    new_profile_id,
    parse_channel_keys,
    save_settings,
)
from simple_irc.ui.links_support import copy_to_clipboard
from simple_irc.ui.paste_lines import clipboard_text
from simple_irc.ui.server_dialog import ServerDialog

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

SHARE_USAGE = (
    "Usage: /sharelink for this server and channel, /sharelink server for the server alone, "
    "or /sharelink #channel for another channel."
)
ADD_USAGE = (
    "No IRC link was found. Copy the link your friend sent, which starts with ircs://, or the whole "
    "message it is in, then type /addserver again. Or type the link or the server's address after "
    "it, such as /addserver irc.libera.chat."
)


def share(frame: MainFrame, argument: str) -> None:
    """/sharelink: copy a link to the server you are on."""

    def say(text: str) -> None:
        frame.add_message(text, speak=True)

    conn = frame.servers.active
    if conn is None:
        say("No server is set up. Press Control+comma to add one.")
        return
    wanted = argument.strip()
    if wanted.lower() == "server":
        channel = ""
    elif wanted:
        if not good_channel(wanted):
            say(SHARE_USAGE)
            return
        channel = wanted
    else:  # a private conversation is never put in a link
        channel = conn.channel if conn.channel and good_channel(conn.channel) else ""
    profile = conn.profile
    link = make_link(profile.server, profile.port, channel)
    if not copy_to_clipboard(link):
        say("The link could not be copied. Another program may be using the clipboard. Try again.")
        return
    words = [
        f"Copied a link to {channel or conn.name}: {link}",
        "It does not have your nickname or any password in it.",
    ]
    keys = {name.lower(): key for name, key in parse_channel_keys(profile.channels)}
    if channel and keys.get(channel.lower()):
        words.append(f"{channel} needs a password, so tell them that yourself.")
    if profile.bouncer_network:
        words.append("This server is your bouncer, so the link is no use to anyone else.")
    if known_certificates.key(profile.server, profile.port) in known_certificates.load():
        words.append(
            "This server makes its own certificate, so tell them to tick Accept this server's own "
            "certificate, Alt+A, when they add it."
        )
    words.append("In Simple IRC, your friend copies the link and types /addserver.")
    say(" ".join(words))


def free_name(base: str, taken: list[str]) -> str:
    """A name no other server has: Libera, or Libera 2."""
    lowered = {name.lower() for name in taken}
    name, number = base, 2
    while name.lower() in lowered:
        name, number = f"{base} {number}", number + 1
    return name


def profile_for(frame: MainFrame, link: ServerLink) -> ServerProfile:
    """A new server from a link, with your own nickname. Its certificate box is never ticked."""
    servers = frame.settings.servers
    active = frame.servers.active
    first = frame.settings.first_nick or DEFAULT_PROFILE.nick
    nick = active.profile.nick if active else servers[0].nick if servers else first
    known = [n.name for n in NETWORKS if n.address == link.server.lower()]
    base = known[0] if known else link.server if ":" in link.server else default_name(link.server)
    if base.isdecimal():  # the address is only numbers
        base = link.server
    return ServerProfile(
        name=free_name(base, [p.name for p in servers]),
        server=link.server,
        port=link.port,
        nick=nick,
        channels=", ".join(link.channels),
    )


def note_for(link: ServerLink) -> str:
    """What the Add server window says about the link, read as it opens."""
    changed = (
        " The link's own port was not a secure one, so this is the usual secure port."
        if link.port_changed
        else ""
    )
    return (
        f"The link goes to {link.place()}.{changed} Check your nickname, then press OK to add it, "
        "or Escape to leave it. Only if whoever runs the server says it makes its own certificate, "
        "tick Accept this server's own certificate, Alt+A."
    )


def add(frame: MainFrame, argument: str) -> None:
    """/addserver: open the Add server window, filled in from a link."""

    def say(text: str) -> None:
        frame.add_message(text, speak=True)

    typed = argument.strip()
    link = (read_link(typed) or read_address(typed)) if typed else read_link(clipboard_text())
    if link is None:
        say(ADD_USAGE)
        return
    for profile in frame.settings.servers:
        if (profile.server.lower(), profile.port) == (link.server.lower(), link.port):
            join = f", then /join {link.channels[0]}" if link.channels else ""
            say(f"That server is already in your list, as {profile.name}. Type /server {profile.name}{join}.")
            return
    others = [p.name for p in frame.settings.servers]
    dialog = ServerDialog(frame, profile_for(frame, link), others, "Add server", note_for(link))
    try:
        chosen = dialog.result if dialog.ShowModal() == wx.ID_OK else None
    finally:
        dialog.Destroy()
    frame.input_box.SetFocus()
    if chosen is None:
        say("No server was added.")
        return
    old = frame.settings
    friends = [(conn, conn.notify.names()) for conn in frame.connections]
    frame.settings = replace(old, servers=(*old.servers, replace(chosen, id=new_profile_id())))
    saved = save_settings(frame.settings)
    frame.use_settings(old, friends)  # says it was added, and connects if that is ticked
    if not saved:
        say("The server could not be saved, so it will be gone when you close the program.")
    if not chosen.autoconnect:
        say(f"To connect to it, type /connect {chosen.name}.")
    elif old.servers:
        say(f"To go to it, type /server {chosen.name}.")
