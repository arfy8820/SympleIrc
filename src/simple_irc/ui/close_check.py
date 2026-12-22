# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Asking before closing (release 8.3): with "Ask before closing when something is not sent
yet" ticked on the Window tab, closing the program while there are words in the typing box,
lines kept with Control+Enter, a message waiting to be sent (release 8.0), a message for later
that would be lost (/later, release 9.68.5) or a file still being sent or received asks first."""

from __future__ import annotations

from typing import TYPE_CHECKING

import wx

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame


def unsent(frame: MainFrame) -> list[str]:
    """What closing now would lose, in words."""
    found = []
    if frame.input_box.GetValue().strip():
        found.append("words in the typing box")
    if frame.several.kept:
        found.append("lines kept with Control+Enter")
    if frame.commands.waiting.text:
        found.append("a message waiting to be sent")
    if not frame.settings.keep_reminders:  # ticked: they are kept for next time
        later = sum(1 for item in frame.reminders.waiting if item.server)
        if later:
            found.append("a message for later" if later == 1 else f"{later} messages for later")
    files = sum(conn.dcc.going() for conn in frame.servers.connections)
    if files:
        found.append("a file transfer" if files == 1 else f"{files} file transfers")
    return found


def ask(frame: MainFrame) -> bool:
    """Whether closing is all right: asks, if you chose that and something is not sent yet."""
    found = unsent(frame) if frame.settings.ask_close else []
    if not found:
        return True
    listed = found[0] if len(found) == 1 else ", ".join(found[:-1]) + " and " + found[-1]
    answer = wx.MessageBox(
        f"There is {listed}, not sent yet. Close anyway?",
        "Close Simple IRC",
        wx.YES_NO | wx.NO_DEFAULT | wx.ICON_QUESTION,
        frame,
    )
    return answer == wx.YES


def may_close(frame: MainFrame, event: wx.CloseEvent) -> bool:
    """Whether to go on closing. False means the close was stopped, which it says."""
    if not event.CanVeto() or ask(frame):
        return True
    event.Veto()
    frame.alerts.quitting = False
    frame.review.speak_now("Not closed.")
    return False
