"""Release 9.21: fonts for parts of the window (/fonts, Fonts in the File menu)."""

from unittest import mock

import wx

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.settings.settings_store import DEFAULT_SETTINGS, settings_from_data
from simple_irc.ui import fonts
from test_window import WindowTestCase


def big_font():
    return wx.Font(wx.FontInfo(20).FaceName("Arial").Bold())


class FontsTests(WindowTestCase):
    def test_usual_at_first(self):
        self.assertEqual(DEFAULT_SETTINGS.part_fonts, ())
        usual = self.frame.GetFont().GetPointSize()
        for windows in fonts.controls(self.frame).values():
            for window in windows:
                self.assertEqual(window.GetFont().GetPointSize(), usual)

    def test_choose_and_default(self):
        self.assertTrue(fonts.set_font(self.frame, "people", big_font()))
        self.assertEqual(self.frame.people_list.GetFont().GetPointSize(), 20)
        self.assertEqual([p for p, _ in self.saved[-1].part_fonts], ["people"])
        self.assertNotEqual(self.frame.messages.GetFont().GetPointSize(), 20)  # only that part
        fonts.set_font(self.frame, "people", None)
        self.assertEqual(self.saved[-1].part_fonts, ())
        self.assertNotEqual(self.frame.people_list.GetFont().GetPointSize(), 20)

    def test_windows_list_and_tabs(self):
        fonts.set_font(self.frame, "windows", big_font())
        self.assertEqual(self.frame.windows_list.GetFont().GetPointSize(), 20)
        self.assertEqual(self.frame.window_tabs.GetFont().GetPointSize(), 20)

    def test_dialog(self):
        dialog = fonts.FontsDialog(self.frame)
        try:
            self.assertEqual(dialog.part_list.GetString(1), "People list: usual font")
            dialog.part_list.SetSelection(1)
            with mock.patch.object(fonts, "ask_font", return_value=big_font()):
                dialog.on_choose()
            self.assertEqual(dialog.part_list.GetString(1).lower(), "people list: arial, 20 points, bold")
            self.assertEqual(dialog.part_list.GetSelection(), 1)
            with mock.patch.object(fonts, "ask_font", return_value=None):  # cancelled
                dialog.on_choose()
            self.assertIn("arial", dialog.part_list.GetString(1).lower())
            dialog.on_default()
            self.assertEqual(dialog.part_list.GetString(1), "People list: usual font")
        finally:
            dialog.Destroy()

    def test_command_and_menu(self):
        with mock.patch.object(fonts, "open_fonts") as opened:
            self.frame.commands.handle("/fonts")
        opened.assert_called_once()
        self.assertIn("/fonts", self.frame.menu_commands.values())

    def test_kept_in_settings(self):
        raw = [
            ["people", "Arial 14"],
            ["people", "x"],
            ["nope", "y"],
            ["input", ""],
            "z",
            ["messages", "a\nb"],
        ]
        self.assertEqual(settings_from_data({"part_fonts": raw}, []).part_fonts, (("people", "Arial 14"),))
        self.assertEqual(settings_from_data({"part_fonts": 3}, []).part_fonts, ())
        self.assertEqual(fonts.PART_NAMES, ("messages", "people", "input", "windows"))
