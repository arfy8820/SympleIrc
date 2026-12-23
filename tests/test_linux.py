# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.19: the first steps on Linux, with Orca. These tests pretend
to be Linux or Windows where the program asks which system it is on, so they run on
any of them and check the parts are joined up; whether they speak and sound right on a real Linux
computer can only be heard there."""

import json
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import support

from simple_irc.settings import paths
from simple_irc.settings.settings_store import load_settings, save_settings, settings_path
from simple_irc.ui import alerts, desktop, sounds


def on_linux():
    return mock.patch.object(sys, "platform", "linux")


class FolderTests(unittest.TestCase):
    def test_windows_keeps_appdata(self):
        with mock.patch.dict("os.environ", {"APPDATA": support.TEST_APPDATA}):
            self.assertEqual(paths.data_folder(), Path(support.TEST_APPDATA) / "SimpleIRC")

    def test_linux_uses_the_config_folder(self):
        with on_linux(), mock.patch.dict("os.environ", {"APPDATA": "", "XDG_CONFIG_HOME": ""}):
            self.assertEqual(paths.data_folder(), Path.home() / ".config" / "SimpleIRC")

    def test_linux_follows_xdg_config_home(self):
        chosen = str(Path(tempfile.gettempdir()).resolve() / "chosen")
        with on_linux(), mock.patch.dict("os.environ", {"APPDATA": "", "XDG_CONFIG_HOME": chosen}):
            self.assertEqual(paths.data_folder(), Path(chosen) / "SimpleIRC")

    def test_linux_ignores_a_relative_xdg_config_home(self):
        with on_linux(), mock.patch.dict("os.environ", {"APPDATA": "", "XDG_CONFIG_HOME": "relative"}):
            self.assertEqual(paths.data_folder(), Path.home() / ".config" / "SimpleIRC")


class SoundTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(mock.patch.object(sounds, "_linux_player", None))

    def test_windows_plays_with_winsound(self):
        with (
            mock.patch.object(sys, "platform", "win32"),
            mock.patch.object(sounds, "winsound") as winsound,
            mock.patch("subprocess.Popen") as popen,
        ):
            sounds.play_file(Path("tick.wav"))
        winsound.PlaySound.assert_called_once()
        popen.assert_not_called()

    def test_linux_plays_with_paplay_first(self):
        found = {"paplay": "/usr/bin/paplay", "aplay": "/usr/bin/aplay"}
        with (
            on_linux(),
            mock.patch("shutil.which", side_effect=found.get),
            mock.patch("subprocess.Popen") as popen,
        ):
            self.assertTrue(sounds.available())
            sounds.play_file(Path("tick.wav"))
        self.assertEqual(popen.call_args.args[0], ["/usr/bin/paplay", "tick.wav"])

    def test_linux_falls_back_to_aplay(self):
        with (
            on_linux(),
            mock.patch("shutil.which", side_effect={"aplay": "/usr/bin/aplay"}.get),
            mock.patch("subprocess.Popen") as popen,
        ):
            sounds.play_file(Path("tick.wav"))
        self.assertEqual(popen.call_args.args[0][0], "/usr/bin/aplay")

    def test_a_new_sound_stops_the_last(self):
        playing = mock.Mock()
        playing.poll.return_value = None
        with (
            on_linux(),
            mock.patch("shutil.which", return_value="/usr/bin/paplay"),
            mock.patch("subprocess.Popen", return_value=playing),
        ):
            sounds.play_file(Path("one.wav"))
            sounds.play_file(Path("two.wav"))
        playing.terminate.assert_called_once()

    def test_linux_without_a_player_is_quiet(self):
        with (
            on_linux(),
            mock.patch("shutil.which", return_value=None),
            mock.patch("subprocess.Popen") as popen,
        ):
            self.assertFalse(sounds.available())
            sounds.play_file(Path("tick.wav"))
        popen.assert_not_called()


class OpenFolderTests(unittest.TestCase):
    def test_windows_uses_explorer(self):
        with (
            mock.patch.object(sys, "platform", "win32"),
            mock.patch("os.startfile", create=True) as startfile,
        ):
            desktop.open_folder(Path("folder"))
        startfile.assert_called_once_with(Path("folder"))

    def test_linux_uses_xdg_open(self):
        with (
            on_linux(),
            mock.patch("shutil.which", return_value="/usr/bin/xdg-open"),
            mock.patch("subprocess.Popen") as popen,
        ):
            desktop.open_folder(Path("folder"))
        self.assertEqual(popen.call_args.args[0], ["/usr/bin/xdg-open", str(Path("folder").resolve())])

    def test_linux_without_xdg_open_raises(self):
        with on_linux(), mock.patch("shutil.which", return_value=None), self.assertRaises(OSError):
            desktop.open_folder(Path("folder"))


class PasswordTests(unittest.TestCase):
    def setUp(self):
        settings_path().parent.mkdir(parents=True, exist_ok=True)
        settings_path().unlink(missing_ok=True)

    def save_with_password(self):
        settings = load_settings()
        server = replace(support.make_profile(), password="hunter2")
        self.assertTrue(save_settings(replace(settings, servers=(server,))))
        return json.loads(settings_path().read_text(encoding="utf-8"))["servers"][0]

    def test_windows_still_locks_it(self):
        with (
            mock.patch.object(sys, "platform", "win32"),
            mock.patch("simple_irc.settings.secret._crypt", return_value=b"locked"),
        ):
            saved = self.save_with_password()
        self.assertTrue(saved["password_locked"])
        self.assertNotIn("hunter2", json.dumps(saved))

    def test_linux_does_not_save_it(self):
        with on_linux():
            saved = self.save_with_password()
        self.assertNotIn("hunter2", json.dumps(saved))
        self.assertNotIn("password_locked", saved)


class TrayTests(unittest.TestCase):
    def test_windows_always_has_a_tray(self):
        with (
            mock.patch.object(sys, "platform", "win32"),
            mock.patch("wx.adv.TaskBarIcon.IsAvailable", return_value=False),
        ):
            self.assertTrue(alerts.tray_works())

    def test_linux_only_when_the_desktop_has_one(self):
        with on_linux(), mock.patch("wx.adv.TaskBarIcon.IsAvailable", return_value=False):
            self.assertFalse(alerts.tray_works())
        with on_linux(), mock.patch("wx.adv.TaskBarIcon.IsAvailable", return_value=True):
            self.assertTrue(alerts.tray_works())


if __name__ == "__main__":
    unittest.main()
