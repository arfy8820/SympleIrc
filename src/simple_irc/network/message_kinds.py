# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""What kind of message each one is, so it goes in the right reading buffer (release 9.49).

The window asks before it shows a message (ui/review_buffer.py), and the server's
connection before it counts one as unread, so both always agree."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from simple_irc.protocol.irc_protocol import irc_lower

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection
    from simple_irc.settings.settings_store import Settings

# "own" is a message you sent, kept only if you chose to have them in the reading buffers.
Kind = Literal["channel", "private", "services", "bots", "members", "own"]
SERVICES = frozenset(
    [
        "nickserv",
        "chanserv",
        "memoserv",
        "hostserv",
        "botserv",
        "operserv",
        "saslserv",
        "authserv",
        "helpserv",
        "infoserv",
        "rootserv",
        "statserv",
        "groupserv",
        "gameserv",
        "userserv",
        "spamserv",
        "alis",
        "global",
    ]
)
# Only for notices: on some networks these are services, and on others anyone's nickname.
NOTICE_SERVICES = frozenset(("q", "x", "l"))


def is_services(place: str) -> bool:
    """Whether a place is a conversation with a network's services, such as NickServ: what is
    typed there can be a password, so it is never kept (one rule for chat logs and for the
    lines Up brings back, release 9.68.1). Only services are written to at an address, such as
    NickServ@services.dal.net, Q@CServe.quakenet.org or X@channels.undernet.org."""
    if not place or place[:1] in ("#", "&"):
        return False
    nick, _, address = place.partition("@")
    return bool(nick) and (bool(address) or irc_lower(nick).endswith("serv"))


def kind_of(
    settings: Settings, source: ServerConnection | None, place: str | None, sender: str, hint: str = ""
) -> Kind:
    """hint is "notice" for a notice, "members" for a line about someone coming, going or
    changing their name, or "" for a message."""
    if hint == "members":
        return "members"
    names = {irc_lower(name) for name in settings.bot_names}
    if any(irc_lower(name) in names for name in (sender, place) if name):
        return "bots"  # first, so the names you gave are always where you put them
    who = irc_lower(sender)
    if who in SERVICES or (hint == "notice" and (who in NOTICE_SERVICES or who.endswith("serv"))):
        return "services"
    if hint == "notice" or (sender and source is not None and source.members.is_bot(sender)):
        return "bots"
    return "private" if place and place[:1] not in ("#", "&") else "channel"


def kept_apart(settings: Settings, kind: str) -> bool:
    """Whether a message is only in its own buffer, and nowhere else (/bots on, release 9.48.2)."""
    return settings.bot_buffer and kind in ("services", "bots")
