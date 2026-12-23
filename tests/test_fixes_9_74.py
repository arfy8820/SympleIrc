# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.74: numbers 15 and 27 to 31 of the spot audit and 46 to 48 of the high audit of
22 December 2026, and transfers on a removed server, each tried the way it went wrong."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import wx

import support

from simple_irc.network import dcc
from simple_irc.scripting.mirc_engine import ScriptEngine
from simple_irc.ui import linux_update, mac_update, now_playing, sounds, update_check
from simple_irc.ui.settings_dialog import SettingsDialog
from test_scripts import FakeHost
from test_window import WindowTestCase, settle

INSTALL = support.ROOT / "tools" / "linux-build" / "install.sh"
SH = shutil.which("sh")
NOT_RUNNING = "999999999"  # a process number nothing has: the program has closed


class PlayerNameTests(unittest.TestCase):
    """15: VLC on Linux was called Media Player."""

    def test_names(self):
        for given, said in (
            ("VLC media player", "VLC"),
            ("vlc.exe", "VLC"),
            ("Microsoft.ZuneMusic_8wekyb3d8bbwe!Microsoft.ZuneMusic", "Media Player"),
            ("Haruna Media Player", "Haruna Media Player"),
        ):
            self.assertEqual(now_playing.app_name(given), said)


class SoundPackCapitalsTests(unittest.TestCase):
    """28: a pack's Join.WAV was not found on Linux."""

    def test_any_capitals(self):
        with tempfile.TemporaryDirectory() as folder:
            pack = Path(folder) / "Bells"
            pack.mkdir()
            (pack / "Join.WAV").write_bytes(b"x")
            with mock.patch.object(sounds, "sounds_folder", return_value=Path(folder)):
                found = sounds.pack_file("bells", "join")
                self.assertTrue(found is not None and found.is_file())
                self.assertIsNone(sounds.pack_file("bells", "leave"))


class ScriptTests(unittest.TestCase):
    """29, 30 and 31."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.host = FakeHost()
        self.engine = ScriptEngine(self.host, self.folder)  # pyright: ignore[reportArgumentType]

    def said(self, text, encoding="utf-8"):
        (self.folder / "a.mrc").write_text(f"alias t {{ echo -a {text} }}\n", encoding=encoding)
        self.assertEqual(self.engine.load_file(self.folder / "a.mrc"), (True, []))
        self.engine.run_alias_from_user("t", "")
        self.assertEqual(self.host.reports, [])
        return self.host.echoes[-1]

    def test_rand_between_two(self):
        self.assertEqual({self.said("$rand(1,6)") for _ in range(200)}, set("123456"))
        self.assertEqual({self.said("$rand(c,a)") for _ in range(100)}, set("abc"))
        self.assertEqual({self.said("$rand(2)") for _ in range(50)}, {"0", "1"})

    def test_spaces_after_commas(self):
        for asked, answer in (
            ("$istok(bob mallory, bob, 32)", "1"),
            ("$gettok(a b c, 2, 32)", "b"),
            ("$iif(1 == 1, $upper( yes ),no)", "YES"),
            ("$replace(a b, ,_)", "a_b"),  # only a space is meant as a space
            ("$replace(a-b,-,$chr(32))", "a b"),
        ):
            self.assertEqual(self.said(asked), answer, asked)

    def test_saved_with_a_mark_by_notepad(self):
        self.assertEqual(self.said("hello", "utf-8-sig"), "hello")


@unittest.skipIf(sys.platform == "win32" or SH is None, "shell scripts, for Linux and macOS")
class MacReplaceTests(unittest.TestCase):
    """46: a failed Mac update could leave the program closed, with nothing said. The real
    script, with stand-ins for mv and open."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.app, self.stage = self.folder / "SimpleIRC.app", self.folder / "stage"
        self.new, self.problem = self.stage / "new" / "SimpleIRC.app", self.folder / "problem.txt"
        for place, version in ((self.app, "old"), (self.new, "new")):
            place.mkdir(parents=True)
            (place / "version").write_text(version)

    def replace_app(self, refuse_move="nothing", refuse_open="nothing"):
        """Each version opened, in order; the ones named are refused."""
        opened = self.folder / "opened.txt"
        fakes = {
            "mv": f'case "$1 $2" in {refuse_move}) echo "mv: not allowed" >&2; exit 1 ;; esac; exec mv "$@"',
            "open": f'v=$(cat "$1/version") || exit 1; [ "$v" = {refuse_open} ] && exit 1; '
            f'echo "$v" >> "{opened}"',
        }
        script = mac_update.REPLACE_APP
        for name, body in fakes.items():
            fake = self.folder / name
            fake.write_text(f"#!/bin/sh\n{body}\n")
            fake.chmod(0o755)
            script = script.replace("/usr/bin/open" if name == "open" else "/bin/mv", str(fake))
        paths = (self.stage, self.app, self.new, self.problem)
        subprocess.run([str(SH), "-c", script, "x", NOT_RUNNING, *map(str, paths)], timeout=30, check=False)
        return opened.read_text().split()

    def test_it_works(self):
        self.problem.write_text("from before")
        self.assertEqual(self.replace_app(), ["new"])
        self.assertFalse(self.problem.exists() or self.stage.exists())

    def test_the_old_one_cannot_be_moved(self):
        self.assertEqual(self.replace_app(refuse_move='*"/previous.app"'), ["old"])
        self.assertIn("mv: not allowed", self.problem.read_text())

    def test_the_new_one_does_not_open(self):
        self.assertEqual(self.replace_app(refuse_open="new"), ["old"])
        self.assertEqual((self.app / "version").read_text(), "old")
        self.assertIn("The new version could not be opened", self.problem.read_text())

    def test_nothing_can_be_put_in_place(self):
        self.assertEqual(self.replace_app(refuse_move='*" "*/SimpleIRC.app'), ["old"])
        self.assertIn("The version you had is now", self.problem.read_text())


class UpdateProblemTests(WindowTestCase):
    """27: a failed update on Linux said nothing."""

    def test_said_once_at_the_start(self):
        with tempfile.TemporaryDirectory() as folder:
            place = Path(folder)
            (place / "update-problem.txt").write_text("copying\n\ncp: No space left on device\n")
            with (
                mock.patch.object(update_check.sys, "platform", "linux"),
                mock.patch.object(linux_update, "installed_place", return_value=place),
            ):
                self.frame.updates.say_problem()
                settle()
                said = self.speaker.spoken[-1]
                self.assertIn("The last update did not finish.", said)
                self.assertIn("The reason: cp: No space left on device.", said)
                count = len(self.speaker.spoken)
                self.frame.updates.say_problem()
                settle()
            self.assertEqual(len(self.speaker.spoken), count)
            self.assertIn("copying", (place / "update-problem-told.txt").read_text())


@unittest.skipIf(sys.platform == "win32" or SH is None, "install.sh runs on Linux and macOS")
class StoppedInstallTests(unittest.TestCase):
    """47: an update stopped at the wrong moment could lose portable settings."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.data = self.folder / "data"
        self.place, self.new, self.old = (self.data / f"simple-irc{end}" for end in ("", ".new", ".old"))
        self.program(self.folder / "SimpleIRC", "two")
        shutil.copyfile(INSTALL, self.folder / "install.sh")

    def program(self, folder, text):
        folder.mkdir(parents=True)
        (folder / "SimpleIRC").write_text(text)
        (folder / "SimpleIRC").chmod(0o755)

    def settings(self, folder):
        (folder / "SimpleIRC-data").mkdir(parents=True)
        (folder / "SimpleIRC-data" / "settings.json").write_text("mine")
        (folder / "portable.txt").write_text("")

    def install(self, path=""):
        environment = {
            "HOME": str(self.folder),
            "XDG_DATA_HOME": str(self.data),
            "PATH": path + os.environ.get("PATH", "/usr/bin:/bin"),
            "SIMPLE_IRC_AS_ROOT": "1",
        }
        command = [str(SH), str(self.folder / "install.sh")]
        return subprocess.run(command, env=environment, capture_output=True, text=True, timeout=60)

    def check(self, program):
        self.assertEqual((self.place / "SimpleIRC").read_text(), program)
        self.assertEqual((self.place / "SimpleIRC-data" / "settings.json").read_text(), "mine")
        self.assertTrue((self.place / "portable.txt").is_file())

    def test_the_next_one_finds_them(self):
        """Stopped before or after the settings moved, or left by an older install.sh."""
        for where, installed in (("old", False), ("new", False), ("old", True)):
            with self.subTest(where=where, installed=installed):
                shutil.rmtree(self.data, True)
                self.program(self.old, "one")
                if installed:
                    self.program(self.place, "between")
                self.settings(self.old if where == "old" else self.new)
                result = self.install()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.check("two")
                self.assertFalse(self.old.exists() or self.new.exists())

    def test_a_failed_swap_is_undone(self):
        self.program(self.place, "one")
        self.settings(self.place)
        fakes = self.folder / "fakes"
        fakes.mkdir()
        real = shutil.which("mv")
        (fakes / "mv").write_text(
            f'#!/bin/sh\n[ "$1" = "{self.new}" ] && [ "$2" = "{self.place}" ] && exit 1\nexec {real} "$@"\n'
        )
        (fakes / "mv").chmod(0o755)
        self.assertNotEqual(self.install(f"{fakes}:").returncode, 0)
        self.check("one")


class LockedPasswordTests(WindowTestCase):
    """48: a saved password that could not be unlocked could not be cleared."""

    def test_you_are_asked(self):
        locked = (("password_locked", "xyz", ""), ("channels_locked", "abc", "#a"))
        profile = replace(self.frame.settings.servers[0], password="", still_locked=locked)
        dialog = SettingsDialog(self.frame, self.frame.settings)
        with mock.patch("wx.MessageBox", return_value=wx.YES) as box:
            self.assertEqual(dialog.ask_about_locked(profile), profile)
            self.assertIn("The saved password for", box.call_args.args[0])
            box.return_value = wx.NO
            self.assertEqual(dialog.ask_about_locked(profile).still_locked, locked[1:])
            box.reset_mock()
            typed = replace(profile, password="new")
            self.assertEqual(dialog.ask_about_locked(typed), typed)
            box.assert_not_called()
        dialog.Destroy()


class RemovedServerTests(WindowTestCase):
    """A transfer on a server you removed went on, with no way to see or stop it."""

    def test_it_is_stopped_and_said(self):
        conn = self.sign_in()
        going = dcc.Transfer(1, dcc.GET, "bob", "report.pdf", size=100)
        going.state = dcc.GOING
        conn.dcc.transfers.append(going)
        settings = self.frame.settings
        dialog = SettingsDialog(self.frame, settings)
        dialog.server_list.SetSelection([p.id for p in settings.servers].index(conn.profile.id))
        with mock.patch("wx.MessageBox", return_value=wx.NO) as box:
            dialog.on_remove(wx.CommandEvent())
        self.assertIn("This stops what is still going on there: report.pdf with bob.", box.call_args.args[0])
        dialog.Destroy()
        self.frame.settings = replace(
            settings, servers=tuple(p for p in settings.servers if p.id != conn.profile.id)
        )
        self.frame.servers.apply_changes(settings)
        settle()
        self.assertEqual(going.state, dcc.CLOSED)
        self.assertTrue(any("Stopped: report.pdf with bob." in line for line in self.lines()))


if __name__ == "__main__":
    unittest.main()
