# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Saying what a link is (release 3.42).

If you chose it (Privacy tab, off at first), when someone posts a web address
in a channel or a private message, the program asks that site for the page,
reads only its title, and says it: "Link: Python 3.15 released". Asking
contacts the site, which then learns your computer's address, so it is off
until you tick it.

Only the first address in a message is looked up, only http and https, and
only a web page (HTML). It reads at most MAX_BYTES of the page, waits at most
TIMEOUT seconds, and says nothing if anything goes wrong. It is done away from
the window, so nothing waits for it.

Release 9.1 made it safer. A server reached through a proxy or Tor gets no titles, as
fetching one would show your real address. Only public internet addresses are visited,
never your own computer or a device on your home network, checked on the address actually
connected to, so a redirect or a name that changes cannot get round it. At most
MAX_REDIRECTS redirects, only to http and https; the whole fetch stops after DEADLINE
seconds; and at most MAX_AT_ONCE are fetched at a time, the rest left out."""

from __future__ import annotations

import codecs
import contextlib
import html
import http.client
import ipaddress
import re
import socket
import ssl
import string
import threading
import time
import urllib.parse
import urllib.request
from typing import TYPE_CHECKING, Any

from simple_irc import app_info
from simple_irc.network import proxy
from simple_irc.network.tls import client_context

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection

TIMEOUT = 6  # seconds for each step
DEADLINE = 8  # seconds for the whole fetch (release 9.1)
MAX_REDIRECTS = 3
MAX_AT_ONCE = 2  # fetches at a time; more links are left out
PROXY_NOTE = (
    "Link titles are not fetched on this server, because it goes through a proxy "
    "and fetching would show your real address."
)
BUSY = threading.BoundedSemaphore(MAX_AT_ONCE)
_sockets = threading.local()  # the connections of this thread's fetch, cut at DEADLINE (9.3)
MAX_BYTES = 256 * 1024
MAX_TITLE = 150  # characters said
MAX_RAW_TITLE = 4000  # characters of a title looked at before it is tidied
# Release 9.43.1: the start and the end are looked for one after the other, and the start
# never runs past the next <. As one pattern, a page made of nothing but <title> took half
# a minute to search, and the whole program waited for it.
TITLE_START = re.compile(r"<title[^<>]{0,1000}>", re.IGNORECASE)
TITLE_END = re.compile(r"</title[\s>]", re.IGNORECASE)


# Encodings no web page uses, and which take long to read when a page is made for it (9.43.1).
SLOW_ENCODINGS = {"idna", "punycode"}


# <meta charset="windows-1251">, or the older way with content="text/html; charset=...".
META_CHARSET = re.compile(rb"<meta[^>]{1,500}?charset\s*=\s*[\"']?\s*([\w.:-]{1,40})", re.IGNORECASE)
META_WITHIN = 1024  # bytes: browsers look no further than this either
MARKS = ((codecs.BOM_UTF8, "utf-8"), (codecs.BOM_UTF16_LE, "utf-16"), (codecs.BOM_UTF16_BE, "utf-16"))


def page_charset(data: bytes, named: str | None) -> str:
    """A page's encoding: from the mark it starts with, or what the site said, or what the
    page says inside itself, else UTF-8 (release 9.73: before, only what the site said)."""
    for mark, charset in MARKS:
        if data.startswith(mark):
            return charset
    if named:
        return named
    found = META_CHARSET.search(data[:META_WITHIN])
    charset = found[1].decode("ascii", errors="replace").lower() if found else "utf-8"
    return "utf-8" if charset.startswith("utf-16") else charset  # or it could not have been read


def plain_address(url: str) -> str:
    """A web address as it is asked for, in plain letters: /schön becomes /sch%C3%B6n
    (release 9.73: before, such a link got no title). Raises ValueError if it cannot be."""
    if url.isascii():
        return url
    parts = urllib.parse.urlsplit(url)
    host = parts.netloc
    if not host.isascii():
        name, colon, port = host.partition(":")
        host = name.encode("idna").decode("ascii") + colon + port
    path, query = (urllib.parse.quote(each, safe=string.punctuation) for each in (parts.path, parts.query))
    return urllib.parse.urlunsplit((parts.scheme, host, path, query, ""))


def page_text(data: bytes, charset: str) -> str:
    """A page's text, in the encoding the site named if it is a usable one, else UTF-8."""
    try:
        if codecs.lookup(charset).name not in SLOW_ENCODINGS:
            return data.decode(charset, errors="replace")
    except (LookupError, ValueError):
        pass
    return data.decode("utf-8", errors="replace")


def title_in(page: str) -> str:
    """The page's title, tidied, or "" if it has none."""
    start = TITLE_START.search(page)
    end = TITLE_END.search(page, start.end()) if start is not None else None
    if start is None or end is None:
        return ""
    raw = page[start.end() : min(end.start(), start.end() + MAX_RAW_TITLE)]
    title = " ".join(html.unescape(raw).split())
    return title if len(title) <= MAX_TITLE else title[: MAX_TITLE - 3].rstrip() + "..."


def public(address: str) -> bool:
    """Whether an address is on the public internet: not your own computer, your home or
    office network, a shared provider network (100.64.0.0/10) or anything special."""
    try:
        ip = ipaddress.ip_address(address.split("%")[0])
    except ValueError:
        return False
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return ip.is_global and not ip.is_multicast


def time_left() -> float:
    """Seconds the next step of this thread's fetch may take. Raises TimeoutError if none."""
    stop = getattr(_sockets, "stop", None)
    if stop is None:
        return TIMEOUT
    left = stop - time.monotonic()
    if left <= 0:
        raise TimeoutError("too slow")
    return min(TIMEOUT, left)


# On Windows, cutting a connection does not wake a read that is waiting on it. So each read
# waits no longer than the time the whole fetch has left (release 9.73).
class TimedSocket(socket.socket):
    def recv_into(self, *args: Any, **kwargs: Any) -> int:
        self.settimeout(time_left())
        return super().recv_into(*args, **kwargs)


class TimedSSLSocket(ssl.SSLSocket):
    def recv_into(self, *args: Any, **kwargs: Any) -> int:
        self.settimeout(time_left())
        return super().recv_into(*args, **kwargs)


def checked_connection(address: tuple[str, int], timeout: Any = None, *args: Any) -> socket.socket:
    """Connect as http.client does, then refuse unless the far end is a public address.
    Nothing is sent before this check."""
    sock = socket.create_connection(address, time_left(), *args)
    try:
        far = sock.getpeername()[0]
    except OSError:
        far = ""
    if not public(far):
        sock.close()
        raise OSError("not a public address")
    opened = getattr(_sockets, "open", None)
    if opened is None:
        return sock
    # A second handle on the same connection, as https takes the first one over, and
    # closing that did nothing (release 9.73: https links could take 25 seconds).
    opened.append(sock.dup())
    timed = TimedSocket(sock.family, sock.type, sock.proto, fileno=sock.detach())
    timed.settimeout(time_left())  # for https, this is for its whole greeting
    return timed


def cut(opened: list[socket.socket]) -> None:
    """Time is up: end a fetch's connections, so a read that is waiting, even for the
    site's first reply, stops at once (release 9.3)."""
    for sock in list(opened):
        with contextlib.suppress(OSError):
            sock.shutdown(socket.SHUT_RDWR)


class CheckedHTTP(http.client.HTTPConnection):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # http.client sets its own on each connection, so it is replaced here, after that
        # (release 9.3: in 9.1 it was set on the class, and so never used).
        self._create_connection = checked_connection


class CheckedHTTPS(http.client.HTTPSConnection):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._create_connection = checked_connection


class CheckedHTTPHandler(urllib.request.HTTPHandler):
    def http_open(self, req: urllib.request.Request) -> Any:
        return self.do_open(CheckedHTTP, req)


class CheckedHTTPSHandler(urllib.request.HTTPSHandler):
    def https_open(self, req: urllib.request.Request) -> Any:
        context = client_context()
        context.sslsocket_class = TimedSSLSocket
        return self.do_open(CheckedHTTPS, req, context=context)


class FewRedirects(urllib.request.HTTPRedirectHandler):
    max_redirections = MAX_REDIRECTS

    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> Any:
        if not newurl.lower().startswith(("http://", "https://")):
            raise ValueError("a redirect to something other than a web page")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def opener() -> urllib.request.OpenerDirector:
    """Fetching that checks every address, with no proxy from the system's settings."""
    return urllib.request.build_opener(
        urllib.request.ProxyHandler({}), CheckedHTTPHandler(), CheckedHTTPSHandler(), FewRedirects()
    )


def fetch_title(url: str) -> str:
    """Ask the site for the page at url, and return its title. Raises OSError or
    ValueError if it cannot be had."""
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("not a web address")
    request = urllib.request.Request(
        plain_address(url), headers={"User-Agent": f"SimpleIRC/{app_info.VERSION}", "Accept": "text/html"}
    )
    opened: list[socket.socket] = []
    _sockets.open = opened
    _sockets.stop = time.monotonic() + DEADLINE
    timer = threading.Timer(DEADLINE, cut, args=(opened,))
    timer.daemon = True
    timer.start()
    try:
        return read_title(request)
    except (OSError, ValueError, http.client.HTTPException):
        raise
    except Exception as error:  # a connection cut part way can fail in odd ways
        raise OSError("the fetch was stopped") from error
    finally:
        timer.cancel()
        _sockets.open = _sockets.stop = None
        for sock in opened:
            sock.close()


def read_title(request: urllib.request.Request) -> str:
    """The fetching itself, for fetch_title, which stops it at DEADLINE."""
    stop = time.monotonic() + DEADLINE
    with opener().open(request, timeout=TIMEOUT) as answer:
        kind = answer.headers.get_content_type()
        if kind not in ("text/html", "application/xhtml+xml"):
            raise ValueError("not a web page")
        data = b""
        # read1 returns what has arrived, so a site sending a byte at a time cannot
        # hold one read open past the deadline, as read would.
        read = getattr(answer, "read1", answer.read)
        while len(data) < MAX_BYTES:
            if time.monotonic() > stop:
                raise OSError("too slow")
            part = read(min(16384, MAX_BYTES - len(data)))
            if not part:
                break
            data += part
        charset = page_charset(data, answer.headers.get_content_charset())
    return title_in(page_text(data, charset))


def through_proxy(conn: ServerConnection) -> bool:
    try:
        return proxy.parse_proxy(conn.profile.proxy) is not None
    except proxy.ProxyError:
        return True


def say_title(conn: ServerConnection, url: str, place: str | None) -> None:
    """Look up url's title away from the window, then say it there."""
    if through_proxy(conn):  # release 9.1
        if not conn.titles_proxy_said:
            conn.titles_proxy_said = True
            conn.add_message(PROXY_NOTE, speak=False)
        return
    if not BUSY.acquire(blocking=False):
        return  # two are being fetched already: this one is left out

    def work() -> None:
        try:
            title = fetch_title(url)
        except (OSError, ValueError, http.client.HTTPException):
            return
        finally:
            BUSY.release()
        if title:
            conn.add_message(f"Link: {title}", speak=True, skippable=True, place=place)

    try:
        threading.Thread(target=work, name="link title", daemon=True).start()
    except RuntimeError:
        BUSY.release()
