# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The message list follows the chat on the screen (release 9.68.2). Before, new messages went
below the bottom of the list, out of sight, until you scrolled down with the mouse.

Only the picture moves: never the cursor, and never the line you are on, so a screen reader
reads the list exactly as it did. While the cursor is in the list it does not scroll at all.
If you scrolled up to read, it stays there, until you scroll back down, send a message or go
to another window."""

from __future__ import annotations

import wx


class ListFollow:
    def __init__(self, listbox: wx.ListBox) -> None:
        self.listbox = listbox
        self.left_at = 0  # the top line when this last scrolled: still there if you have not

    def at_end(self) -> bool:
        """Whether the newest line shows, or you have not scrolled since it last did."""
        top = self.listbox.GetTopItem()
        if top == wx.NOT_FOUND:
            return True  # an empty list
        page = self.listbox.GetCountPerPage()
        return top >= self.left_at or (page > 0 and top + page >= self.listbox.GetCount())

    def to_end(self) -> None:
        """Show the newest line, unless the cursor is in the list."""
        count = self.listbox.GetCount()
        if not count:
            return
        if wx.Window.FindFocus() is self.listbox:
            self.left_at = max(self.listbox.GetTopItem(), 0)  # catches up once you leave the list
            return
        self.listbox.SetFirstItem(count - 1)  # as far down as it goes: the last line at the bottom
        self.left_at = max(self.listbox.GetTopItem(), 0)
