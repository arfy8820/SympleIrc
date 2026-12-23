# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.52: saving server passwords on Linux, locked with a key kept in the
desktop's keyring (linux_keyring.py), only with the Privacy tab's box ticked.
Release 9.69: the locking is AES-GCM, and what 9.52 to 9.68.6 locked still opens."""

import base64
import contextlib
import json
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest import mock

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

import support  # noqa: F401 (throwaway settings folder)

from simple_irc.settings import linux_keyring, secret, settings_store
from simple_irc.settings.settings_store import DEFAULT_SETTINGS, load_settings, save_settings, settings_path

KEY = bytes(range(32))
# Made by 9.68.6 itself, with KEY: "hunter2", eight times "pässwörd " (longer than one block), and "".
OLD = {
    b"hunter2": "ZGVmZ2hpamtsbW5vcHFyc4PwTWobS0Hw9Ltyqo49FYMDkg5TkfAb9gfWpigobqTGg6i7Bh9Alg==",
    "pässwörd ".encode() * 8: (
        "ZGVmZ2hpamtsbW5vcHFyc5tGh20NTrDAtbIrm5XW2c7MBq3bkAr46IhOD1ON8j/AQ79As31+m3MnL00M1mKPEeSr7yW2/CBG"
        "B8/bxO95RrnwOv8dhEF3PKF8mI4A4gVIS7i2G6+DTbPITmizfewZv+VGgidMLaaP5p97M6pVWyzpOAN/mmc6Ow=="
    ),
    b"": "ZGVmZ2hpamtsbW5vcHFyc8q3uAwXW9Yvwykz7Cvkcpa3qlqKrtn6ijeucdKO2dRh",
}
LINUX = SimpleNamespace(platform="linux")


class FakeKeyring:
    """Stands in for the desktop's keyring: one value, and a count of stores."""

    def __init__(self, value: str | None = None, broken: bool = False) -> None:
        self.value = value
        self.stores = 0
        self.broken = broken

    def __call__(self) -> "FakeKeyring":
        if self.broken:
            raise OSError("no keyring is running")
        return self

    def lookup(self) -> str | None:
        return self.value

    def store(self, value: str) -> None:
        self.stores += 1
        self.value = value


def nothing() -> contextlib.AbstractContextManager[None]:
    return contextlib.nullcontext()


class SealTests(unittest.TestCase):
    def test_what_is_sealed_opens_again(self):
        for text in (b"", b"hunter2", "pässwörd".encode(), b"x" * 1000):
            self.assertEqual(linux_keyring.open_sealed(linux_keyring.seal(text, KEY), KEY), text)

    def test_it_is_not_readable(self):
        self.assertNotIn(b"hunter2", linux_keyring.seal(b"hunter2", KEY))

    def test_each_time_is_different(self):
        self.assertNotEqual(linux_keyring.seal(b"hunter2", KEY), linux_keyring.seal(b"hunter2", KEY))

    def test_another_key_cannot_open_it(self):
        self.assertIsNone(linux_keyring.open_sealed(linux_keyring.seal(b"hunter2", KEY), bytes(32)))

    def test_a_changed_byte_is_noticed(self):
        sealed = bytearray(linux_keyring.seal(b"hunter2", KEY))
        for place in range(len(sealed)):
            changed = bytearray(sealed)
            changed[place] ^= 1
            self.assertIsNone(linux_keyring.open_sealed(bytes(changed), KEY), place)

    def test_too_short_is_refused(self):
        sealed = linux_keyring.seal(b"hunter2", KEY)
        for size in range(len(sealed)):
            self.assertIsNone(linux_keyring.open_sealed(sealed[:size], KEY), size)
        self.assertIsNone(linux_keyring.open_sealed(b"short", KEY))

    def test_it_is_standard_aes_gcm(self):
        """Opened here with the package alone, so the way it is saved cannot change unnoticed."""
        sealed = linux_keyring.seal(b"hunter2", KEY)
        self.assertEqual(sealed[:8], b"AES-GCM:")
        made = HKDF(algorithm=SHA256(), length=32, salt=None, info=b"SimpleIRC AES-GCM").derive(KEY)
        self.assertEqual(AESGCM(made).decrypt(sealed[8:20], sealed[20:], b"AES-GCM:"), b"hunter2")


class OldWayTests(unittest.TestCase):
    """What 9.52 to 9.68.6 locked."""

    def test_it_still_opens(self):
        for text, saved in OLD.items():
            self.assertEqual(linux_keyring.open_sealed(base64.b64decode(saved), KEY), text)

    def test_another_key_or_a_changed_byte_is_noticed(self):
        sealed = base64.b64decode(OLD[b"hunter2"])
        self.assertIsNone(linux_keyring.open_sealed(sealed, bytes(32)))
        for place in range(len(sealed)):
            changed = bytearray(sealed)
            changed[place] ^= 1
            self.assertIsNone(linux_keyring.open_sealed(bytes(changed), KEY), place)


class KeyTests(unittest.TestCase):
    def setUp(self):
        linux_keyring.forget()
        self.addCleanup(linux_keyring.forget)

    def test_made_once_and_kept_in_the_keyring(self):
        ring = FakeKeyring()
        made = linux_keyring.key(True, ring, nothing)
        self.assertIsNotNone(made)
        assert made is not None
        self.assertEqual(len(made), linux_keyring.KEY_SIZE)
        self.assertEqual(base64.b64decode(ring.value or ""), made)
        linux_keyring.forget()
        self.assertEqual(linux_keyring.key(True, ring, nothing), made, "the same key next time")
        self.assertEqual(ring.stores, 1)

    def test_reading_never_makes_one(self):
        ring = FakeKeyring()
        self.assertIsNone(linux_keyring.key(False, ring, nothing))
        self.assertEqual(ring.stores, 0)

    def test_no_keyring_gives_none(self):
        self.assertIsNone(linux_keyring.key(True, FakeKeyring(broken=True), nothing))

    def test_a_damaged_key_is_not_used(self):
        self.assertIsNone(linux_keyring.key(False, FakeKeyring("not a key"), nothing))

    def test_no_libsecret_is_said_plainly(self):
        with (
            mock.patch.object(linux_keyring.ctypes, "CDLL", side_effect=OSError("missing")),
            self.assertRaisesRegex(OSError, "libsecret"),
        ):
            linux_keyring.Keyring()


class LinuxSavingTests(unittest.TestCase):
    """As on Linux, with a fake keyring, so it is tested on every system."""

    def setUp(self):
        settings_path().parent.mkdir(parents=True, exist_ok=True)
        settings_path().unlink(missing_ok=True)
        linux_keyring.forget()
        ring = FakeKeyring(base64.b64encode(KEY).decode("ascii"))
        for patch in (
            mock.patch.object(secret, "sys", LINUX),
            mock.patch.object(settings_store, "sys", LINUX),
            mock.patch.object(secret, "PREFIX", secret.LINUX_PREFIX),
            mock.patch.object(linux_keyring, "key", lambda create: KEY if ring.value else None),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        self.ring = ring
        self.addCleanup(settings_path().unlink, missing_ok=True)

    def saved(self, **changes):
        settings = load_settings()
        server = replace(support.make_profile(), password="hunter2", connect_commands="/join #more")
        settings = replace(settings, servers=(server,), **changes)
        self.assertTrue(save_settings(settings))
        return settings, settings_path().read_text(encoding="utf-8")

    def test_off_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.linux_keyring)

    def test_off_the_password_is_not_saved_as_before(self):
        _settings, text = self.saved()
        self.assertNotIn("hunter2", text)
        self.assertNotIn("password_locked", text)
        self.assertEqual(load_settings().servers[0].password, "")

    def test_on_it_is_saved_locked_and_loads_back(self):
        settings, text = self.saved(linux_keyring=True)
        self.assertNotIn("hunter2", text)
        saved = json.loads(text)["servers"][0]
        self.assertTrue(saved["password_locked"].startswith("keyring:"))
        self.assertEqual(load_settings(), settings)

    def test_lock_more_uses_it_too(self):
        settings, text = self.saved(linux_keyring=True, lock_more=True)
        self.assertNotIn("#more", text)
        self.assertEqual(load_settings(), settings)

    def test_lock_more_without_it_stays_readable(self):
        _settings, text = self.saved(lock_more=True)
        self.assertIn("#more", text)

    def test_locked_the_old_way_it_loads_and_the_next_save_locks_it_the_new_way(self):
        _settings, text = self.saved(linux_keyring=True)
        data = json.loads(text)
        old = "keyring:" + OLD[b"hunter2"]
        data["servers"][0]["password_locked"] = old
        settings_path().write_text(json.dumps(data), encoding="utf-8")
        settings, problem = settings_store.read_settings()
        self.assertEqual((settings.servers[0].password, problem), ("hunter2", ""))
        self.assertTrue(save_settings(settings))
        now = json.loads(settings_path().read_text(encoding="utf-8"))["servers"][0]["password_locked"]
        self.assertTrue(base64.b64decode(now.removeprefix("keyring:")).startswith(linux_keyring.MARK))
        self.assertEqual(load_settings(), settings)

    def test_locked_the_old_way_and_the_keyring_closed_it_is_kept(self):
        _settings, text = self.saved(linux_keyring=True)
        data = json.loads(text)
        old = data["servers"][0]["password_locked"] = "keyring:" + OLD[b"hunter2"]
        settings_path().write_text(json.dumps(data), encoding="utf-8")
        self.ring.value = None
        settings, problem = settings_store.read_settings()
        self.assertIn("could not be unlocked", problem)
        self.assertTrue(save_settings(settings))
        now = json.loads(settings_path().read_text(encoding="utf-8"))["servers"][0]["password_locked"]
        self.assertEqual(now, old)

    def test_keyring_gone_you_are_told(self):
        self.saved(linux_keyring=True)
        self.ring.value = None
        settings, problem = settings_store.read_settings()
        self.assertEqual(settings.servers[0].password, "")
        self.assertIn("could not be unlocked", problem)

    def test_keyring_not_working_saves_the_rest(self):
        self.ring.value = None
        _settings, text = self.saved(linux_keyring=True)
        self.assertNotIn("hunter2", text)


if __name__ == "__main__":
    unittest.main()
