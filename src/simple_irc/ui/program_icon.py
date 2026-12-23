# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The program's own icon (release 9.68.2): a dark blue speech bubble with a yellow # in it and
a white edge, so it shows on a dark or a light taskbar. It is only a picture: no screen reader
says it, and the window and the tray keep the same names. build_exe.py gives the same file to
SimpleIRC.exe. If the file is missing, everything looks as it did before."""

from __future__ import annotations

from pathlib import Path

import wx

ICON_FILE = Path(__file__).with_name("simple_irc.ico")


def bundle() -> wx.IconBundle | None:
    """The icon in all its sizes, or None if it cannot be read."""
    if not ICON_FILE.is_file():
        return None
    quiet = wx.LogNull()  # a damaged file shows no message
    try:
        found = wx.IconBundle(str(ICON_FILE), wx.BITMAP_TYPE_ICO)
    finally:
        del quiet
    return found if found.GetIconCount() else None


def give(window: wx.TopLevelWindow) -> None:
    """Put the icon on a window, and so on the taskbar."""
    icons = bundle()
    if icons is not None:
        window.SetIcons(icons)


def for_tray(fallback: wx.Icon) -> wx.Icon:
    """The icon in the size the tray uses, or fallback."""
    icons = bundle()
    if icons is None:
        return fallback
    size = wx.SystemSettings.GetMetric(wx.SYS_SMALLICON_X)
    icon = icons.GetIcon((size, size) if size > 0 else (16, 16))
    return icon if icon.IsOk() else fallback
