# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Enter in the main window's lists (release 9.41).

Windows keeps Enter for a window's main button, even when there is none, so a list
never hears about it unless it asks for every key. Asking for every key brings Tab
too, so Tab is passed on here, to move between the lists and boxes as before."""

from __future__ import annotations

import sys

import wx


def ask_for_enter(control: wx.Window) -> None:
    """Have Windows give control the Enter key. Its key handler must call moved_on."""
    if sys.platform == "win32":
        control.SetWindowStyleFlag(control.GetWindowStyleFlag() | wx.WANTS_CHARS)


def moved_on(event: wx.KeyEvent) -> bool:
    """Whether the key was Tab or Shift+Tab in a list that asked for Enter. Then it has
    moved to the next or the previous control, and there is nothing more to do."""
    control = event.GetEventObject()
    if event.GetKeyCode() != wx.WXK_TAB or event.HasModifiers():
        return False
    if not isinstance(control, wx.Window) or not control.HasFlag(wx.WANTS_CHARS):
        return False
    back = event.ShiftDown()
    control.Navigate(wx.NavigationKeyEvent.IsBackward if back else wx.NavigationKeyEvent.IsForward)
    return True
