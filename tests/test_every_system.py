# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.49.2: the same program on Windows, macOS and Linux. Each system is
pretended in turn, so these run on any of them: what you hear names the right
system, and Linux answers /battery, /pc and /morse for itself."""

import ctypes
import sys
import tempfile
import threading
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import wx

import support

from simple_irc.network import dcc
from simple_irc.settings import key_bindings, paths
from simple_irc.settings.paths import system_name
from simple_irc.settings.settings_store import DEFAULT_SETTINGS
from simple_irc.ui import (
    alerts,
    countdown_moon_morse,
    linux_accessibility,
    linux_system,
    pc_flip_wifi,
    sounds,
)
from simple_irc.ui.actions import all_actions
from simple_irc.ui.actions_dialog import ActionsDialog
from simple_irc.ui.register_dialog import RegisterDialog
from simple_irc.ui.settings_dialog import SettingsDialog
from test_window import WindowTestCase, settle

SYSTEMS = (("win32", "Windows"), ("darwin", "macOS"), ("linux", "Linux"))


def on(platform):
    return mock.patch.object(sys, "platform", platform)


class WordingTests(unittest.TestCase):
    def test_the_system_is_named(self):
        for platform, name in SYSTEMS:
            with self.subTest(platform), on(platform):
                self.assertEqual(system_name(), name)
                self.assertIn(f"belongs to {name}.", key_bindings.refused("F10") or "")

    def labels(self, dialog):
        self.addCleanup(dialog.Destroy)
        found, waiting = [], [dialog]
        while waiting:
            window = waiting.pop()
            found.append(window.GetLabel())
            waiting.extend(window.GetChildren())
        return "\n".join(found)

    def test_the_downloads_folder_has_this_systems_slash(self):
        labels = self.labels(SettingsDialog(None, DEFAULT_SETTINGS))  # pyright: ignore[reportArgumentType]
        self.assertIn(f"blank for {Path('Downloads', 'SimpleIRC')}", labels)

    def test_the_lock_box_is_honest_on_linux(self):
        # Release 9.52: on Linux it needs the keyring box, which only Linux has.
        for platform, told in (("win32", False), ("linux", True)):
            with self.subTest(platform), on(platform):
                labels = self.labels(SettingsDialog(None, DEFAULT_SETTINGS))  # pyright: ignore[reportArgumentType]
                self.assertEqual("only with the keyring box above ticked" in labels, told)
                self.assertEqual("kept in the desktop's keyring" in labels, told)

    def test_registering_says_where_the_password_goes(self):
        for platform, words in (
            ("win32", "locked to your Windows account"),
            ("darwin", "saved securely on this computer"),
            ("linux", "saved on Linux only with the keyring box"),
        ):
            with self.subTest(platform), on(platform):
                self.assertIn(words, self.labels(RegisterDialog(None, "bob", "Libera")))


class TrayWordsTests(WindowTestCase):
    def test_closing_to_the_tray(self):
        event = mock.Mock()
        self.frame.alerts.tray = mock.Mock()
        self.addCleanup(setattr, self.frame.alerts, "tray", None)
        self.frame.settings = replace(self.frame.settings, tray=True)
        for platform, words in (("win32", "Windows+B"), ("linux", "Its icon there"), ("darwin", "Dock icon")):
            with self.subTest(platform), on(platform), mock.patch.object(self.frame, "Hide"):
                self.assertTrue(self.frame.alerts.closing(event))
                self.assertIn(words, self.speaker.spoken[-1])
        self.assertNotIn("Windows", alerts.STILL_RUNNING_LINUX)


class LinuxFilesTests(unittest.TestCase):
    """The files Linux keeps about itself, copied into a folder here."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(dir=support.TEST_APPDATA))
        self.enterContext(mock.patch.object(linux_system, "POWER", self.folder / "power"))
        self.enterContext(mock.patch.object(linux_system, "PROC", self.folder))

    def supply(self, supply, **files):
        place = self.folder / "power" / supply
        place.mkdir(parents=True)
        for name, text in files.items():
            (place / name).write_text(text + "\n", encoding="utf-8")

    def test_battery(self):
        self.supply("AC", type="Mains")
        self.supply("a-mouse", type="Battery", scope="Device", capacity="10", status="Discharging")
        self.assertEqual(linux_system.battery(), linux_system.NO_BATTERY)
        self.supply("BAT0", type="Battery", capacity="64", status="Discharging")
        self.assertEqual(linux_system.battery(), "Battery 64 percent, not plugged in.")

    def test_battery_that_says_little(self):
        self.assertEqual(linux_system.battery(), linux_system.NO_BATTERY)  # not even the folder
        self.supply("BAT0", type="Battery", status="Charging")
        self.assertEqual(linux_system.battery(), "Battery charging.")
        (self.folder / "power" / "BAT0" / "status").write_text("Unknown", encoding="utf-8")
        self.assertEqual(linux_system.battery(), "Linux did not say about the battery.")

    def test_up_time_and_memory(self):
        self.assertIsNone(linux_system.uptime())
        self.assertIsNone(linux_system.memory())
        (self.folder / "uptime").write_text("3600.25 7000.10\n", encoding="utf-8")
        (self.folder / "meminfo").write_text(
            "MemTotal:       8388608 kB\nMemFree:  1 kB\nMemAvailable:   4194304 kB\n", encoding="utf-8"
        )
        self.assertEqual(linux_system.uptime(), 3600.25)
        self.assertEqual(linux_system.memory(), (50, 8 * 1024**3, 4 * 1024**3))
        with on("linux"):
            said = pc_flip_wifi.pc_text(*pc_flip_wifi.pc_facts())
        self.assertIn("On for 1 hour", said)
        self.assertIn("Memory 50 percent used, of 8 GB.", said)

    def test_nonsense_is_left_out(self):
        (self.folder / "uptime").write_text("soon", encoding="utf-8")
        (self.folder / "meminfo").write_text("MemTotal: 5 kB\nMemAvailable: 9 kB\n", encoding="utf-8")
        self.assertIsNone(linux_system.uptime())
        self.assertIsNone(linux_system.memory())


class TypingBoxTests(WindowTestCase):
    def test_going_to_the_box_keeps_what_is_half_typed(self):
        """Linux selects it all as the box gets the focus; the next key then replaced it."""
        box = self.frame.input_box
        self.frame.messages.SetFocus()
        box.SetValue("half typed")
        box.SetInsertionPoint(4)
        box.SetFocus()
        settle()
        self.assertEqual(box.GetSelection(), (4, 4))
        box.WriteText("X")
        self.assertEqual(box.GetValue(), "halfX typed")

    def test_what_you_selected_stays_selected(self):
        box = self.frame.input_box
        box.SetValue("half typed")
        box.SetSelection(0, 4)
        with on("linux"):
            box.SetFocus()
        self.assertEqual(box.GetSelection(), (0, 4))


class ActionsTests(unittest.TestCase):
    def test_linux_has_the_list_orca_can_read(self):
        for platform, sections in (("win32", True), ("linux", False)):
            with self.subTest(platform), on(platform):
                dialog = ActionsDialog(None, all_actions(()), sections=True)
                self.addCleanup(dialog.Destroy)
                self.assertEqual(dialog.action_tree.IsShown(), sections)
                self.assertEqual(dialog.action_list.IsShown(), not sections)
                self.assertEqual(dialog.action_list.GetCount() > 0, not sections)


class OrcaNameTests(unittest.TestCase):
    def setUp(self):
        self.dialog = wx.Dialog(None)
        self.addCleanup(self.dialog.Destroy)

    def test_which_name(self):
        wx.StaticText(self.dialog, label="&Speed of it")
        self.assertEqual(linux_accessibility.name_for(wx.Choice(self.dialog)), "Speed of it")
        self.assertEqual(linux_accessibility.name_for(wx.Choice(self.dialog)), "")
        self.assertEqual(linux_accessibility.name_for(wx.ListBox(self.dialog, name="Links")), "Links")

    def test_a_name_already_in_the_words_is_said_once(self):
        # Release 9.53, from jextern on issue 25: "People in #test, 2 people People".
        wx.StaticText(self.dialog, label="&People in #test, 2 people")
        self.assertEqual(
            linux_accessibility.name_for(wx.ListBox(self.dialog, name="People")), "People in #test, 2 people"
        )
        wx.StaticText(self.dialog, label="&Folder for files")
        self.assertEqual(linux_accessibility.name_for(wx.TextCtrl(self.dialog, name="Ports")), "Ports")

    @unittest.skipUnless(sys.platform == "linux", "GTK is only on Linux")
    def test_linux_screen_readers_get_the_gtk_names(self):
        app = wx.GetApp()
        linux_accessibility.start(app)
        self.addCleanup(app.Unbind, wx.EVT_WINDOW_CREATE, handler=linux_accessibility.on_made)
        made = [
            kind(self.dialog, name=f"My {kind.__name__}")
            for kind in (wx.TextCtrl, wx.ListBox, wx.Choice, wx.SpinCtrl, wx.Notebook)
        ]
        for control in made:
            if isinstance(control, wx.Choice):
                control.Append("one")  # GTK does not let the cursor into an empty one
        self.dialog.Show()
        settle()
        tools = linux_accessibility.toolkit()
        assert tools is not None
        for control in made:
            control.SetFocus()
            settle()
            # GTK's own word for where the cursor went, exposed through AT-SPI.
            name = tools.get_name(tools.accessible(tools.focused(int(self.dialog.GetGtkWidget())))).decode()
            self.assertEqual(name, f"My {type(control).__name__}")

    @unittest.skipUnless(sys.platform == "linux", "GTK is only on Linux")
    def test_a_drop_down_box_keeps_its_words(self):
        """Orca gets the name of a drop-down box from the words whose Alt key goes to it."""
        words = wx.StaticText(self.dialog, label="&Colours")
        made = wx.Choice(self.dialog, choices=["one", "two"])
        self.dialog.Show()
        settle()
        self.assertFalse(linux_accessibility.aim_key(made))
        goes_to = ctypes.CDLL("libgtk-3.so.0").gtk_label_get_mnemonic_widget
        goes_to.argtypes, goes_to.restype = [ctypes.c_void_p], ctypes.c_void_p
        self.assertEqual(goes_to(int(words.GetGtkWidget())), int(made.GetGtkWidget()))

    @unittest.skipUnless(sys.platform == "linux", "GTK is only on Linux")
    def test_the_alt_key_goes_to_visible_tabs(self):
        words = wx.StaticText(self.dialog, label="Wi&ndows")
        wx.ListBox(self.dialog, choices=["one", "two"])
        tabs = wx.Notebook(self.dialog, name="Windows")
        self.dialog.Show()
        settle()
        tools = linux_accessibility.toolkit()
        assert tools is not None
        self.assertTrue(linux_accessibility.aim_key(tabs))
        goes_to = ctypes.CDLL("libgtk-3.so.0").gtk_label_get_mnemonic_widget
        goes_to.argtypes, goes_to.restype = [ctypes.c_void_p], ctypes.c_void_p
        self.assertEqual(goes_to(int(words.GetGtkWidget())), int(tabs.GetGtkWidget()))

    @unittest.skipUnless(sys.platform == "linux", "GTK is only on Linux")
    def test_the_alt_key_goes_into_the_list(self):
        words = wx.StaticText(self.dialog, label="&Messages")
        made = wx.ListBox(self.dialog, choices=["one", "two"])
        self.dialog.Show()
        settle()
        tools = linux_accessibility.toolkit()
        assert tools is not None
        self.assertTrue(linux_accessibility.aim_key(made))
        goes_to = ctypes.CDLL("libgtk-3.so.0").gtk_label_get_mnemonic_widget
        goes_to.argtypes, goes_to.restype = [ctypes.c_void_p], ctypes.c_void_p
        self.assertEqual(goes_to(int(words.GetGtkWidget())), tools.focusable(int(made.GetGtkWidget())))


class KeptToYourselfTests(unittest.TestCase):
    @unittest.skipIf(sys.platform == "win32", "Windows keeps the folder to you already")
    def test_nobody_else_may_look_in_the_folder(self):
        folder = Path(tempfile.mkdtemp(dir=support.TEST_APPDATA)) / "SimpleIRC"
        folder.mkdir(mode=0o755)
        with mock.patch.object(paths, "data_folder", return_value=folder):
            paths.keep_to_yourself()
        self.assertEqual(folder.stat().st_mode & 0o777, 0o700)

    def test_windows_is_left_alone(self):
        with on("win32"), mock.patch.object(paths, "data_folder") as folder:
            paths.keep_to_yourself()
        folder.assert_not_called()


class OtherWordsTests(unittest.TestCase):
    def test_programs_of_every_system_are_warned_about(self):
        for name in ("setup.exe", "install.sh", "Game.AppImage", "thing.deb", "App.dmg", "run.command"):
            self.assertIn("can run programs", dcc.risky_note(name), name)
        self.assertIn("programs inside", dcc.risky_note("stuff.tar.gz"))
        self.assertEqual(dcc.risky_note("notes.txt"), "")

    def test_no_windows_words_on_linux(self):
        with on("linux"):
            self.assertNotIn("NVDA", key_bindings.refused("Ctrl+Alt+J") or "NVDA")


class LinuxMorseTests(unittest.TestCase):
    def test_plays_with_the_linux_player(self):
        with (
            on("linux"),
            mock.patch.object(sounds, "linux_player", return_value="/usr/bin/paplay"),
            mock.patch("subprocess.Popen") as popen,
        ):
            popen.return_value.__enter__.return_value.poll.return_value = 0
            countdown_moon_morse.Morse.play([(600, 60)], threading.Event())
        program, path = popen.call_args.args[0]
        self.assertEqual(program, "/usr/bin/paplay")
        self.assertTrue(path.endswith("morse.wav"))


class PackCapitalsTests(unittest.TestCase):
    def test_capitals_do_not_matter_on_linux(self):
        folder = Path(tempfile.mkdtemp(dir=support.TEST_APPDATA))
        (folder / "Birds").mkdir()
        (folder / "Birds" / "join.wav").write_bytes(b"RIFF")
        with on("linux"), mock.patch.object(sounds, "sounds_folder", return_value=folder):
            found = sounds.pack_file("birds", "join")
        assert found is not None
        self.assertEqual(found.parent.name, "Birds")


if __name__ == "__main__":
    unittest.main()
