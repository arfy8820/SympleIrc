# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.21: fonts for parts of the window (/fonts, Fonts in the File menu)."""

import sys
from unittest import mock

import wx

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.settings.settings_store import DEFAULT_SETTINGS, settings_from_data
from simple_irc.ui import fonts
from test_window import WindowTestCase, settle


def face():
    """A font this computer has: not every Linux has Arial."""
    return (
        wx.SystemSettings.GetFont(wx.SYS_DEFAULT_GUI_FONT).GetFaceName()
        if sys.platform == "linux"
        else "Arial"
    )


def big_font():
    return wx.Font(wx.FontInfo(20).FaceName(face()).Bold())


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
            self.assertEqual(
                dialog.part_list.GetString(1).lower(), f"people list: {face().lower()}, 20 points, bold"
            )
            self.assertEqual(dialog.part_list.GetSelection(), 1)
            with mock.patch.object(fonts, "ask_font", return_value=None):  # cancelled
                dialog.on_choose()
            self.assertIn(face().lower(), dialog.part_list.GetString(1).lower())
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


class TextSizeTests(WindowTestCase):
    """Release 9.22: Control+Shift+Up and Down, /textsize bigger, smaller and normal."""

    def test_bigger_smaller_normal(self):
        self.assertEqual(DEFAULT_SETTINGS.text_zoom, 0)
        usual = self.frame.messages.GetFont().GetPointSize()
        self.frame.commands.handle("/textsize bigger")
        self.assertEqual(self.saved[-1].text_zoom, 2)
        for windows in fonts.controls(self.frame).values():
            for window in windows:
                self.assertEqual(window.GetFont().GetPointSize(), usual + 2)
        settle()
        self.assertIn("2 points bigger than normal", self.speaker.spoken[-1])
        self.frame.commands.handle("/textsize smaller")
        self.frame.commands.handle("/textsize smaller")
        self.assertEqual(self.frame.messages.GetFont().GetPointSize(), usual - 2)
        self.frame.commands.handle("/textsize normal")
        self.assertEqual(self.frame.messages.GetFont().GetPointSize(), usual)
        settle()
        self.assertIn("Text size normal", self.speaker.spoken[-1])
        self.frame.commands.handle("/textsize normal")
        settle()
        self.assertIn("already its normal size", self.speaker.spoken[-1])
        self.frame.commands.handle("/textsize huge")
        settle()
        self.assertIn("Usage: /textsize", self.speaker.spoken[-1])

    def test_with_a_chosen_font(self):
        fonts.set_font(self.frame, "people", big_font())
        self.frame.commands.handle("/textsize bigger")
        self.assertEqual(self.frame.people_list.GetFont().GetPointSize(), 22)
        self.assertIn(face().lower(), self.frame.people_list.GetFont().GetFaceName().lower())

    def test_limits_keys_and_menu(self):
        for _ in range(30):
            self.frame.commands.handle("/textsize bigger")
        self.assertEqual(self.frame.settings.text_zoom, 30)
        settle()
        self.assertIn("as big as it goes", self.speaker.spoken[-1])
        from simple_irc.settings.key_bindings import DEFAULT_KEYS

        keys = {key: command for key, command, _ in DEFAULT_KEYS}
        self.assertEqual(keys["Ctrl+Shift+Up"], "/textsize bigger")
        self.assertEqual(keys["Ctrl+Shift+Down"], "/textsize smaller")
        for command in ("/textsize bigger", "/textsize smaller", "/textsize normal"):
            self.assertIn(command, self.frame.menu_commands.values())

    def test_kept_in_settings(self):
        for raw, kept in ((4, 4), (99, 30), (-99, -6), ("4", 0), (True, 0)):
            self.assertEqual(settings_from_data({"text_zoom": raw}, []).text_zoom, kept)


class ColoursTests(WindowTestCase):
    """Release 9.24: colours of the text (text_colours, /textcolours)."""

    def test_usual_at_first(self):
        self.assertEqual(DEFAULT_SETTINGS.text_colours, "")
        self.assertIsNone(fonts.colours_of(""))

    def test_choose_next_and_usual(self):
        self.frame.commands.handle("/textcolours yellow on black")
        self.assertEqual(self.saved[-1].text_colours, "yellow on black")
        for window in (
            self.frame.messages,
            self.frame.people_list,
            self.frame.input_box,
            self.frame.windows_list,
        ):
            self.assertEqual(window.GetForegroundColour(), wx.Colour(255, 255, 0))
            self.assertEqual(window.GetBackgroundColour(), wx.Colour(0, 0, 0))
        settle()
        self.assertIn("now in yellow on black", self.speaker.spoken[-1])
        self.frame.commands.handle("/textcolours next")
        self.assertEqual(self.frame.settings.text_colours, "green on black")
        self.frame.commands.handle("/textcolours usual")
        self.assertEqual(self.frame.settings.text_colours, "")
        self.frame.commands.handle("/textcolours pink")
        settle()
        self.assertIn("Usage: /textcolours", self.speaker.spoken[-1])

    def test_next_goes_round(self):
        from simple_irc.settings.settings_store import TEXT_COLOURS

        for _ in TEXT_COLOURS:
            self.frame.commands.handle("/textcolours next")
        self.assertEqual(self.frame.settings.text_colours, "")
        self.assertIn("/textcolours next", self.frame.menu_commands.values())

    def test_kept_in_settings(self):
        self.assertEqual(
            settings_from_data({"text_colours": "black on yellow"}, []).text_colours, "black on yellow"
        )
        for wrong in ("pink on blue", 3, None):
            self.assertEqual(settings_from_data({"text_colours": wrong}, []).text_colours, "")
