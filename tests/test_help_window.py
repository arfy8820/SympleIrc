# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.6: the help in a window, one sentence a line (help_window.py)."""

import unittest
from unittest import mock

import wx

import support  # noqa: F401  (a throwaway settings folder, and the source on the path)

from simple_irc.ui import help_window
from simple_irc.ui.help_window import HelpWindow, help_lines, matching
from simple_irc.ui.typed_commands import HELP
from test_window import WindowTestCase, check_labels, settle


class LineTests(unittest.TestCase):
    def test_one_sentence_a_line(self):
        self.assertEqual(
            help_lines('Control K finds things. Slash help helps! Is it? "Yes" it is.'),
            ["Control K finds things.", "Slash help helps!", "Is it?", '"Yes" it is.'],
        )
        lines = help_lines(HELP)
        self.assertGreater(len(lines), 100)
        self.assertEqual(" ".join(lines), " ".join(HELP.split()))  # nothing lost

    def test_search_every_word(self):
        lines = ["Control B starts bold.", "Slash colour chooses a colour.", "Bold and colour."]
        self.assertEqual(matching(lines, "COLOUR bold"), ["Bold and colour."])
        self.assertEqual(matching(lines, "  "), lines)


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.app = wx.App.Get() or wx.App()
        self.window = HelpWindow(
            None, "Control B starts bold. Slash colour chooses a colour. Bold and colour."
        )
        self.addCleanup(self.window.Destroy)

    def test_it_reads_well(self):
        check_labels(self, self.window)
        self.assertEqual(self.window.help_list.GetCount(), 3)
        self.assertEqual(self.window.list_label.GetLabel(), "&Help: 3 lines")

    def test_searching(self):
        self.window.search_box.SetValue("colour")
        self.assertEqual(self.window.help_list.GetCount(), 2)
        self.assertEqual(self.window.list_label.GetLabel(), "&Help: 2 of 3 lines match")
        self.window.search_box.SetValue("nothing like it")
        self.assertEqual(self.window.list_label.GetLabel(), "&Help: nothing matches")


class CommandTests(WindowTestCase):
    def test_spoken_unless_chosen(self):
        with mock.patch.object(help_window, "open_help") as opened:
            self.frame.commands.handle("/help")
            settle()
            opened.assert_not_called()
            self.assertIn("Slash help window shows this help in a window", self.speaker.spoken[-1])
            self.frame.commands.handle("/help window")
            self.assertEqual(opened.call_count, 1)

    def test_f1_with_the_setting(self):
        from dataclasses import replace

        self.frame.settings = replace(self.frame.settings, help_window=True)
        with mock.patch.object(help_window, "open_help") as opened:
            self.frame.commands.handle("/help")
        self.assertEqual(opened.call_count, 1)

    def test_copy_says_copied(self):
        def copy_it(dialog):
            if isinstance(dialog, HelpWindow):
                with mock.patch.object(help_window, "copy_to_clipboard", return_value=True):
                    dialog.EndModal = lambda code: None  # pyright: ignore[reportAttributeAccessIssue]
                    dialog.copy()
                return wx.ID_OK
            return wx.ID_CANCEL

        with mock.patch.object(self, "show_modal", side_effect=copy_it):
            self.frame.commands.handle("/help window")
        settle()
        self.assertEqual(self.speaker.spoken[-1], "Copied.")


if __name__ == "__main__":
    unittest.main()
