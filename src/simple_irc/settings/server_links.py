# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""IRC links, such as ircs://irc.libera.chat:6697/#python (release 9.46.2).

make_link writes one for a friend; read_link reads one somebody sent. A link holds
only an address, a port and channels. Anything else a link can carry, such as a
name, a password or a channel's password, is never written, and is not used when
read. Nothing here connects or saves anything: share_server.py does that, and
only once you press OK."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from urllib.parse import quote, unquote

SECURE_PORT = 6697
# The usual ports for IRC that is not secure. This program always connects securely,
# so a link to one of these is read as the usual secure port.
PLAIN_PORTS = range(6660, 6670)
MAX_TEXT = 20_000  # how much of the clipboard is searched for a link
MAX_LINK = 1000
MAX_CHANNELS = 10
MAX_CHANNEL = 100
CHANNEL_MARKS = "#&+!"
LINK = re.compile(r"(?<![\w.+-])(ircs?)://([^\s<>\"]+)", re.IGNORECASE)
HOST = re.compile(r"(?=.{1,253}$)[a-z0-9]([a-z0-9_-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9_-]*[a-z0-9])?)*", re.I)
# Words after a comma that say what the name before them is, or that it needs a password.
PERSON = {"isnick", "isuser"}
EXTRAS = PERSON | {"needkey", "needpass", "isserver", "isnetwork", "ischannel"}


@dataclass(frozen=True)
class ServerLink:
    server: str
    port: int = SECURE_PORT
    channels: tuple[str, ...] = ()
    port_changed: bool = False  # the link's own port was not a secure one

    def place(self) -> str:
        """Where it goes, in words."""
        words = f"{self.server}, port {self.port}"
        if self.channels:
            words += ", and " + ("channel " if len(self.channels) == 1 else "channels ")
            words += ", ".join(self.channels)
        return words


def good_channel(name: str) -> bool:
    return (
        1 < len(name) <= MAX_CHANNEL
        and name[0] in CHANNEL_MARKS
        and name.isprintable()
        and not any(c.isspace() or c == "," for c in name)
    )


def make_link(server: str, port: int, channel: str = "") -> str:
    """A link to a server, and one of its channels if given."""
    host = f"[{server}]" if ":" in server else server
    link = f"ircs://{host}:{port}/"
    return link + quote(channel, safe="#&+!") if good_channel(channel) else link


def split_address(text: str) -> tuple[str, int | None] | None:
    """irc.x.net:6697 as its address and port (None for no port), or None if it is neither."""
    if text.startswith("["):
        host, closed, rest = text[1:].partition("]")
        try:
            ipaddress.IPv6Address(host)
        except ValueError:
            return None
        if "%" in host:  # only means something on one computer, and can hide other characters
            return None
        if not closed or (rest and not rest.startswith(":")):
            return None
        port = rest[1:]
    else:
        host, _, port = text.partition(":")
        if not HOST.fullmatch(host):
            return None
    port = port.removeprefix("+")  # some programs mark a secure port with a plus
    if not port:
        return host, None
    if not (port.isascii() and port.isdigit() and len(port) <= 5 and 1 <= int(port) <= 65535):
        return None
    return host, int(port)


def read_channels(path: str) -> tuple[str, ...]:
    """The channels in the part of a link after the address. Passwords are left out."""
    words = [unquote(word) for word in path.partition("?")[0].split(",")]
    if any(word.lower() in PERSON for word in words[1:]):
        return ()  # a link to talk to a person, not to a channel
    found: list[str] = []
    for word in words:
        if not word or word.lower() in EXTRAS:
            continue
        name = word if word[0] in CHANNEL_MARKS else "#" + word
        if good_channel(name) and name.lower() not in [n.lower() for n in found]:
            found.append(name)
    return tuple(found[:MAX_CHANNELS])


def read_address(text: str) -> ServerLink | None:
    """An address typed on its own, such as irc.libera.chat or irc.libera.chat:6697."""
    address = split_address(text.strip())
    if address is None or not ("." in address[0] or ":" in address[0]):
        return None
    return from_parts(address, "")


def from_parts(address: tuple[str, int | None], path: str) -> ServerLink:
    host, port = address
    changed = port in PLAIN_PORTS
    return ServerLink(host, SECURE_PORT if port is None or changed else port, read_channels(path), changed)


def read_link(text: str) -> ServerLink | None:
    """The first IRC link in some text that can be used, or None. The text can have other
    words around the link, such as a whole message you copied."""
    for found in LINK.finditer(text[:MAX_TEXT]):
        rest = found[2].rstrip(".,;:!?)'*`")
        if len(rest) > MAX_LINK:
            continue
        where, _, path = rest.partition("/")
        address = split_address(where)  # a name or password before an @ is refused here
        if address is not None:
            return from_parts(address, path)
    return None
