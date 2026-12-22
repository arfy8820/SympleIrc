# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Enter and Tab in the main window's lists (release 9.41, list_keys.py). The keys are
sent as Windows sends them, through its own message queue, because Windows used to
keep Enter for itself: an event handed straight to the list never showed that."""

import ctypes
import sys
import unittest
from dataclasses import replace

import wx

import support  # noqa: F401  (a throwaway settings folder)

from test_people import PeopleTestCase
from test_window import settle

KEY_DOWN, KEY_UP = 0x100, 0x101
ENTER, TAB = 0x0D, 0x09
CONTROL = 0x11


@unittest.skipUnless(sys.platform == "win32", "only Windows keeps Enter for itself")
class RealKeyTests(PeopleTestCase):
    def send(self, control, message, key, detail):
        if sys.platform == "win32":
            handle = ctypes.c_void_p(control.GetHandle())
            ctypes.windll.user32.PostMessageW(handle, message, key, ctypes.c_ssize_t(detail))

    def hold(self, *keys):
        """Have only these keys seem held down, to this program alone. Without this, a key
        you really hold, such as Control to quieten NVDA, joined the one the test presses."""
        if sys.platform == "win32":
            state = (ctypes.c_ubyte * 256)()
            for key in keys:
                state[key] = 0x80
            ctypes.windll.user32.SetKeyboardState(state)

    def press(self, control, key):
        """Press and let go of key in control, the way Windows does."""
        self.hold()
        self.send(control, KEY_DOWN, key, 1)
        self.send(control, KEY_UP, key, 0xC0000001)
        loop = wx.GUIEventLoop()
        with wx.EventLoopActivator(loop):
            for _ in range(10):
                while loop.Pending():
                    loop.Dispatch()
                loop.ProcessIdle()
                wx.MilliSleep(2)
        settle()

    def windows(self, tabs):
        self.frame.settings = replace(self.frame.settings, buffers=True, window_tabs=tabs)
        self.frame.buffers.apply_setting()
        settle()
        return self.frame.window_tabs if tabs else self.frame.windows_list

    def test_enter_talks_privately_if_you_chose_that(self):
        conn = self.sign_in()
        self.frame.settings = replace(self.frame.settings, people_enter_query=True)
        self.choose("carol, voice")
        self.press(self.frame.people_list, ENTER)
        self.assertEqual(conn.channel, "carol")
        self.assertEqual(self.frame.input_box.GetValue(), "")

    def test_enter_puts_the_name_in_the_typing_box(self):
        conn = self.sign_in()
        self.choose("bob, operator")
        self.press(self.frame.people_list, ENTER)
        self.assertEqual(self.frame.input_box.GetValue(), "bob: ")
        self.assertEqual(conn.channel, "#test")

    def test_enter_in_the_windows_list_or_tabs_goes_to_the_typing_box(self):
        self.sign_in()
        for tabs in (False, True):
            with self.subTest(tabs=tabs):
                control = self.windows(tabs)
                control.SetFocus()
                self.press(control, ENTER)
                self.assertIs(wx.Window.FindFocus(), self.frame.input_box)

    def test_tab_still_moves_on(self):
        self.sign_in()
        self.frame.people_list.SetFocus()
        self.press(self.frame.people_list, TAB)
        self.assertIs(wx.Window.FindFocus(), self.frame.input_box)
        for tabs in (False, True):
            with self.subTest(tabs=tabs):
                control = self.windows(tabs)
                control.SetFocus()
                self.press(control, TAB)
                self.assertIs(wx.Window.FindFocus(), self.frame.messages)

    def test_a_key_you_really_hold_does_not_matter(self):
        """Holding Control while the tests ran used to make them fail (release 9.41.2)."""
        self.sign_in()
        self.frame.people_list.SetFocus()
        self.hold(CONTROL)
        self.press(self.frame.people_list, TAB)
        self.assertIs(wx.Window.FindFocus(), self.frame.input_box)

    def test_shift_tab_still_moves_back(self):
        self.sign_in()
        self.frame.people_list.SetFocus()
        key = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
        key.SetKeyCode(wx.WXK_TAB)
        key.SetShiftDown(True)
        key.SetEventObject(self.frame.people_list)
        self.frame.people_list.GetEventHandler().ProcessEvent(key)
        self.assertIs(wx.Window.FindFocus(), self.frame.messages)


if __name__ == "__main__":
    unittest.main()
