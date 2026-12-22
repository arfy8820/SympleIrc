# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.53: how long the computer has been unused, and whether it is locked, on
Linux (linux_idle.py), with a pretend desktop so it is tested on every system."""

import sys
import unittest
from unittest import mock

import support  # noqa: F401 (throwaway settings folder)

from simple_irc.ui import auto_away, linux_idle

MUTTER = "org.gnome.Mutter.IdleMonitor"
LOGIND = "org.freedesktop.login1"
GNOME_SAVER = "org.gnome.ScreenSaver"
FREEDESKTOP_SAVER = "org.freedesktop.ScreenSaver"


def desktop(**answers):
    """A pretend D-Bus: answers by service name; a missing one is not running."""
    asked = []

    def ask(system, service, path, interface, method, arguments=()):
        asked.append((system, service, method, tuple(arguments)))
        if service not in answers:
            raise OSError(f"The name {service} was not provided by any .service files")
        answer = answers[service]
        if isinstance(answer, Exception):
            raise answer
        return answer

    return ask, asked


def no_x11():
    raise OSError("not an X11 desktop")


class IdleTests(unittest.TestCase):
    def test_gnome_says_it_in_milliseconds(self):
        ask, asked = desktop(**{MUTTER: 90_500})
        self.assertEqual(linux_idle.idle_seconds(ask, no_x11), 90.5)
        self.assertEqual(asked, [(False, MUTTER, "GetIdletime", ())])

    def test_otherwise_x11_says_it(self):
        ask, _asked = desktop()
        self.assertEqual(linux_idle.idle_seconds(ask, lambda: 42.0), 42.0)

    def test_nothing_says_it(self):
        ask, _asked = desktop()
        self.assertIsNone(linux_idle.idle_seconds(ask, no_x11))

    def test_an_odd_answer_is_not_believed(self):
        ask, _asked = desktop(**{MUTTER: True})
        self.assertIsNone(linux_idle.idle_seconds(ask, no_x11))

    def test_x11_only_when_not_wayland(self):
        self.assertTrue(linux_idle.on_x11({"DISPLAY": ":0", "XDG_SESSION_TYPE": "x11"}))
        self.assertFalse(linux_idle.on_x11({"DISPLAY": ":0", "WAYLAND_DISPLAY": "wayland-0"}))
        self.assertFalse(linux_idle.on_x11({"DISPLAY": ":0", "XDG_SESSION_TYPE": "wayland"}))
        self.assertFalse(linux_idle.on_x11({}))


class LockedTests(unittest.TestCase):
    def test_logind_says_locked(self):
        ask, asked = desktop(**{LOGIND: True})
        self.assertTrue(linux_idle.locked(ask))
        self.assertEqual(
            asked, [(True, LOGIND, "Get", ("org.freedesktop.login1.Session", "LockedHint"))], "asked once"
        )

    def test_gnome_screen_saver_on(self):
        ask, _asked = desktop(**{LOGIND: False, GNOME_SAVER: True})
        self.assertTrue(linux_idle.locked(ask))

    def test_freedesktop_screen_saver_on(self):
        ask, _asked = desktop(**{FREEDESKTOP_SAVER: True})
        self.assertTrue(linux_idle.locked(ask))

    def test_unlocked(self):
        ask, asked = desktop(**{LOGIND: False, GNOME_SAVER: False, FREEDESKTOP_SAVER: False})
        self.assertFalse(linux_idle.locked(ask))
        self.assertEqual(len(asked), 3)

    def test_nothing_running_is_unlocked(self):
        ask, _asked = desktop()
        self.assertFalse(linux_idle.locked(ask))

    def test_only_a_real_yes_counts(self):
        ask, _asked = desktop(**{LOGIND: 1, GNOME_SAVER: "true"})
        self.assertFalse(linux_idle.locked(ask))


class WiredTests(unittest.TestCase):
    def test_auto_away_asks_linux_on_linux(self):
        with (
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.object(linux_idle, "idle_seconds", return_value=12.0),
            mock.patch.object(linux_idle, "locked", return_value=True),
        ):
            self.assertEqual(auto_away.idle_seconds(), 12.0)
            self.assertTrue(auto_away.computer_locked())


@unittest.skipUnless(sys.platform == "linux", "GLib is only on Linux")
class RealBusTests(unittest.TestCase):
    """GLib itself, on a Linux with a session D-Bus: D-Bus's own answers, as no desktop runs."""

    def setUp(self):
        try:
            self.bus = linux_idle.Bus()
            self.bus.connection(linux_idle.SESSION)
        except OSError as error:
            self.skipTest(f"no session D-Bus: {error}")

    def test_a_yes_with_a_question_sent(self):
        got = self.bus.ask(
            False, "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "NameHasOwner",
            ("org.freedesktop.DBus",),
        )  # fmt: skip
        self.assertIs(got, True)

    def test_a_missing_service_is_an_error(self):
        with self.assertRaises(OSError):
            self.bus.ask(False, MUTTER, "/org/gnome/Mutter/IdleMonitor/Core", MUTTER, "GetIdletime")

    def test_nothing_running_says_nothing(self):
        self.assertIsNone(linux_idle.idle_seconds(x11=no_x11))
        self.assertFalse(linux_idle.locked())


if __name__ == "__main__":
    unittest.main()
