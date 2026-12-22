# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The window opens as big as you left it (release 9.68.2), or filling the screen if it did
then. Only its size is kept, never where it was, so it can never open off the screen."""

from __future__ import annotations

from typing import TYPE_CHECKING

import wx

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

USUAL = (700, 500)
SMALLEST = (400, 300)


def restore(frame: MainFrame) -> None:
    """Starting: the size you left, made to fit this screen."""
    settings = frame.settings
    if len(settings.window_size) == 2:
        number = wx.Display.GetFromWindow(frame)
        screen = wx.Display(max(number, 0)).GetClientArea()
        width, height = frame.FromDIP(wx.Size(*settings.window_size))
        least = frame.FromDIP(wx.Size(*SMALLEST))
        frame.SetSize(
            (min(max(width, least.width), screen.width), min(max(height, least.height), screen.height))
        )
    if settings.window_maximized:
        frame.Maximize()


def remember(frame: MainFrame) -> None:
    """Closing: keep the size, if you changed it. Not of a window that is only a taskbar button."""
    if frame.IsIconized():
        return
    settings = frame.settings
    full = frame.IsMaximized()
    size = settings.window_size
    if not full:
        now = frame.ToDIP(frame.GetSize())
        if (now.width, now.height) != (size or USUAL):
            size = (now.width, now.height)
    if (size, full) != (settings.window_size, settings.window_maximized):
        frame.change_settings(window_size=size, window_maximized=full)
