"""Locking saved passwords on Linux with the desktop's keyring (release 9.52).

Only when "Save server passwords in the desktop's keyring" is ticked on the Privacy
tab. The keyring (GNOME Keyring, KDE Wallet or another Secret Service) holds one
random key, made the first time; the passwords themselves are locked with it here and
saved in settings.json, as on a Mac. So saving settings does not add to the keyring,
and the keyring has one entry: "Simple IRC Client: key for saved passwords".

The keyring is reached through libsecret, which desktops with a keyring have, with
ctypes, so nothing new is installed. The locking uses Python's own HMAC-SHA256: a
keystream from it, then a check that the locked text was not changed."""

import base64
import binascii
import contextlib
import ctypes
import ctypes.util
import hashlib
import hmac
import logging
import os
import secrets
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Protocol

logger = logging.getLogger(__name__)

KEY_SIZE = 32
NONCE_SIZE = 16
TAG_SIZE = 32
LABEL = "Simple IRC Client: key for saved passwords"
SCHEMA_NAME = "org.simpleirc.PasswordKey"
APPLICATION = "SimpleIRC"


# ---- locking with the key: no keyring needed, so tested everywhere ----


def _subkeys(key: bytes) -> tuple[bytes, bytes]:
    """One key for the keystream and another for the check, from the one key."""
    return (
        hmac.new(key, b"SimpleIRC keystream", hashlib.sha256).digest(),
        hmac.new(key, b"SimpleIRC check", hashlib.sha256).digest(),
    )


def _keystream(key: bytes, nonce: bytes, size: int) -> bytes:
    blocks = (size + 31) // 32
    return b"".join(
        hmac.new(key, nonce + count.to_bytes(8, "big"), hashlib.sha256).digest() for count in range(blocks)
    )[:size]


def seal(data: bytes, key: bytes, nonce: bytes | None = None) -> bytes:
    """data locked with key: a fresh random start, the locked bytes, then the check."""
    stream_key, check_key = _subkeys(key)
    start = nonce if nonce is not None else secrets.token_bytes(NONCE_SIZE)
    locked = bytes(a ^ b for a, b in zip(data, _keystream(stream_key, start, len(data)), strict=True))
    check = hmac.new(check_key, start + locked, hashlib.sha256).digest()
    return start + locked + check


def open_sealed(blob: bytes, key: bytes) -> bytes | None:
    """The data seal made, or None if it was changed or locked with another key."""
    if len(blob) < NONCE_SIZE + TAG_SIZE:
        return None
    stream_key, check_key = _subkeys(key)
    start, locked, check = blob[:NONCE_SIZE], blob[NONCE_SIZE:-TAG_SIZE], blob[-TAG_SIZE:]
    if not hmac.compare_digest(check, hmac.new(check_key, start + locked, hashlib.sha256).digest()):
        return None
    return bytes(a ^ b for a, b in zip(locked, _keystream(stream_key, start, len(locked)), strict=True))


# ---- the keyring, through libsecret ----


class _Attribute(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("type", ctypes.c_int)]


class _Schema(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("flags", ctypes.c_int),
        ("attributes", _Attribute * 32),
        ("reserved", ctypes.c_int),
        *((f"reserved{number}", ctypes.c_void_p) for number in range(1, 8)),
    ]


class _Error(ctypes.Structure):
    _fields_ = [("domain", ctypes.c_uint32), ("code", ctypes.c_int), ("message", ctypes.c_char_p)]


class Store(Protocol):
    def lookup(self) -> str | None: ...

    def store(self, value: str) -> None: ...


class Keyring:
    """The key in the desktop's keyring. Raises OSError when there is no keyring."""

    def __init__(self) -> None:
        name = ctypes.util.find_library("secret-1") or "libsecret-1.so.0"
        try:
            self.library = ctypes.CDLL(name)
            self.glib = ctypes.CDLL(ctypes.util.find_library("glib-2.0") or "libglib-2.0.so.0")
        except OSError as error:
            raise OSError("libsecret is not installed, so there is no keyring to use") from error
        self.schema = _Schema(name=SCHEMA_NAME.encode(), flags=0)
        self.schema.attributes[0] = _Attribute(b"application", 0)  # 0: a string
        self.library.secret_password_lookup_sync.restype = ctypes.c_void_p
        self.library.secret_password_store_sync.restype = ctypes.c_int
        self.library.secret_password_free.argtypes = [ctypes.c_void_p]
        self.glib.g_error_free.argtypes = [ctypes.c_void_p]

    def _check(self, error: ctypes.c_void_p) -> None:
        if error.value:
            message = ctypes.cast(error, ctypes.POINTER(_Error)).contents.message or b"no reason given"
            self.glib.g_error_free(error)
            raise OSError("the keyring said: " + message.decode("utf-8", "replace"))

    def lookup(self) -> str | None:
        error = ctypes.c_void_p()
        found = self.library.secret_password_lookup_sync(
            ctypes.byref(self.schema), None, ctypes.byref(error), b"application", APPLICATION.encode(), None
        )
        self._check(error)
        if not found:
            return None
        try:
            return ctypes.string_at(found).decode("utf-8", "replace")
        finally:
            self.library.secret_password_free(found)

    def store(self, value: str) -> None:
        error = ctypes.c_void_p()
        stored = self.library.secret_password_store_sync(
            ctypes.byref(self.schema),
            b"default",  # the keyring unlocked when you sign in
            LABEL.encode(),
            value.encode(),
            None,
            ctypes.byref(error),
            b"application",
            APPLICATION.encode(),
            None,
        )
        self._check(error)
        if not stored:
            raise OSError("the keyring did not keep the key")


def _lock_file() -> Path:
    """Shared by every copy for this user, portable ones too, like the Mac's."""
    config = os.environ.get("XDG_CONFIG_HOME", "")
    base = Path(config) if os.path.isabs(config) else Path.home() / ".config"
    return base / "SimpleIRC" / ".keyring.lock"


_cached: bytes | None = None


def _decode(text: str | None) -> bytes | None:
    if text is None:
        return None
    try:
        key = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        return None
    return key if len(key) == KEY_SIZE else None


@contextlib.contextmanager
def _one_at_a_time() -> Iterator[None]:
    """Two copies saving for the first time at once still make one key."""
    if sys.platform == "win32":
        yield
        return
    import fcntl

    path = _lock_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        yield


def key(
    create: bool,
    keyring: Callable[[], Store] = Keyring,
    one_at_a_time: Callable[[], contextlib.AbstractContextManager[None]] = _one_at_a_time,
) -> bytes | None:
    """The key from the keyring, made and kept there first if create. None if the
    keyring cannot be used, or has no key and create is False."""
    global _cached
    if _cached is not None:
        return _cached
    try:
        ring = keyring()
        found = _decode(ring.lookup())
        if found is None and create:
            with one_at_a_time():
                found = _decode(ring.lookup())
                if found is None:
                    ring.store(base64.b64encode(secrets.token_bytes(KEY_SIZE)).decode("ascii"))
                    found = _decode(ring.lookup())
    except OSError as error:
        logger.warning("The keyring could not be used: %s", error)
        return None
    _cached = found
    return found


def forget() -> None:
    """Ask the keyring again next time (after turning the setting on, and in tests)."""
    global _cached
    _cached = None


def lock(data: bytes) -> bytes | None:
    found = key(create=True)
    return None if found is None else seal(data, found)


def unlock(blob: bytes) -> bytes | None:
    found = key(create=False)
    return None if found is None else open_sealed(blob, found)
