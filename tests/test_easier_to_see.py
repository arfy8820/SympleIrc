# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.68.2: easier to see, with what a screen reader is given left as it was."""

import unittest
from dataclasses import replace
from unittest import mock

import wx

from support import ROOT

from simple_irc.settings.settings_store import DEFAULT_SETTINGS, settings_from_data
from simple_irc.ui import fonts, program_icon, window_size
from simple_irc.ui.list_follow import ListFollow
from test_window import WindowTestCase, settle


class PretendList:
    """A list 10 lines high, where only scrolling moves the top line."""

    def __init__(self, count: int, top: int = 0) -> None:
        self.count, self.top = count, top

    def GetCount(self) -> int:  # noqa: N802
        return self.count

    def GetTopItem(self) -> int:  # noqa: N802
        return self.top if self.count else wx.NOT_FOUND

    def GetCountPerPage(self) -> int:  # noqa: N802
        return 10

    def SetFirstItem(self, index: int) -> None:  # noqa: N802
        self.top = max(min(index, self.count - 10), 0)


class FollowTests(unittest.TestCase):
    def add(self, follow: ListFollow, box: PretendList, lines: int = 1) -> None:
        for _ in range(lines):
            at_end = follow.at_end()
            box.count += 1
            if at_end:
                follow.to_end()

    def make(self) -> tuple[ListFollow, PretendList]:
        box = PretendList(0)
        return ListFollow(box), box  # pyright: ignore[reportArgumentType]

    def test_new_lines_stay_in_sight(self):
        follow, box = self.make()
        self.add(follow, box, 50)
        self.assertEqual(box.top, 40)

    def test_scrolled_up_stays_there(self):
        follow, box = self.make()
        self.add(follow, box, 50)
        box.top = 5
        self.add(follow, box, 5)
        self.assertEqual(box.top, 5)
        box.top = 45  # scrolled back down
        self.add(follow, box)
        self.assertEqual(box.top, 46)

    def test_still_while_the_cursor_is_in_it(self):
        follow, box = self.make()
        self.add(follow, box, 50)
        with mock.patch.object(wx.Window, "FindFocus", return_value=box):
            self.add(follow, box, 20)
            self.assertEqual(box.top, 40)
        self.add(follow, box)  # left the list: it catches up
        self.assertEqual(box.top, 61)


class SameForScreenReadersTests(WindowTestCase):
    def test_following_never_chooses_a_line_or_moves_the_cursor(self):
        before = wx.Window.FindFocus()
        with mock.patch.object(self.frame.messages, "SetSelection") as chosen:
            for number in range(60):
                self.frame.append_line(f"line {number}")
            settle()
        chosen.assert_not_called()
        self.assertEqual(self.frame.messages.GetSelection(), wx.NOT_FOUND)
        self.assertIs(wx.Window.FindFocus(), before)

    def test_the_chosen_line_stays_chosen(self):
        for number in range(60):
            self.frame.append_line(f"line {number}")
        self.frame.messages.SetSelection(3)
        text = self.frame.messages.GetStringSelection()
        self.frame.append_line("one more")
        settle()
        self.assertEqual(self.frame.messages.GetStringSelection(), text)

    def test_names_and_words_are_the_same_at_any_size_and_colour(self):
        frame = self.frame

        def given() -> list[tuple[str, str, str]]:
            parts = [w for windows in fonts.controls(frame).values() for w in windows]
            return [(type(w).__name__, w.GetName(), w.GetLabel()) for w in [*fonts.labels(frame), *parts]]

        before = given()
        for _ in range(15):
            frame.commands.handle("/textsize bigger")
        frame.commands.handle("/textcolours yellow on black")
        settle()
        self.assertEqual(given(), before)

    def test_the_message_list_has_no_sideways_scroll_bar(self):
        # On Windows it changes what Left and Right do in the list.
        self.assertFalse(self.frame.messages.HasFlag(wx.LB_HSCROLL))


class BigTextTests(WindowTestCase):
    def test_room_for_big_text_and_back(self):
        frame = self.frame
        parts = (frame.window_tabs, frame.windows_list, frame.people_list)
        before = [window.GetMinSize() for window in parts]
        usual = frame.messages_label.GetFont().GetPointSize()
        for _ in range(5):
            frame.commands.handle("/textsize bigger")
        self.assertGreaterEqual(frame.window_tabs.GetMinSize().height, frame.window_tabs.GetCharHeight() + 8)
        self.assertGreater(frame.people_list.GetMinSize().width, before[2].width)
        self.assertEqual(frame.messages_label.GetFont().GetPointSize(), usual + fonts.LABEL_ZOOM)
        frame.commands.handle("/textsize normal")
        self.assertEqual([window.GetMinSize() for window in parts], before)

    def test_colours_go_all_the_way_round(self):
        frame = self.frame
        panel = frame.messages.GetParent()
        usual = panel.GetBackgroundColour()
        frame.commands.handle("/textcolours yellow on black")
        for window in [panel, *fonts.labels(frame)]:
            self.assertEqual(window.GetBackgroundColour(), wx.Colour(0, 0, 0))
        self.assertEqual(frame.messages_label.GetForegroundColour(), wx.Colour(255, 255, 0))
        frame.commands.handle("/textcolours usual")
        self.assertEqual(panel.GetBackgroundColour(), usual)


class WindowSizeTests(WindowTestCase):
    def test_kept_and_put_back(self):
        frame = self.frame
        window_size.remember(frame)
        self.assertEqual(self.saved, [])  # not changed, so nothing to keep
        frame.SetSize(frame.FromDIP(wx.Size(820, 610)))
        window_size.remember(frame)
        self.assertEqual(self.saved[-1].window_size, (820, 610))
        frame.SetSize(frame.FromDIP(wx.Size(700, 500)))
        window_size.restore(frame)
        self.assertEqual(frame.ToDIP(frame.GetSize()), wx.Size(820, 610))

    def test_never_bigger_than_the_screen(self):
        self.frame.settings = replace(self.frame.settings, window_size=(20000, 20000))
        window_size.restore(self.frame)
        screen = wx.Display(max(wx.Display.GetFromWindow(self.frame), 0)).GetClientArea()
        self.assertLessEqual(self.frame.GetSize().width, screen.width)
        self.assertLessEqual(self.frame.GetSize().height, screen.height)

    def test_kept_in_settings(self):
        self.assertEqual(DEFAULT_SETTINGS.window_size, ())
        for raw, kept in (
            ([900, 600], (900, 600)),
            ([900], ()),
            ([True, 600], ()),
            (["900", 600], ()),
            ([5, 600], ()),
            ([900, 10**9], ()),
            (None, ()),
        ):
            with self.subTest(raw):
                self.assertEqual(settings_from_data({"window_size": raw}, []).window_size, kept)


class IconTests(WindowTestCase):
    def test_the_window_has_it(self):
        self.assertTrue(self.frame.GetIcons().GetIconCount())

    def test_missing_file_changes_nothing(self):
        spare = wx.Icon()
        with mock.patch.object(program_icon, "ICON_FILE", ROOT / "nothing.ico"):
            self.assertIsNone(program_icon.bundle())
            self.assertIs(program_icon.for_tray(spare), spare)


class BuildTests(unittest.TestCase):
    def test_sharp_on_large_screens(self):
        import build_exe

        words = build_exe.MANIFEST.read_text(encoding="utf-8")
        self.assertIn(">true</dpiAware>", words)
        self.assertIn('level="asInvoker"', words)  # still asks for no more rights than before
        self.assertTrue(build_exe.ICON.is_file())


if __name__ == "__main__":
    unittest.main()
