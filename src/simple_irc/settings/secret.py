# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Locking saved passwords, so they are not plain text in settings.json.

Windows uses Data Protection. macOS uses a private key in the login Keychain.
Both tie the saved secrets to your account on this computer. On Linux (release
9.52), only with "Save server passwords using the desktop's keyring" ticked, a key
kept in the desktop's keyring does it (linux_keyring.py)."""

import base64
import binascii
import ctypes
import logging
import sys

logger = logging.getLogger(__name__)

WINDOWS_PREFIX = "dpapi:"
MAC_PREFIX = "keychain:"
LINUX_PREFIX = "keyring:"
PREFIX = {"darwin": MAC_PREFIX, "linux": LINUX_PREFIX}.get(
    sys.platform, WINDOWS_PREFIX
)  # what a locked password starts with in settings.json
_ENTROPY = b"SimpleIRC server password"  # so other programs' locked data is not mixed up with ours
_UI_FORBIDDEN = 0x1  # never pop up a window asking about it


class _Blob(ctypes.Structure):
    _fields_ = [("size", ctypes.c_uint32), ("data", ctypes.POINTER(ctypes.c_char))]


def _blob(data: bytes) -> tuple[_Blob, ctypes.Array[ctypes.c_char]]:
    buffer = ctypes.create_string_buffer(data, len(data))
    return _Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), buffer


def _crypt(name: str, data: bytes) -> bytes | None:
    """Run CryptProtectData or CryptUnprotectData. None if it did not work."""
    if sys.platform != "win32":
        return None
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    function = getattr(crypt32, name)
    function.argtypes = [
        ctypes.POINTER(_Blob),
        ctypes.c_wchar_p,
        ctypes.POINTER(_Blob),
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.POINTER(_Blob),
    ]
    function.restype = ctypes.c_int
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    kernel32.LocalFree.restype = ctypes.c_void_p
    given, _keep = _blob(data)
    entropy, _keep_entropy = _blob(_ENTROPY)
    out = _Blob()
    if not function(
        ctypes.byref(given), None, ctypes.byref(entropy), None, None, _UI_FORBIDDEN, ctypes.byref(out)
    ):
        return None
    try:
        return ctypes.string_at(out.data, out.size)
    finally:
        kernel32.LocalFree(ctypes.cast(out.data, ctypes.c_void_p))


def mac_crypt(data: bytes, *, encrypt: bool) -> bytes | None:
    if sys.platform == "darwin":
        import fcntl
        from pathlib import Path

        from simple_irc.settings.mac_keychain import keychain

        try:
            if not encrypt:
                return keychain().crypt(data, False)

            # All copies for this user share the signing-in key, including portable copies.
            # Serialize creation across processes so two simultaneous first saves use one key.
            folder = Path.home() / "Library" / "Application Support" / "SimpleIRC"
            folder.mkdir(parents=True, exist_ok=True)
            with (folder / ".keychain.lock").open("ab") as lock_file:
                fcntl.flock(lock_file, fcntl.LOCK_EX)
                return keychain().crypt(data, True)
        except (OSError, ValueError):
            return None
    return None


def linux_crypt(data: bytes, *, encrypt: bool) -> bytes | None:
    from simple_irc.settings import linux_keyring

    return linux_keyring.lock(data) if encrypt else linux_keyring.unlock(data)


def _system_crypt(data: bytes, *, encrypt: bool) -> bytes | None:
    if sys.platform == "darwin":
        return mac_crypt(data, encrypt=encrypt)
    if sys.platform == "linux":
        return linux_crypt(data, encrypt=encrypt)
    return _crypt("CryptProtectData" if encrypt else "CryptUnprotectData", data)


def lock(password: str, keyring: bool = False) -> str | None:
    """Lock a password for saving. None if it could not be locked. On Linux only
    when keyring, the setting for using the desktop's keyring, is on."""
    if sys.platform == "linux" and not keyring:
        logger.info("Passwords are not saved on Linux unless the keyring setting is on (release 9.52).")
        return None
    locked = _system_crypt(password.encode("utf-8"), encrypt=True)
    if locked is None:
        logger.warning("A password could not be locked.")
        return None
    return PREFIX + base64.b64encode(locked).decode("ascii")


def unlock(saved: str) -> str | None:
    """Unlock a saved password. None if it cannot be: it was locked by another
    Windows account or on another computer, or the file was damaged."""
    if not saved.startswith(PREFIX):
        return None
    try:
        data = base64.b64decode(saved[len(PREFIX) :], validate=True)
    except (binascii.Error, ValueError):
        return None
    plain = _system_crypt(data, encrypt=False)
    if plain is None:
        return None
    try:
        return plain.decode("utf-8")
    except UnicodeDecodeError:
        return None
