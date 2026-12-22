# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Reading and copying the line you are on in a window's list (release 9.12):
What you missed, the conversation window and the chat log lists.

Under the list, "This line in full" (Alt+T) is a read-only box holding the line you
are on, to read word by word or letter by letter and to copy part of. Copy (Alt+P),
or Control+C in the list, copies the whole line and closes the window; the window
that opened it then says "Copied."."""

from __future__ import annotations

import wx

from simple_irc.ui.links_support import copy_to_clipboard


class LineReading:
    """The box and the Copy button for one list in one dialog."""

    def __init__(self, dialog: wx.Dialog, listbox: wx.ListBox, what: str = "line") -> None:
        self.dialog = dialog
        self.listbox = listbox
        self.copied = False  # the line was copied, which closed the window
        self.full_label = wx.StaticText(dialog, label=f"&This {what} in full")
        self.full = wx.TextCtrl(
            dialog,
            style=wx.TE_MULTILINE | wx.TE_READONLY,
            name=f"This {what} in full",
            size=dialog.FromDIP(wx.Size(-1, 60)),
        )
        self.copy_button = wx.Button(dialog, label=f"Co&py this {what}")
        self.copy_button.Bind(wx.EVT_BUTTON, lambda event: self.copy())
        listbox.Bind(wx.EVT_LISTBOX, self.on_chosen)
        listbox.Bind(wx.EVT_KEY_DOWN, self.on_key)

    def add_box(self, sizer: wx.Sizer) -> None:
        """Put the box, with its label, in the dialog's sizer, under the list."""
        sizer.Add(self.full_label, 0, wx.LEFT | wx.RIGHT, 10)
        sizer.Add(self.full, 0, wx.EXPAND | wx.ALL, 10)

    def current(self) -> str:
        index = self.listbox.GetSelection()
        return self.listbox.GetString(index) if index != wx.NOT_FOUND else ""

    def show(self) -> None:
        """Bring the box and the button up to date with the line you are on."""
        text = self.current()
        self.full.ChangeValue(text)
        self.copy_button.Enable(bool(text))

    def on_chosen(self, event: wx.CommandEvent) -> None:
        event.Skip()
        self.show()

    def on_key(self, event: wx.KeyEvent) -> None:
        if event.GetKeyCode() == ord("C") and event.GetModifiers() == wx.MOD_CONTROL:
            self.copy()
        else:
            event.Skip()

    def copy(self) -> None:
        text = self.current()
        if text and copy_to_clipboard(text):
            self.copied = True
            self.dialog.EndModal(wx.ID_CANCEL)
