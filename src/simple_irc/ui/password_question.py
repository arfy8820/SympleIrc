# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Asking before your password is sent (release 9.71): a server with "Sign in without
sending my password" ticked does not offer that, or it did not work, or NickServ would be
sent it to get your nickname back.

It comes up by itself, perhaps while you are typing, so nothing you happen to type can
say yes: the buttons have no letters of their own, and Enter, Space and Escape all mean
do not send. Questions wait for each other, and for any window you have open."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import wx

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection
    from simple_irc.ui.main_window import MainFrame

LOOK_AGAIN = 500  # milliseconds, while another window is open


class PasswordQuestions:
    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame
        self.waiting: list[tuple[ServerConnection, str, Callable[[bool], None], bool]] = []
        self.busy = False  # a question is showing, or waiting for another window to close

    def ask(
        self, conn: ServerConnection, why: str, answered: Callable[[bool], None], nickserv: bool = False
    ) -> None:
        self.waiting.append((conn, why, answered, nickserv))
        if not self.busy:
            self.show_next()

    def show_next(self) -> None:
        self.busy = False
        if not self.frame:  # the program closed meanwhile
            return
        while self.waiting:
            self.busy = True
            if self.window_open():
                wx.CallLater(LOOK_AGAIN, self.show_next)
                return
            conn, why, answered, nickserv = self.waiting.pop(0)
            if conn in self.frame.connections:
                answered(self.send(conn, why, nickserv))
            self.busy = False

    def window_open(self) -> bool:
        """Whether a window you have to finish with first is open, such as settings."""
        return not self.frame.IsEnabled() or any(
            isinstance(window, wx.Dialog) and window.IsModal() for window in wx.GetTopLevelWindows()
        )

    def send(self, conn: ServerConnection, why: str, nickserv: bool) -> bool:
        if nickserv:
            to = "NickServ on " + conn.name
            question = (
                "Send your password to NickServ, the network's nickname service, to ask for your "
                "nickname back? If you do, you are not asked about this again for this server until you "
                "close the program. If you do not, you stay signed in, with the nickname you have now."
            )
        else:
            to = conn.name
            question = (
                "Send your password to the server the usual way, over the secure connection? "
                "If you do, you are not asked again for this server until you close the program. "
                "If you do not, you are connected without being signed in."
            )
        dialog = wx.MessageDialog(
            self.frame,
            f"{conn.name}: {why}.\n\n{question}",
            f"Send your password to {to}?",
            wx.OK | wx.CANCEL | wx.CANCEL_DEFAULT | wx.ICON_WARNING,
        )
        dialog.SetOKCancelLabels("Send my password", "Do not send it")
        try:
            return dialog.ShowModal() == wx.ID_OK
        finally:
            dialog.Destroy()
