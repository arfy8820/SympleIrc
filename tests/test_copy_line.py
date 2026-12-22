# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Copying any line of the message list: Control+C there, and /copyline (release 9.42)."""

import unittest
from unittest import mock

import wx

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.ui import links_support
from test_window import WindowTestCase, settle


class CopyLineTests(WindowTestCase):
    def setUp(self):
        super().setUp()
        self.copied = []
        patch = mock.patch.object(links_support, "copy_to_clipboard", self.copy)
        patch.start()
        self.addCleanup(patch.stop)

    def copy(self, text):
        self.copied.append(text)
        return True

    def on_server_line(self):
        """Go to a line from the server, with a later one after it. Returns what it says."""
        for text in ("They have +c set", "Something else"):
            self.frame.add_message("Server message: " + text)
        settle()
        lines = self.frame.messages.GetStrings()
        index = next(i for i, line in enumerate(lines) if "+c set" in line)
        self.frame.messages.SetSelection(index)
        return lines[index]

    def press(self, code, control=True):
        key = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
        key.SetKeyCode(code)
        key.SetControlDown(control)
        key.SetEventObject(self.frame.messages)
        self.frame.messages.GetEventHandler().ProcessEvent(key)

    def test_control_c(self):
        line = self.on_server_line()
        self.press(ord("C"))
        self.assertEqual(self.copied, [line])
        self.assertEqual(self.speaker.spoken[-1], "Copied: " + line)

    def test_other_keys_copy_nothing(self):
        self.on_server_line()
        self.press(ord("C"), control=False)
        self.press(ord("D"))
        self.assertEqual(self.copied, [])

    def test_the_command(self):
        line = self.on_server_line()
        self.frame.commands.handle("/copyline")
        self.assertEqual(self.copied, [line])

    def test_on_no_line(self):
        self.on_server_line()
        self.frame.messages.SetSelection(wx.NOT_FOUND)
        self.frame.commands.handle("/copyline")
        self.assertEqual(self.copied, [])
        self.assertIn("not on a line", self.speaker.spoken[-1])


if __name__ == "__main__":
    unittest.main()
