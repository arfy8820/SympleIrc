# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.49.3, from a check of the code: places in the typing box after an emoji,
and a Downloads folder that was moved or has another name."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import wx

import support  # noqa: F401  (finds the program)

from simple_irc.network import dcc
from simple_irc.settings import paths
from simple_irc.ui.typing_box import TypingBox, from_box, to_box
from simple_irc.ui.windows_spelling import WindowsSpelling

PARTY = "\U0001f389"


class PlaceTests(unittest.TestCase):
    def test_counting(self):
        text = f"a{PARTY}b{PARTY}"
        self.assertEqual([to_box(text, n) for n in range(5)], [0, 1, 3, 4, 6])
        self.assertEqual([from_box(text, n) for n in (0, 1, 3, 4, 6, 99)], [0, 1, 2, 3, 4, 4])
        self.assertEqual(to_box(text, -1), -1)

    def test_the_box_counts_characters(self):
        app = wx.GetApp() or wx.App()
        frame = wx.Frame(None)
        self.addCleanup(frame.Destroy)
        box = TypingBox(frame)
        text = f"{PARTY}{PARTY} hello teh"
        box.SetValue(text)
        box.SetInsertionPointEnd()
        self.assertEqual(box.GetInsertionPoint(), len(text))
        box.SetInsertionPoint(3)
        self.assertEqual(box.GetInsertionPoint(), 3)
        box.SetSelection(3, 8)
        self.assertEqual((box.GetSelection(), box.GetStringSelection()), ((3, 8), "hello"))
        box.SetSelection(-1, -1)
        self.assertEqual(box.GetStringSelection(), text)
        self.assertIsNotNone(app)

    @unittest.skipUnless(sys.platform == "win32", "Windows' own spell checker")
    def test_spelling_after_an_emoji(self):
        checker = WindowsSpelling()
        if not checker.ready:
            self.skipTest(checker.problem)
        text = f"{PARTY}{PARTY} hello teh weather definately"
        self.assertEqual([m.word(text) for m in checker.check(text)], ["teh", "definately"])


class DownloadsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        names = {"USERPROFILE": folder.name, "HOME": folder.name, "XDG_CONFIG_HOME": folder.name}
        patch = mock.patch.dict(os.environ, names)
        patch.start()
        self.addCleanup(patch.stop)

    def test_where_the_system_says(self):
        which = {"win32": "windows_downloads", "linux": "linux_downloads"}.get(sys.platform)
        if which is None:
            self.assertEqual(paths.your_downloads(), self.home / "Downloads")
            return
        moved = self.home / "Elsewhere"
        usual = self.home / "Downloads"
        for told, expected in (
            (str(moved), moved),
            ("", usual),
            ("Elsewhere", usual),
            ("\\\\pc\\share", usual),
            (str(self.home), usual),
        ):
            with self.subTest(told=told), mock.patch.object(paths, which, return_value=told):
                self.assertEqual(paths.your_downloads(), expected)
        with mock.patch.object(paths, which, side_effect=OSError):
            self.assertEqual(paths.your_downloads(), usual)

    def test_a_folder_already_there_goes_on_being_used(self):
        moved, usual = self.home / "Elsewhere", self.home / "Downloads" / "SimpleIRC"
        with mock.patch.object(dcc, "your_downloads", return_value=moved):
            self.assertEqual(dcc.downloads_folder(), moved / "SimpleIRC")
            usual.mkdir(parents=True)
            self.assertEqual(dcc.downloads_folder(), usual)

    def test_the_linux_file(self):
        with self.assertRaises(OSError):
            paths.linux_downloads()
        file = self.home / "user-dirs.dirs"
        for line, expected in (
            (
                'XDG_DOWNLOAD_DIR="$HOME/T\u00e9l\u00e9chargements"',
                f"{Path.home()}/T\u00e9l\u00e9chargements",
            ),
            ('XDG_DOWNLOAD_DIR="/data/in"', "/data/in"),
            ('XDG_MUSIC_DIR="$HOME/Music"', ""),
        ):
            file.write_text(f"# a note\n{line}\n", encoding="utf-8")
            self.assertEqual(paths.linux_downloads(), expected)

    @unittest.skipUnless(sys.platform == "win32", "the Windows registry")
    def test_windows_says(self):
        self.assertTrue(Path(paths.windows_downloads()).is_absolute())


if __name__ == "__main__":
    unittest.main()
