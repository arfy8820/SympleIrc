# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.58: windows too tall for a small screen scroll, on Linux. What they look like
is checked on a real Linux with a small pretend screen; here, that the right windows ask."""

import sys
import unittest
from unittest import mock

import wx

import support  # noqa: F401

from simple_irc.settings.settings_store import DEFAULT_SETTINGS
from simple_irc.ui.server_dialog import ServerDialog
from simple_irc.ui.settings_dialog import SettingsDialog

NO_PARENT: wx.Window = None  # pyright: ignore[reportAssignmentType]


class SmallScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = wx.GetApp() or wx.App()

    def modes(self, platform: str) -> list[int]:
        with mock.patch.object(sys, "platform", platform):
            windows = [
                ServerDialog(NO_PARENT, None, [], "Add server"),
                SettingsDialog(NO_PARENT, DEFAULT_SETTINGS),
            ]
        try:
            return [window.GetLayoutAdaptationMode() for window in windows]
        finally:
            for window in windows:
                window.Destroy()

    def test_linux_scrolls(self):
        self.assertEqual(self.modes("linux"), [wx.DIALOG_ADAPTATION_MODE_ENABLED] * 2)

    def test_windows_is_unchanged(self):
        self.assertEqual(self.modes("win32"), [wx.DIALOG_ADAPTATION_MODE_DEFAULT] * 2)

    @unittest.skipUnless(sys.platform == "linux", "needs Linux")
    def test_ok_is_on_show(self):
        """A server window taller than the screen still has its OK button inside it."""
        dialog = ServerDialog(NO_PARENT, None, [], "Add server")
        try:
            dialog.Show()
            for _ in range(10):
                wx.Yield()
                wx.MilliSleep(15)
            button = dialog.FindWindow(wx.ID_OK)
            bottom = button.GetScreenPosition().y + button.GetSize().height
            self.assertGreater(button.GetSize().height, 10)
            self.assertLessEqual(bottom, dialog.GetScreenPosition().y + dialog.GetSize().height)
        finally:
            dialog.Destroy()


if __name__ == "__main__":
    unittest.main()
