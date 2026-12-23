# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Sending several lines (release 2.7).

Pasting: with "Ask before sending several pasted lines" ticked in settings
(Window tab, off at first), pasting text of more than one line into the typing
box asks first: "Send 12 lines to #python?", with Send, Send as one line, and
Cancel. Without it, only the first line is pasted, as before. Pasted lines are
always sent as messages, never run as commands, and go out at a pace that does
not get you thrown off for flooding (send_pacer.py).

Control+Enter, or /addline: keeps the line you have typed and empties the box
for the next. Enter then sends them all, one after another; Escape in the
typing box throws the kept lines away."""

from __future__ import annotations

from typing import TYPE_CHECKING

import wx

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

MAX_LINES = 100  # the most lines sent from one paste; the window says so if there are more (release 9.68.5)


def clipboard_text() -> str:
    """The text on the clipboard, or "" if there is none."""
    data = wx.TextDataObject()
    if not wx.TheClipboard.Open():
        return ""
    try:
        return data.GetText() if wx.TheClipboard.GetData(data) else ""
    finally:
        wx.TheClipboard.Close()


def lines_of(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


class PasteDialog(wx.Dialog):
    """After ShowModal, choice is "lines", "one" or "" for cancel."""

    def __init__(self, parent: wx.Window | None, lines: list[str], target: str, left_out: int = 0) -> None:
        count, title = f"{len(lines)} lines", f"Send {len(lines)} lines to {target}?"
        if left_out:
            count = f"the first {len(lines)} lines"
            title = f"Send only the first {len(lines)} of {len(lines) + left_out} lines to {target}?"
        super().__init__(parent, title=title)
        self.choice = ""
        label = wx.StaticText(self, label=f"&Lines to send to {target}")
        self.list = wx.ListBox(
            self, choices=lines, name=f"Lines to send to {target}", size=self.FromDIP(wx.Size(520, 180))
        )
        self.list.SetSelection(0)
        self.send_button = wx.Button(self, label=f"&Send {count}")
        self.one_button = wx.Button(self, label="Send as &one line")
        cancel = wx.Button(self, wx.ID_CANCEL, "Cancel")
        self.send_button.SetDefault()
        self.send_button.Bind(wx.EVT_BUTTON, lambda event: self.choose("lines"))
        self.one_button.Bind(wx.EVT_BUTTON, lambda event: self.choose("one"))
        row = wx.BoxSizer(wx.HORIZONTAL)
        for button in (self.send_button, self.one_button, cancel):
            row.Add(button, 0, wx.RIGHT, 8)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.LEFT | wx.TOP | wx.RIGHT, 10)
        sizer.Add(self.list, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(row, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        self.SetSizerAndFit(sizer)
        self.send_button.SetFocus()

    def choose(self, choice: str) -> None:
        self.choice = choice
        self.EndModal(wx.ID_OK)


class SeveralLines:
    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame
        self.kept: list[str] = []  # lines kept with Control+Enter, waiting for Enter

    # ---- pasting ----------------------------------------------------------------

    def on_paste(self, event: wx.ClipboardTextEvent) -> None:
        if not self.frame.settings.ask_paste:
            event.Skip()
            return
        lines = lines_of(clipboard_text())
        if len(lines) < 2:
            event.Skip()  # one line pastes as usual
            return
        self.ask(lines[:MAX_LINES], max(0, len(lines) - MAX_LINES))

    def ask(self, lines: list[str], left_out: int = 0) -> None:
        frame = self.frame
        conn = frame.servers.active
        target = conn.channel if conn is not None else None
        if not target:
            frame.review.speak_now("Those lines were not pasted: go to a channel or conversation first.")
            return
        dialog = PasteDialog(frame, lines, target, left_out)
        try:
            dialog.ShowModal()
            choice = dialog.choice
        finally:
            dialog.Destroy()
            frame.input_box.SetFocus()
        if choice == "lines":
            frame.commands.send_lines(lines)
        elif choice == "one":
            frame.commands.send_lines([" ".join(lines)])

    # ---- Control+Enter ------------------------------------------------------------

    def add_line(self) -> None:
        """Control+Enter, or /addline: keep what is typed, for Enter to send with the rest."""
        box = self.frame.input_box
        text = box.GetValue().strip()
        if not text:
            waiting = f" {len(self.kept)} kept, waiting for Enter." if self.kept else ""
            self.frame.review.speak_now("Type a line first." + waiting)
            return
        self.kept.append(text)
        box.Clear()
        self.frame.review.speak_now(
            f"Line {len(self.kept)} kept. Type the next; Enter sends them all, Escape throws them away."
        )

    def keep(self, lines: list[str]) -> None:
        """Lines sent from a server's status window, which has nowhere to send them: keep them
        for Enter, as Control+Enter does (release 9.68.6)."""
        self.kept.extend(lines)
        one = len(self.kept) == 1
        self.frame.review.speak_now(
            "This is the server's status window, so nothing was sent. "
            f"{'1 line is' if one else f'{len(self.kept)} lines are'} kept: go to a channel or conversation, "
            f"and Enter sends {'it' if one else 'them all'}, or Escape throws {'it' if one else 'them'} away."
        )

    def take(self) -> list[str]:
        kept, self.kept = self.kept, []
        return kept

    def discard(self) -> bool:
        """Escape in the typing box. True if there were kept lines to throw away."""
        if not self.kept:
            return False
        count = len(self.kept)
        self.kept = []
        self.frame.review.speak_now(f"{count} kept line{'s' if count != 1 else ''} thrown away.")
        return True
