# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Connecting to a server through a proxy, such as Tor, if you set one for it
in its settings. The proxy box takes one of:
    tor                       Tor running on this computer (port 9050)
    socks5://host:port        a SOCKS5 proxy (Tor Browser's is socks5://127.0.0.1:9150)
    http://host:port          a web proxy that allows CONNECT
    host:port                 the same as socks5://host:port

The server's name is always handed to the proxy, never looked up on this
computer, so the lookup does not leak around Tor. The secure connection to the
server is made through the proxy afterwards (server_connection.open_stream), so
the proxy cannot read what is sent. Proxies that need a login are not supported,
so no proxy password is ever saved.

Talking to the proxy itself is done by the python-socks package (release 9.70; before,
by our own code). This file reads the proxy box, opens the connection python-socks
talks over, and says in plain words what went wrong."""

from __future__ import annotations

import asyncio
import ipaddress
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from python_socks import ProxyError as RefusedError
from python_socks import ProxyType
from python_socks.async_.asyncio.v2 import Proxy as SocksClient

TOR_PORT = 9050


class ProxyError(Exception):
    """The proxy could not be used. The message says why, in plain words."""


@dataclass(frozen=True)
class Proxy:
    kind: str  # "socks5" or "http"
    host: str
    port: int
    tor: bool = False  # typed as "tor", so a failure can suggest checking Tor is running

    def __str__(self) -> str:
        if self.tor:
            return "Tor"
        name = "SOCKS proxy" if self.kind == "socks5" else "web proxy"
        return f"the {name} at {self.host} port {self.port}"


SCHEMES = {"socks5": "socks5", "socks5h": "socks5", "socks": "socks5", "http": "http"}
EXAMPLE = "tor, socks5://127.0.0.1:9050 or http://proxy.example.com:8080"


def parse_proxy(text: str) -> Proxy | None:
    """What was typed in a server's proxy box. None when it is blank (no proxy).
    Raises ProxyError, saying what is wrong, when it cannot be used."""
    text = text.strip()
    if not text:
        return None
    if text.lower() == "tor":
        return Proxy("socks5", "127.0.0.1", TOR_PORT, tor=True)
    if "://" not in text:
        text = "socks5://" + text
    try:
        parts = urlsplit(text)
        port = parts.port
    except ValueError:
        raise ProxyError(
            f"The proxy is not written in a way the program understands. Use {EXAMPLE}."
        ) from None
    kind = SCHEMES.get(parts.scheme.lower())
    if kind is None:
        raise ProxyError(f"Only SOCKS5 and web (http) proxies are supported. Use {EXAMPLE}.")
    if parts.username is not None or parts.password is not None:
        raise ProxyError("Proxies that need a login name or password are not supported.")
    if not parts.hostname or parts.path not in ("", "/") or parts.query or parts.fragment:
        raise ProxyError(f"The proxy is not written in a way the program understands. Use {EXAMPLE}.")
    if port is None:
        raise ProxyError("Put the proxy's port at the end, for example socks5://127.0.0.1:9050.")
    return Proxy(kind, parts.hostname, port)


def check(text: str) -> str | None:
    """None if text is a usable proxy (or blank), or what is wrong with it."""
    try:
        parse_proxy(text)
    except ProxyError as error:
        return str(error)
    return None


# What a SOCKS5 proxy's reply codes mean. 0xF0 and up are Tor's own.
SOCKS_REPLIES = {
    1: "it failed",
    2: "it is not allowed to connect there",
    3: "the network cannot be reached",
    4: "the server cannot be reached",
    5: "the server refused the connection",
    6: "the server took too long to answer",
    7: "it does not support connecting",
    8: "it does not support that kind of address",
    0xF0: "the onion service could not be found",
    0xF1: "the onion service address is not valid",
    0xF2: "the onion service could not be reached",
    0xF3: "the onion service did not answer",
    0xF4: "the onion service address is not valid",
    0xF5: "the onion service needs a login, which is not supported",
    0xF6: "the onion service address is not valid",
    0xF7: "the onion service took too long to answer",
}


NOT_UNDERSTOOD = "it gave an answer the program does not understand"


def address_for_proxy(host: str) -> str:
    """The server's address as the proxy is given it. A name stays a name, for the
    proxy to look up; one with letters such as \u00e9 is written the way DNS has it."""
    try:
        return str(ipaddress.ip_address(host.strip("[]")))
    except ValueError:
        pass
    try:
        name = host.encode("idna")
    except UnicodeError:
        raise ProxyError("the server address is not valid") from None
    if len(name) > 255:
        raise ProxyError("the server address is too long for the proxy")
    return name.decode("ascii")


class ProxyStream:
    """The connection to the proxy, as python-socks reads and writes it. It keeps the
    last answer, for why_refused. A web proxy's answer is always read to its end:
    python-socks takes whatever has arrived, and the rest of an answer that comes in
    two pieces would be taken for the server's."""

    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self.reader = reader
        self.writer = writer
        self.answer = b""

    async def write(self, data: bytes) -> None:
        self.writer.write(data)
        await self.writer.drain()

    async def read(self, max_bytes: int = 0) -> bytes:
        """A web proxy's whole answer. Only web proxies are read this way."""
        try:
            self.answer = await self.reader.readuntil(b"\r\n\r\n")
        except asyncio.LimitOverrunError:
            raise ProxyError(NOT_UNDERSTOOD) from None
        if not self.answer.startswith(b"HTTP/"):
            raise ProxyError("it is not a web proxy")
        return self.answer

    async def read_exactly(self, n: int) -> bytes:
        self.answer = await self.reader.readexactly(n)
        return self.answer

    async def close(self) -> None:
        self.writer.close()


class ProxyConnector:
    """Opens the connection to the proxy, for python-socks to talk over."""

    def __init__(self, proxy: Proxy, limit: int) -> None:
        self.proxy = proxy
        self.limit = limit
        self.stream: ProxyStream | None = None

    async def connect(self, dest_host: str, dest_port: int, **_: Any) -> ProxyStream:
        self.stream = ProxyStream(*await asyncio.open_connection(dest_host, dest_port, limit=self.limit))
        return self.stream


def why_refused(proxy: Proxy, error: RefusedError, answer: bytes) -> str:
    """Why the proxy could not do it, from its last answer. python-socks does not know
    Tor's own reply codes, and its words are not written to be heard."""
    if proxy.kind == "http":
        if error.error_code is None:
            return NOT_UNDERSTOOD
        said = str(error).encode("utf-8", "surrogateescape").decode("utf-8", "replace")
        return f"it refused, saying {said}".rstrip()
    if len(answer) == 2:  # the answer to which way of signing in to use
        return "it is not a SOCKS5 proxy" if answer[0] != 5 else "it needs a login, which is not supported"
    if len(answer) == 3 and answer[0] == 5 and answer[1] != 0:
        return SOCKS_REPLIES.get(answer[1], f"it refused (code {answer[1]})")
    return NOT_UNDERSTOOD


async def open_through(
    proxy: Proxy, host: str, port: int, limit: int
) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
    """A plain connection to host and port, made through proxy. The caller makes it
    secure. Raises ProxyError with the reason if the proxy cannot do it."""
    connector = ProxyConnector(proxy, limit)
    client = SocksClient(
        ProxyType.SOCKS5 if proxy.kind == "socks5" else ProxyType.HTTP,
        proxy.host,
        proxy.port,
        rdns=True,  # the proxy looks up the server's name, never this computer
        forward=connector,  # pyright: ignore[reportArgumentType]
    )
    try:
        await client.connect(address_for_proxy(host), port)
    except (ProxyError, RefusedError, asyncio.IncompleteReadError, OSError, ValueError) as error:
        stream = connector.stream
        if stream is None and isinstance(error, OSError):
            check = "that Tor is running" if proxy.tor else "the proxy in this server's settings"
            raise ProxyError(f"{proxy} did not answer ({error.strerror or error}). Check {check}.") from None
        if isinstance(error, (asyncio.IncompleteReadError, ConnectionError)):
            raise ProxyError(f"{proxy} closed the connection without connecting to {host}.") from None
        if isinstance(error, OSError):
            raise
        if isinstance(error, RefusedError):
            why = why_refused(proxy, error, stream.answer if stream else b"")
        else:
            why = str(error) if isinstance(error, ProxyError) else NOT_UNDERSTOOD
        raise ProxyError(f"{proxy} could not connect to {host}: {why}.") from None
    assert connector.stream is not None  # it connected
    return connector.stream.reader, connector.stream.writer
