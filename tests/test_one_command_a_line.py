# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The server's window asks about two commands on one line (release 9.42)."""

import unittest
from unittest import mock

import wx

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.settings.settings_store import ServerProfile
from simple_irc.ui.server_dialog import ServerDialog, command_in_channels, joined_up
from simple_irc.ui.typing_box import USES_UTF16_OFFSETS, from_box
from test_window import WindowTestCase

ONE_LINE = "/mode Apple +i\n/join #game /msg bot login me secret"


class FindingTests(unittest.TestCase):
    def test_two_on_one_line(self):
        self.assertEqual(joined_up("/join #game /msg bot hi"), (0, 12, "/join", "/msg"))
        self.assertEqual(joined_up(ONE_LINE), (1, 12, "/join", "/msg"))

    def test_nothing_wrong(self):
        for text in ("", "/join #game\n/msg bot login me", "/msg bot see /home/me and 1/2", " /join #a"):
            with self.subTest(text):
                self.assertIsNone(joined_up(text))

    def test_a_command_in_the_channels(self):  # release 9.49.4
        self.assertEqual(command_in_channels("#idlerpg/msg"), (8, 12, "/msg"))
        self.assertEqual(command_in_channels("#a, #b /MSG bot hi, #c"), (7, 18, "/MSG"))
        for text in ("", "#linux, #secret pass", "#a/b", "#a/msgs", "#msg", "#home/msg/x"):
            with self.subTest(text):
                self.assertIsNone(command_in_channels(text))


class AskingTests(WindowTestCase):
    def press_ok(self, commands, answer=wx.NO, channels=""):
        """Press OK with these commands. Returns the window, and what it asked."""
        profile = ServerProfile(
            name="Mine", server="irc.mine.net", channels=channels, connect_commands=commands
        )
        dialog = ServerDialog(None, profile, [], "Edit server")  # pyright: ignore[reportArgumentType]
        self.addCleanup(dialog.Destroy)
        with mock.patch("wx.MessageBox", return_value=answer) as box:
            dialog.on_ok(mock.Mock())
        return dialog, [call.args[0] for call in box.call_args_list]

    def test_no_goes_to_the_second_command(self):
        dialog, asked = self.press_ok(ONE_LINE)
        self.assertEqual(len(asked), 1)
        self.assertNotIn("secret", asked[0])
        self.assertIsNone(dialog.result, "still open")
        dialog.commands_box.WriteText("\n")  # as Enter does
        lines = [line.strip() for line in dialog.commands_box.GetValue().splitlines()]
        self.assertEqual(lines, ["/mode Apple +i", "/join #game", "/msg bot login me secret"])

    def test_an_emoji_before_it_does_not_move_the_place(self):  # release 9.49.4
        first = "/msg bot \U0001f389"
        join = "/join #\U0001f389\U0001f389"
        dialog, _asked = self.press_ok(f"{first}\n{join} /msg bot hi")
        dialog.commands_box.WriteText("\n")
        lines = [line.strip() for line in dialog.commands_box.GetValue().splitlines()]
        self.assertEqual(lines, [first, join, "/msg bot hi"])

    def test_yes_saves_it_anyway(self):
        dialog, _asked = self.press_ok(ONE_LINE, answer=wx.YES)
        assert dialog.result is not None
        self.assertEqual(dialog.result.connect_commands, ONE_LINE)

    def test_a_command_in_the_channels_is_selected(self):  # release 9.49.4
        for before in ("#idlerpg", "#\U0001f389\U0001f389"):
            command = "/msg bot login me secret"
            text = f"{before}{command}, #b"
            dialog, asked = self.press_ok("", channels=text)
            self.assertEqual(len(asked), 1)
            self.assertNotIn("secret", asked[0])
            self.assertIsNone(dialog.result, "still open")
            start, end = dialog.channels_box.GetSelection()
            if USES_UTF16_OFFSETS:
                start, end = from_box(text, start), from_box(text, end)
            self.assertEqual((start, end), (len(before), len(before + command)))

    def test_a_channel_really_called_that(self):
        dialog, _asked = self.press_ok("", answer=wx.YES, channels="#idlerpg/msg")
        assert dialog.result is not None
        self.assertEqual(dialog.result.channels, "#idlerpg/msg")

    def test_one_a_line_is_not_asked_about(self):
        dialog, asked = self.press_ok("/join #game\n/msg bot login me")
        self.assertEqual(asked, [])
        self.assertIsNotNone(dialog.result)


if __name__ == "__main__":
    unittest.main()
