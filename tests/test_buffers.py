# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Separate windows (buffers_support.py), in the real window, built hidden.
Off, the program works as it always has; on, each server's status, each
channel and each conversation has its own window, with All messages first."""

import unittest
from dataclasses import replace
from datetime import datetime
from unittest import mock

import wx

import support

from simple_irc.ui.buffers_support import ALL
from simple_irc.ui.shortcuts import wx_key
from test_window import WindowTestCase, settle


class OffTests(WindowTestCase):
    """Separate windows are off unless you switch them on, and then nothing changes."""

    def test_off_by_default(self):
        from simple_irc.settings.settings_store import DEFAULT_SETTINGS

        self.assertFalse(DEFAULT_SETTINGS.buffers)
        self.assertFalse(DEFAULT_SETTINGS.speak_shown_only)

    def test_one_list_with_everything(self):
        self.sign_in()
        self.assertFalse(self.frame.windows_list.IsShown())
        self.assertTrue(any(line.endswith("bob: see https://example.com apple") for line in self.lines()))
        self.assertTrue(any("hello there" in line for line in self.lines()))
        self.frame.commands.handle("/windows")
        settle()
        self.assertIn("Separate windows and tabs are off", self.lines()[-1])

    def test_window_keys_are_not_taken(self):
        entries = []
        with mock.patch.object(wx, "AcceleratorTable", wraps=wx.AcceleratorTable) as table:
            self.frame.shortcuts.apply()
            entries = table.call_args.args[0]
        keys = {(e.GetFlags(), e.GetKeyCode()) for e in entries}
        self.assertNotIn((wx_key("Ctrl+Tab")), keys)
        self.assertNotIn(wx_key("Alt+1"), keys)


class BuffersTestCase(WindowTestCase):
    settings_changes = {"buffers": True}

    def labels(self):
        listbox = self.frame.windows_list
        return [listbox.GetString(i) for i in range(listbox.GetCount())]

    def go(self, name):
        self.frame.commands.handle("/window " + name)
        settle()

    def type_line(self, text):
        self.frame.input_box.SetValue(text)
        self.frame.commands.on_enter(None)  # pyright: ignore[reportArgumentType]
        settle()


class WindowsTests(BuffersTestCase):
    def test_the_windows_list(self):
        self.sign_in()
        self.assertTrue(self.frame.windows_list.IsShown())
        self.assertEqual(self.labels(), ["All messages", "Local status", "Local, #test", "Local, #other"])
        self.assertEqual(self.frame.windows_list.GetSelection(), 0)

    def test_all_messages_is_the_list_as_it_always_was(self):
        self.sign_in()
        self.assertEqual(self.frame.buffers.shown, ALL)
        self.assertTrue(any(line.endswith("bob: see https://example.com apple") for line in self.lines()))
        self.assertTrue(any("hello there" in line for line in self.lines()))

    def test_a_channel_window_shows_only_that_channel(self):
        conn = self.sign_in()
        self.go("#test")
        lines = self.lines()
        self.assertTrue(any(line.endswith("bob: see https://example.com apple") for line in lines))
        self.assertFalse(any("hello there" in line for line in lines))
        self.assertFalse(any("Speech is ready" in line for line in lines))
        self.assertEqual(len(self.frame.line_times), len(lines), "Control+T would give the wrong time")
        self.type_line("hi all")
        self.assertIn("PRIVMSG #test :hi all", conn.sent)
        self.assertTrue(self.lines()[-1].endswith("You: hi all"))

    def test_choosing_a_window_makes_it_where_you_type(self):
        conn = self.sign_in()
        conn.handle_line(":Apple!u@h JOIN #two")
        settle()
        self.go("#test")
        self.assertEqual(conn.channel, "#test")
        self.go("#two")
        self.assertEqual(conn.channel, "#two")
        self.type_line("hello two")
        self.assertIn("PRIVMSG #two :hello two", conn.sent)

    def test_the_windows_list_itself_switches(self):
        self.sign_in()
        listbox = self.frame.windows_list
        listbox.SetSelection(self.labels().index("Local, #test"))
        event = wx.CommandEvent(wx.wxEVT_LISTBOX, listbox.GetId())
        event.SetEventObject(listbox)
        event.SetInt(listbox.GetSelection())
        listbox.GetEventHandler().ProcessEvent(event)
        settle()
        self.assertEqual(self.frame.buffers.shown[1], "#test")
        with mock.patch.object(self.frame.input_box, "SetFocus") as focus:
            key = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
            key.SetKeyCode(wx.WXK_RETURN)
            key.SetEventObject(listbox)
            listbox.GetEventHandler().ProcessEvent(key)
        focus.assert_called_once_with()

    def test_new_messages_are_counted_where_you_are_not(self):
        conn = self.sign_in()
        self.go("#test")
        conn.handle_line(":bob!u@h PRIVMSG #other :one")
        conn.handle_line(":bob!u@h PRIVMSG #other :Apple, two")
        settle()
        self.assertIn("Local, #other, 2 new, 1 mention", self.labels())
        self.assertFalse(any(line[-3:] == "one" for line in self.lines()))
        self.go("#other")
        self.assertIn("Local, #other", self.labels())
        self.assertTrue(self.lines()[-1].endswith("Apple, two"))

    def test_a_reply_goes_to_the_window_you_are_in(self):
        conn = self.sign_in()
        self.go("#test")
        conn.handle_line(":srv 311 Apple carol u h * :Carol Real")
        conn.handle_line(":srv 318 Apple carol :End")
        settle()
        self.assertTrue(any("Carol Real" in line for line in self.lines()))

    def test_status_window(self):
        conn = self.sign_in()
        self.go("Local status")
        self.assertTrue(
            any("Welcome" in line or "Connected" in line for line in self.lines()) or self.lines() == []
        )
        conn.handle_line(":srv NOTICE Apple :server news")
        settle()
        self.assertTrue(self.lines()[-1].endswith("server news"))
        before = list(conn.sent)
        self.type_line("hello?")
        self.assertEqual(conn.sent, before, "chat was sent from a status window")
        self.assertIn("status window", self.lines()[-1])
        self.assertEqual(self.frame.input_box.GetValue(), "hello?")

    def test_going_somewhere_else_takes_you_to_its_window(self):
        conn = self.sign_in()
        self.go("#test")
        self.frame.commands.handle("/query carol")
        settle()
        self.assertEqual(self.frame.buffers.shown, (conn.profile.id, "carol"))
        self.assertTrue(self.lines()[-1].startswith(self.lines()[-1][:6]))
        self.assertTrue(any("Now talking privately with carol" in line for line in self.lines()))
        self.frame.commands.handle("/channel #test")
        settle()
        self.assertEqual(self.frame.buffers.shown, (conn.profile.id, "#test"))

    def test_all_messages_stays_put(self):
        self.sign_in()
        self.frame.commands.handle("/query carol")
        settle()
        self.assertEqual(self.frame.buffers.shown, ALL)

    def test_switching_servers_shows_that_servers_channel_buffer(self):
        self.sign_in()
        other = self.frame.servers.connections[1]
        other.channel = "#room"
        key = (other.profile.id, "#room")
        buffer = self.frame.buffers.buffer(key, "#room")
        buffer.add("A message from Other", datetime.now())

        self.frame.servers.set_active(other)

        self.assertEqual(self.frame.buffers.shown, key)
        self.assertEqual(self.lines()[0], "A message from Other")

    def test_switching_to_server_with_no_channel_shows_its_status_buffer(self):
        other = self.frame.servers.connections[1]
        key = (other.profile.id, "")
        self.frame.buffers.buffer(key).add("Status from Other", datetime.now())

        self.frame.servers.set_active(other)

        self.assertEqual(self.frame.buffers.shown, key)
        self.assertEqual(self.lines()[0], "Status from Other")

    def test_closing_windows(self):
        conn = self.sign_in()
        self.frame.commands.handle("/query carol")
        self.go("carol")
        self.frame.commands.handle("/close")
        settle()
        self.assertNotIn("Local, carol, private", self.labels())
        self.assertEqual(conn.queries, [])
        self.go("#test")
        self.frame.commands.handle("/close")
        settle()
        self.assertIn("Leave it with /part", self.lines()[-1])
        self.assertIn("Local, #test", self.labels())
        self.go("Local status")
        self.frame.commands.handle("/close")
        settle()
        self.assertIn("stays open", self.lines()[-1])

    def test_a_channel_you_left_can_be_closed(self):
        conn = self.sign_in()
        self.go("#test")
        conn.handle_line(":Apple!u@h PART #test")
        settle()
        self.go("#test")
        self.frame.commands.handle("/close")
        settle()
        self.assertNotIn("Local, #test", self.labels())

    def test_slash_windows_lists_them(self):
        self.sign_in()
        self.frame.commands.handle("/windows")
        settle()
        self.assertIn(
            "4 windows: 1, All messages; 2, Local status; 3, Local, #test; 4, Local, #other.",
            self.lines()[-1],
        )
        self.go("9")
        self.assertEqual(self.speaker.spoken[-1], "There are only 4 windows.")  # as Alt+9 says

    def test_finding_searches_the_window_you_are_in(self):
        self.sign_in()
        self.go("#test")
        self.frame.finding.find("hello there")
        settle()
        self.assertEqual(self.speaker.spoken[-1], "Not found: hello there.")  # it is in another window


class KeyTests(BuffersTestCase):
    def press(self, flags, key):
        for entry in self.frame.shortcuts.window_entries:
            if (entry.GetFlags(), entry.GetKeyCode()) == (flags, key):
                self.assertTrue(self.frame.ProcessEvent(wx.CommandEvent(wx.wxEVT_MENU, entry.GetCommand())))
                settle()
                return
        self.fail("no such key")

    def test_control_tab_goes_round(self):
        self.sign_in()
        self.press(*wx_key("Ctrl+Tab"))
        self.assertEqual(self.speaker.spoken[-1], "Local status, " + self.speaker.spoken[-1].split(", ")[-1])
        self.press(*wx_key("Ctrl+Tab"))
        self.assertTrue(self.speaker.spoken[-1].startswith("Local, #test, "))
        self.press(*wx_key("Ctrl+Shift+Tab"))
        self.press(*wx_key("Ctrl+Shift+Tab"))
        self.assertEqual(self.speaker.spoken[-1], "All messages")
        self.press(*wx_key("Ctrl+Shift+Tab"))
        self.assertTrue(self.speaker.spoken[-1].startswith("Local, #other"))

    def test_alt_numbers(self):
        self.sign_in()
        self.press(*wx_key("Alt+3"))
        self.assertEqual(self.frame.buffers.shown[1], "#test")
        self.press(*wx_key("Alt+9"))
        self.assertEqual(self.speaker.spoken[-1], "There are only 4 windows.")
        self.press(*wx_key("Alt+1"))
        self.assertEqual(self.frame.buffers.shown, ALL)

    def test_the_keys_are_switched_on(self):
        with mock.patch.object(wx, "AcceleratorTable", wraps=wx.AcceleratorTable) as table:
            self.frame.shortcuts.apply()
        keys = {(e.GetFlags(), e.GetKeyCode()) for e in table.call_args.args[0]}
        self.assertIn((wx_key("Ctrl+Tab")), keys)
        self.assertIn(wx_key("Alt+9"), keys)


class SpeechTests(BuffersTestCase):
    def test_every_window_is_spoken_by_default(self):
        conn = self.sign_in()
        self.go("#test")
        conn.handle_line(":bob!u@h PRIVMSG #other :elsewhere")
        settle()
        self.assertTrue(self.speaker.spoken[-1].endswith("elsewhere"))

    def test_only_the_window_you_are_in(self):
        conn = self.sign_in()
        self.frame.settings = replace(self.frame.settings, speak_shown_only=True)
        self.go("#test")
        conn.handle_line(":bob!u@h PRIVMSG #other :elsewhere")
        conn.handle_line(":bob!u@h PRIVMSG #test :right here")
        conn.handle_line(":bob!u@h PRIVMSG #other :Apple, look")
        conn.handle_line(":dave!u@h PRIVMSG Apple :psst")
        settle()
        spoken = " | ".join(self.speaker.spoken)
        self.assertNotIn("elsewhere", spoken)
        self.assertIn("right here", spoken)
        self.assertIn("Apple, look", spoken)
        self.assertIn("psst", spoken)

    def test_all_messages_speaks_everything(self):
        conn = self.sign_in()
        self.frame.settings = replace(self.frame.settings, speak_shown_only=True)
        conn.handle_line(":bob!u@h PRIVMSG #other :elsewhere")
        settle()
        self.assertTrue(self.speaker.spoken[-1].endswith("elsewhere"))


class SettingTests(BuffersTestCase):
    def test_switching_off_goes_back_to_one_list(self):
        self.sign_in()
        self.go("#test")
        self.frame.settings = replace(self.frame.settings, buffers=False)
        self.frame.buffers.apply_setting()
        settle()
        self.assertEqual(self.frame.buffers.shown, ALL)
        self.assertFalse(self.frame.windows_list.IsShown())
        self.assertTrue(any("hello there" in line for line in self.lines()))

    def test_every_command_with_windows_on(self):
        self.sign_in()
        for command in sorted(support.typed_command_names() - {"quit"}):
            for argument in ("", "x", "#test", "1", "Local status", "carol"):
                with self.subTest(command=command, argument=argument):
                    self.frame.commands.handle(f"/{command} {argument}".strip())
                    settle()
                    self.assertEqual(self.raised, [])
                    self.assertEqual(self.errors.records, [])

    def test_window_labels_with_windows_on(self):
        from test_window import alt_key, check_labels

        check_labels(self, self.frame, extra_keys=[alt_key(self.frame.GetMenuBar().GetMenuLabel(0))])


if __name__ == "__main__":
    unittest.main()


class WindowTabsTests(BuffersTestCase):
    """Release 9.8: the separate windows as tabs, if you chose that."""

    settings_changes = {"buffers": True, "window_tabs": True}

    def tabs(self):
        tabs = self.frame.window_tabs
        return [tabs.GetPageText(i) for i in range(tabs.GetPageCount())]

    def test_linux_alt_n_and_alt_t_focus_the_visible_panes(self):
        self.sign_in()
        with (
            mock.patch("simple_irc.ui.shortcuts.sys.platform", "linux"),
            mock.patch.object(wx, "AcceleratorTable", wraps=wx.AcceleratorTable) as table,
        ):
            self.frame.shortcuts.apply()
        keys = {(entry.GetFlags(), entry.GetKeyCode()) for entry in table.call_args.args[0]}
        self.assertIn((wx.ACCEL_ALT, ord("N")), keys)
        self.assertIn((wx.ACCEL_ALT, ord("T")), keys)

    def test_tabs_instead_of_the_list(self):
        self.sign_in()
        self.assertTrue(self.frame.window_tabs.IsShown())
        self.assertFalse(self.frame.windows_list.IsShown())
        self.assertEqual(self.tabs(), ["All messages", "Local status", "Local, #test", "Local, #other"])
        self.assertEqual(self.frame.window_tabs.GetSelection(), 0)
        self.assertEqual(self.frame.window_tabs.GetName(), "Windows")

    def test_moving_elsewhere_moves_the_tab(self):
        self.sign_in()
        self.go("#test")
        self.assertEqual(self.frame.window_tabs.GetSelection(), self.tabs().index("Local, #test"))

    def test_choosing_a_tab_switches(self):
        self.sign_in()
        index = self.tabs().index("Local, #test")
        event = wx.BookCtrlEvent(wx.wxEVT_NOTEBOOK_PAGE_CHANGED, self.frame.window_tabs.GetId())
        event.SetSelection(index)
        event.SetEventObject(self.frame.window_tabs)
        self.frame.window_tabs.GetEventHandler().ProcessEvent(event)
        settle()
        self.assertEqual(self.frame.buffers.shown[1], "#test")

    def test_tab_pages_take_no_focus(self):
        self.sign_in()
        tabs = self.frame.window_tabs
        for index in range(tabs.GetPageCount()):
            self.assertFalse(tabs.GetPage(index).AcceptsFocusFromKeyboard())

    def test_changing_tabs_leaves_the_cursor_where_it_was(self):
        """Release 9.28: on Windows a tab change moves the cursor onto the tabs; it goes back."""
        self.sign_in()
        frame = self.frame
        focus = [frame.input_box, frame.window_tabs]
        with (
            mock.patch.object(wx.Window, "FindFocus", side_effect=focus),
            mock.patch.object(frame.input_box, "SetFocus") as set_focus,
        ):
            frame.set_window_tabs(self.tabs() + ["Local, #new"], 1)
        set_focus.assert_called_once()

    def test_cursor_on_the_tab_page_goes_back(self):
        """Release 9.34: Windows can put the cursor on the tab's empty page instead."""
        self.sign_in()
        frame = self.frame
        focus = [frame.input_box, frame.window_tabs.GetPage(0)]
        with (
            mock.patch.object(wx.Window, "FindFocus", side_effect=focus),
            mock.patch.object(frame.input_box, "SetFocus") as set_focus,
        ):
            frame.set_window_tabs(self.tabs(), 2)
        set_focus.assert_called_once()

    def test_on_the_tabs_the_cursor_stays(self):
        self.sign_in()
        frame = self.frame
        focus = [frame.window_tabs, frame.window_tabs]
        with (
            mock.patch.object(wx.Window, "FindFocus", side_effect=focus),
            mock.patch.object(frame.input_box, "SetFocus") as set_focus,
        ):
            frame.set_window_tabs(self.tabs(), 2)
        set_focus.assert_not_called()

    def test_on_without_separate_windows_ticked(self):
        """Release 9.11: the tabs choice on its own turns separate windows on."""
        self.sign_in()
        self.frame.settings = replace(self.frame.settings, buffers=False)
        self.frame.buffers.apply_setting()
        self.assertTrue(self.frame.buffers.enabled)
        self.assertTrue(self.frame.window_tabs.IsShown())
        self.assertFalse(self.frame.windows_list.IsShown())
        self.go("#test")
        self.assertEqual(self.frame.window_tabs.GetSelection(), self.tabs().index("Local, #test"))

    def test_both_off(self):
        self.sign_in()
        self.frame.settings = replace(self.frame.settings, buffers=False, window_tabs=False)
        self.frame.buffers.apply_setting()
        self.assertFalse(self.frame.buffers.enabled)
        self.assertFalse(self.frame.window_tabs.IsShown())
        self.assertFalse(self.frame.windows_list.IsShown())


class WindowTabsOffTests(BuffersTestCase):
    def test_the_list_as_before(self):
        self.sign_in()
        self.assertTrue(self.frame.windows_list.IsShown())
        self.assertFalse(self.frame.window_tabs.IsShown())


class CloseWindowTests(BuffersTestCase):
    """Release 9.9: Control+F4 closes the window you are in, as a tab closes."""

    def test_the_key(self):
        from simple_irc.settings.key_bindings import DEFAULT_KEYS

        self.assertIn(("Ctrl+F4", "/closewindow", ""), DEFAULT_KEYS)

    def test_a_channel_is_left_then_closed(self):
        conn = self.sign_in()
        self.go("#test")
        conn.sent.clear()
        self.frame.commands.handle("/closewindow")
        settle()
        self.assertEqual(conn.sent, ["PART #test"])
        self.assertIn("Local, #test", self.labels())  # not until the server says so
        conn.handle_line(":Apple!u@h PART #test")
        settle()
        self.assertNotIn("Local, #test", self.labels())
        self.assertNotEqual(self.frame.buffers.shown[1], "#test")

    def test_leaving_another_way_keeps_the_window(self):
        conn = self.sign_in()
        self.go("#test")
        conn.handle_line(":Apple!u@h PART #test")
        settle()
        self.assertIn("Local, #test", self.labels())

    def test_a_private_conversation_is_ended(self):
        conn = self.sign_in()
        conn.handle_line(":bob!u@h PRIVMSG Apple :hi")
        settle()
        self.go("bob")
        self.frame.commands.handle("/closewindow")
        settle()
        self.assertFalse(any(label.startswith("Local, bob") for label in self.labels()))
        self.assertIsNone(conn.find_place("bob"))

    def test_all_messages_and_status_stay(self):
        conn = self.sign_in()
        conn.sent.clear()
        self.frame.commands.handle("/closewindow")
        settle()
        self.assertEqual(self.speaker.spoken[-1], "All messages stays open.")
        self.go("Local status")
        self.frame.commands.handle("/closewindow")
        settle()
        self.assertIn("Local status", self.labels())
        self.assertEqual(conn.sent, [])


class CloseWindowOffTests(WindowTestCase):
    def test_says_what_it_needs(self):
        self.frame.commands.handle("/closewindow")
        settle()
        self.assertIn("set Separate windows or tabs to Yes", self.speaker.spoken[-1])


class NoLineCountTests(KeyTests):
    """Release 9.10: moving to a window can leave out how many lines it has."""

    settings_changes = {"buffers": True, "no_line_count": True}

    def test_control_tab_goes_round(self):
        self.sign_in()
        self.press(*wx_key("Ctrl+Tab"))
        self.assertEqual(self.speaker.spoken[-1], "Local status")
        self.press(*wx_key("Ctrl+Tab"))
        self.assertEqual(self.speaker.spoken[-1], "Local, #test")


class TabsAloneKeyTests(KeyTests):
    """Release 9.11: with only the tabs choice ticked, Control+Tab and the rest work."""

    settings_changes = {"buffers": False, "window_tabs": True}

    def test_the_setting(self):
        from simple_irc.settings.settings_store import DEFAULT_SETTINGS

        self.assertFalse(DEFAULT_SETTINGS.separate_windows)
        self.assertTrue(self.frame.settings.separate_windows)


class HideAllTests(BuffersTestCase):
    """Release 9.27: with separate windows, All messages can be left out."""

    settings_changes = {"buffers": True, "hide_all_messages": True}

    def test_off_at_first(self):
        from simple_irc.settings.settings_store import DEFAULT_SETTINGS

        self.assertFalse(DEFAULT_SETTINGS.hide_all_messages)

    def test_left_out_of_the_list(self):
        self.sign_in()
        names = [label.split(", 1 ")[0] for label in self.labels()]
        self.assertEqual(names, ["Local status", "Local, #test", "Local, #other"])
        self.assertNotEqual(self.frame.buffers.shown, ALL, "a real window is shown instead")
        self.assertNotEqual(self.frame.windows_list.GetSelection(), wx.NOT_FOUND)
        self.frame.commands.handle("/window 1")
        settle()
        self.assertTrue(self.speaker.spoken[-1].startswith("Local status"))

    def test_control_tab_never_reaches_it(self):
        self.sign_in()
        seen = set()
        for _ in range(5):
            self.frame.buffers.step(1)
            seen.add(self.frame.buffers.shown)
        self.assertNotIn(ALL, seen)
        self.assertEqual(len(seen), 3)

    def test_closing_the_first_window_goes_to_the_next(self):
        self.sign_in()
        self.frame.commands.handle("/query carol")
        settle()
        buffers = self.frame.buffers
        first = buffers.ordered()[0].key
        buffers.forget(first)
        self.assertNotEqual(buffers.shown, first)
        self.assertNotEqual(buffers.shown, ALL)
        self.assertNotIn(first, buffers.others)

    def test_switching_it_off_brings_it_back(self):
        self.sign_in()
        self.frame.settings = replace(self.frame.settings, hide_all_messages=False)
        self.frame.buffers.apply_setting()
        self.assertEqual(self.labels()[0], "All messages")

    def test_switching_it_on_leaves_all_messages(self):
        self.frame.settings = replace(self.frame.settings, hide_all_messages=False)
        self.sign_in()
        self.assertEqual(self.frame.buffers.shown, ALL)
        self.frame.settings = replace(self.frame.settings, hide_all_messages=True)
        self.frame.buffers.apply_setting()
        self.assertNotEqual(self.frame.buffers.shown, ALL)
        self.assertNotIn("All messages", self.labels())
