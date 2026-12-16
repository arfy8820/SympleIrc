"""Making your own certificate, for signing in without a password (release 9.36).

/makecertificate makes one file holding a new certificate and its private key, in
PEM form, the kind client_certificate.py uses, and sets the server you are on to
use it. Then, connected and signed in with your password once, /msg NickServ CERT
ADD tells your account about it, and after that you are signed in by the
certificate alone, with no password saved anywhere.

It is made here, in plain Python, so nothing needs installing: a 2048-bit RSA key
from Python's secure random numbers, and a certificate signed with it (SHA-256),
valid for ten years. Servers only look at its fingerprint, so it needs no
authority's signature. The file is saved in the certificates folder of your
settings folder; like a password, it should not be given to anyone."""

from __future__ import annotations

import base64
import hashlib
import os
import re
import secrets
from datetime import UTC, datetime, timedelta
from pathlib import Path

from simple_irc.settings.paths import data_folder

KEY_BITS = 2048
PUBLIC_EXPONENT = 65537
YEARS = 10
_SMALL_PRIMES = [p for p in range(3, 2000) if all(p % d for d in range(2, int(p**0.5) + 1))]

# Object identifiers, already in DER form.
_RSA_ENCRYPTION = bytes.fromhex("06092a864886f70d010101")  # 1.2.840.113549.1.1.1
_SHA256_WITH_RSA = bytes.fromhex("06092a864886f70d01010b")  # 1.2.840.113549.1.1.11
_COMMON_NAME = bytes.fromhex("0603550403")  # 2.5.4.3
_NULL = bytes.fromhex("0500")
# The DigestInfo for SHA-256 that comes before the hash in a PKCS #1 v1.5 signature.
_SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def certificates_folder() -> Path:
    return data_folder() / "certificates"


# ---- the key ---------------------------------------------------------------------


def probably_prime(n: int, rounds: int = 40) -> bool:
    """Miller-Rabin, with random bases from the secure random numbers."""
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rounds):
        x = pow(secrets.randbelow(n - 3) + 2, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def new_prime(bits: int) -> int:
    while True:
        # The top two bits set, so the two primes multiply to exactly twice the bits; odd.
        candidate = secrets.randbits(bits) | (3 << (bits - 2)) | 1
        if (candidate - 1) % PUBLIC_EXPONENT and probably_prime(candidate):
            return candidate


class RsaKey:
    def __init__(self, bits: int = KEY_BITS) -> None:
        e = PUBLIC_EXPONENT
        while True:
            p, q = new_prime(bits // 2), new_prime(bits // 2)
            if p != q and (p * q).bit_length() == bits:
                break
        if p < q:
            p, q = q, p
        self.n, self.e = p * q, e
        self.d = pow(e, -1, (p - 1) * (q - 1))
        self.p, self.q = p, q
        self.dp, self.dq, self.qinv = self.d % (p - 1), self.d % (q - 1), pow(q, -1, p)

    def sign(self, data: bytes) -> bytes:
        """A PKCS #1 v1.5 signature of data, with SHA-256."""
        size = (self.n.bit_length() + 7) // 8
        digest = _SHA256_PREFIX + hashlib.sha256(data).digest()
        block = b"\x00\x01" + b"\xff" * (size - len(digest) - 3) + b"\x00" + digest
        m = int.from_bytes(block, "big")
        # The Chinese remainder theorem: the same answer as pow(m, d, n), faster.
        s1, s2 = pow(m, self.dp, self.p), pow(m, self.dq, self.q)
        s = s2 + self.q * ((self.qinv * (s1 - s2)) % self.p)
        return s.to_bytes(size, "big")

    def private_der(self) -> bytes:
        """The key as PKCS #1 RSAPrivateKey."""
        numbers = (0, self.n, self.e, self.d, self.p, self.q, self.dp, self.dq, self.qinv)
        return sequence(*(integer(x) for x in numbers))

    def public_info(self) -> bytes:
        """SubjectPublicKeyInfo."""
        algorithm = sequence(_RSA_ENCRYPTION, _NULL)
        return sequence(algorithm, bit_string(sequence(integer(self.n), integer(self.e))))


# ---- DER, the bytes a certificate is made of ---------------------------------------


def tagged(tag: int, body: bytes) -> bytes:
    size = len(body)
    if size < 0x80:
        length = bytes([size])
    else:
        raw = size.to_bytes((size.bit_length() + 7) // 8, "big")
        length = bytes([0x80 | len(raw)]) + raw
    return bytes([tag]) + length + body


def sequence(*parts: bytes) -> bytes:
    return tagged(0x30, b"".join(parts))


def integer(value: int) -> bytes:
    raw = value.to_bytes(value.bit_length() // 8 + 1, "big")  # a leading 0 keeps it positive
    while len(raw) > 1 and raw[0] == 0 and raw[1] < 0x80:
        raw = raw[1:]
    return tagged(0x02, raw)


def bit_string(body: bytes) -> bytes:
    return tagged(0x03, b"\x00" + body)


def utf8(text: str) -> bytes:
    return tagged(0x0C, text.encode("utf-8"))


def when(moment: datetime) -> bytes:
    """UTCTime up to 2049, GeneralizedTime after, as certificates must."""
    if moment.year < 2050:
        return tagged(0x17, moment.strftime("%y%m%d%H%M%SZ").encode("ascii"))
    return tagged(0x18, moment.strftime("%Y%m%d%H%M%SZ").encode("ascii"))


def name(common_name: str) -> bytes:
    return sequence(tagged(0x31, sequence(_COMMON_NAME, utf8(common_name))))


def pem(kind: str, der: bytes) -> str:
    text = base64.b64encode(der).decode("ascii")
    lines = [text[i : i + 64] for i in range(0, len(text), 64)]
    return f"-----BEGIN {kind}-----\n" + "\n".join(lines) + f"\n-----END {kind}-----\n"


# ---- the certificate ----------------------------------------------------------------


def make_certificate(common_name: str, key: RsaKey | None = None, now: datetime | None = None) -> str:
    """A new self-signed certificate and its private key, as one PEM text."""
    key = key or RsaKey()
    now = (now or datetime.now(UTC)).replace(microsecond=0)
    algorithm = sequence(_SHA256_WITH_RSA, _NULL)
    serial = secrets.randbits(127) | 1  # positive, never 0, under 20 bytes
    try:
        until = now.replace(year=now.year + YEARS)
    except ValueError:  # made on 29 February (release 9.47.1)
        until = now.replace(year=now.year + YEARS, day=28)
    tbs = sequence(
        tagged(0xA0, integer(2)),  # version 3
        integer(serial),
        algorithm,
        name(common_name),
        sequence(when(now - timedelta(days=1)), when(until)),
        name(common_name),
        key.public_info(),
    )
    certificate = sequence(tbs, algorithm, bit_string(key.sign(tbs)))
    return pem("CERTIFICATE", certificate) + pem("RSA PRIVATE KEY", key.private_der())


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
