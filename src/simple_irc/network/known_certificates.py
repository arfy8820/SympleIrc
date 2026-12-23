# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Servers whose own certificate you accept (release 3.2).

Most servers have a certificate that an authority your computer trusts vouches
for, and those are checked as always. Some small servers make their own
certificate, so nobody vouches for it, and the program refuses them.

With "Accept this server's own certificate" ticked for a server, such a
certificate is accepted the first time, and its fingerprint remembered here.
After that, the server must show the same certificate every time: if it ever
shows a different one, the program refuses to connect and says so, as someone
may be pretending to be the server. /forgetcertificate forgets it, for when the
server's owner tells you they really changed it.

If the file cannot be read, or has a damaged line, the program refuses to connect to
a server that is not found in it, rather than take its certificate as a new one
(release 9.47.1). /forgetcertificate then puts the file right.

The file is known_certificates.txt in the program's settings folder, one line
for each server: its address and port, then the fingerprint."""

from __future__ import annotations

import hashlib
import logging
import re
import threading
from pathlib import Path

from simple_irc.settings.paths import data_folder, write_safely

log = logging.getLogger(__name__)

FILE_NAME = "known_certificates.txt"
MAX_SERVERS = 1000
FINGERPRINT = re.compile(r"[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){31}")
lock = threading.Lock()


def fingerprint(der: bytes) -> str:
    """The SHA-256 fingerprint of a certificate, as AB:CD:... ."""
    digest = hashlib.sha256(der).hexdigest().upper()
    return ":".join(digest[i : i + 2] for i in range(0, len(digest), 2))


def key(host: str, port: int) -> str:
    return f"{host.strip().lower()}:{port}"


def path() -> Path:
    return data_folder() / FILE_NAME


def read() -> tuple[dict[str, str], bool]:
    """The certificates remembered, and whether every line of the file could be used.
    No file yet is fine. Raises OSError if there is one and it cannot be read."""
    try:
        lines = path().read_bytes().decode("utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return {}, True
    known: dict[str, str] = {}
    whole = True
    for line in lines:
        words = line.split()
        if len(words) == 2 and "\ufffd" not in line and FINGERPRINT.fullmatch(words[1]):
            known[words[0].lower()] = words[1].upper()
        elif words:
            whole = False
    return known, whole


def load() -> dict[str, str]:
    """The certificates remembered, as far as they can be read. Only to look at: check
    does not trust a server on the strength of it."""
    try:
        return read()[0]
    except OSError:
        return {}


def save(known: dict[str, str]) -> bool:
    if len(known) > MAX_SERVERS:
        return False
    text = "".join(f"{place} {print_}\n" for place, print_ in known.items())
    try:
        write_safely(path(), text)
    except OSError as error:
        log.warning("Could not save the known certificates: %s", error)
        return False
    return True


def check(host: str, port: int, der: bytes) -> tuple[str, str]:
    """Compare a server's certificate with the one remembered for it.
    Returns ("new", fingerprint) the first time, when it is remembered now;
    ("same", fingerprint) when it matches; ("changed", the remembered one) when not;
    ("unsaved", fingerprint) the first time, if it could not be remembered; and
    ("unreadable", "") if what was remembered cannot be known."""
    seen = fingerprint(der)
    with lock:
        try:
            known, whole = read()
        except OSError as error:
            log.warning("Could not read the known certificates: %s", error)
            return "unreadable", ""
        remembered = known.get(key(host, port))
        if remembered is None:
            if not whole:
                return "unreadable", ""  # the damaged line may be this server's
            known[key(host, port)] = seen
            return ("new" if save(known) else "unsaved"), seen
    return ("same", seen) if remembered == seen else ("changed", remembered)


def forget(host: str, port: int) -> bool:
    """Forget the certificate remembered for a server, and any damaged lines. False if
    there was nothing to forget. Raises OSError if the file cannot be read or saved."""
    with lock:
        known, whole = read()
        if known.pop(key(host, port), None) is None and whole:
            return False
        if not save(known):
            raise OSError("the file of remembered certificates could not be saved")
    return True
