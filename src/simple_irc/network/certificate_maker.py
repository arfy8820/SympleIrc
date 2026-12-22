# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Making your own certificate, for signing in without a password (release 9.36).

/makecertificate makes one file holding a new certificate and its private key, in
PEM form, the kind client_certificate.py uses, and sets the server you are on to
use it. Then, connected and signed in with your password once, /msg NickServ CERT
ADD tells your account about it, and after that you are signed in by the
certificate alone, with no password saved anywhere.

It is made with the cryptography package (release 9.68; before, in plain Python): a
2048-bit RSA key and a certificate signed with it (SHA-256), valid for ten years.
Servers only look at its fingerprint, so it needs no authority's signature. The file is
saved in the certificates folder of your settings folder; like a password, it should not
be given to anyone."""

from __future__ import annotations

import os
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from simple_irc.settings.paths import data_folder

KEY_BITS = 2048
PUBLIC_EXPONENT = 65537
YEARS = 10


def certificates_folder() -> Path:
    return data_folder() / "certificates"


def new_key(bits: int = KEY_BITS) -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=PUBLIC_EXPONENT, key_size=bits)


def make_certificate(
    common_name: str, key: rsa.RSAPrivateKey | None = None, now: datetime | None = None
) -> str:
    """A new self-signed certificate and its private key, as one PEM text."""
    key = key or new_key()
    now = (now or datetime.now(UTC)).replace(microsecond=0)
    try:
        until = now.replace(year=now.year + YEARS)
    except ValueError:  # made on 29 February (release 9.47.1)
        until = now.replace(year=now.year + YEARS, day=28)
    # A name must be 1 to 64 letters; a very long nick is cut short.
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, common_name[:64] or "SimpleIRC")])
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(until)
        .sign(key, hashes.SHA256())
    )
    # The same two blocks as before, so certificates made before still match (release 9.68).
    private = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.TraditionalOpenSSL,
        serialization.NoEncryption(),
    )
    return certificate.public_bytes(serialization.Encoding.PEM).decode("ascii") + private.decode("ascii")


def file_name(server: str, nick: str, number: int = 1) -> str:
    """A safe file name, such as Libera-Lisa.pem, or Libera-Lisa-2.pem for number 2."""
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{server}-{nick}").strip("._-") or "certificate"
    # The number goes on after the name is cut short, or it could be cut off (release 9.47.1).
    return cleaned[:60] + (f"-{number}" if number > 1 else "") + ".pem"


def save_new(server: str, nick: str, folder: Path | None = None) -> Path:
    """Make a certificate for nick on server and save it, never over an existing file.
    Raises OSError if it cannot be saved."""
    folder = folder or certificates_folder()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / file_name(server, nick)
    number = 2
    while path.exists():
        path = folder / file_name(server, nick, number)
        number += 1
    text = make_certificate(nick or "SimpleIRC")
    # Only you may read it: it holds the private key (release 9.47.1; Windows keeps your
    # settings folder to you already).
    handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with open(handle, "w", encoding="ascii", newline="\n") as file:
        file.write(text)
    return path
