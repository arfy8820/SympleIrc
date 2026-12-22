# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The help in a window, to read line by line (release 9.6).

/help reads the whole help aloud in one go, which is long. /help window, or F1 and /help
with "F1 and /help open the help in a window" ticked (Window tab, Alt+4, off at first),
shows it instead as a list with one sentence on each line: the arrow keys read one at a
time, Home and End go to the start and end, and the search box (Alt+S) keeps only the
lines with every word you type. Copy (Alt+C) puts the line you are on on the clipboard,
and Escape closes the window.

The list is searched as you type, with no timer, so nothing can run after it closes."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import wx

from simple_irc.ui.links_support import copy_to_clipboard

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

# A sentence ends with . ? or !, then a space, then a capital or a quote.
SENTENCE_END = re.compile(r"(?<=[.?!])\s+(?=[A-Z\"])")


def help_lines(text: str) -> list[str]:
    """The help, one sentence a line."""
    return [line.strip() for line in SENTENCE_END.split(text) if line.strip()]


def matching(lines: list[str], words: str) -> list[str]:
    """The lines with every word of words in them, capitals not mattering."""
    wanted = words.lower().split()
    return [line for line in lines if all(word in line.lower() for word in wanted)]


class HelpWindow(wx.Dialog):
    def __init__(self, parent: wx.Window | None, text: str) -> None:
        super().__init__(parent, title="Help", style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        self.lines = help_lines(text)
        self.shown: list[str] = []
        self.copied = False

        search_label = wx.StaticText(self, label="&Search the help")
        self.search_box = wx.TextCtrl(self, style=wx.TE_PROCESS_ENTER, name="Search the help")
        self.list_label = wx.StaticText(self, label="&Help")
        self.help_list = wx.ListBox(self, name="Help", size=self.FromDIP(wx.Size(640, 360)))
        self.copy_button = wx.Button(self, label="&Copy this line")
        self.close_button = wx.Button(self, wx.ID_CANCEL, "C&lose")

        self.search_box.Bind(wx.EVT_TEXT, lambda event: self.show())
        self.search_box.Bind(wx.EVT_TEXT_ENTER, lambda event: self.help_list.SetFocus())
        self.search_box.Bind(wx.EVT_KEY_DOWN, self.on_search_key)
        self.copy_button.Bind(wx.EVT_BUTTON, lambda event: self.copy())

        buttons = wx.BoxSizer(wx.HORIZONTAL)
        buttons.Add(self.copy_button, 0, wx.RIGHT, 8)
        buttons.Add(self.close_button, 0)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(search_label, 0, wx.LEFT | wx.TOP | wx.RIGHT, 10)
        sizer.Add(self.search_box, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(self.list_label, 0, wx.LEFT | wx.RIGHT, 10)
        sizer.Add(self.help_list, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(buttons, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        self.SetSizerAndFit(sizer)

        self.show()
        self.help_list.SetFocus()  # the help first; Alt+S to search

    def show(self) -> None:
        """Show the lines that match the search, and say how many in the list's label."""
        words = self.search_box.GetValue()
        self.shown = matching(self.lines, words)
        self.help_list.Set(self.shown)
        if self.shown:
            self.help_list.SetSelection(0)
        if not words.strip():
            count = f"{len(self.shown)} lines"
        elif self.shown:
            count = f"{len(self.shown)} of {len(self.lines)} lines match"
        else:
            count = "nothing matches"
        self.list_label.SetLabel(f"&Help: {count}")

    def on_search_key(self, event: wx.KeyEvent) -> None:
        if event.GetKeyCode() == wx.WXK_DOWN:
            self.help_list.SetFocus()
        else:
            event.Skip()

    def copy(self) -> None:
        index = self.help_list.GetSelection()
        if index != wx.NOT_FOUND and index < len(self.shown) and copy_to_clipboard(self.shown[index]):
            self.copied = True
            self.EndModal(wx.ID_OK)


def open_help(frame: MainFrame, text: str) -> None:
    """/help window, or F1 and /help with the window chosen."""
    dialog = HelpWindow(frame, text)
    try:
        copied = dialog.ShowModal() == wx.ID_OK and dialog.copied
    finally:
        dialog.Destroy()
        frame.input_box.SetFocus()
    if copied:
        frame.review.speak_now("Copied.")
