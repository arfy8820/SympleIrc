# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The first time the program runs (no settings saved yet), it asks for your
nickname before anything connects. Cancel, or leave it blank, and you are
Guest followed by four digits, which you can change later in settings or with
/nick.

Then (release 2.2) it offers the list of networks (settings/networks.py), and a
channel to start in: the network's own, such as #oftc, or none. Since release
9.59 the list begins with "Add your own server", which opens the Add server
window, and no network is chosen for you: cancel the list and you start without
a server, with your nickname kept for when you add one."""

from __future__ import annotations

import random
from dataclasses import replace

import wx

from simple_irc.protocol.irc_protocol import nick_problem
from simple_irc.settings.settings_store import ServerProfile, new_profile_id, read_settings, save_settings
from simple_irc.ui import network_choice
from simple_irc.ui.server_dialog import ServerDialog

QUESTION = (
    "Welcome to Simple IRC Client.\n\n"
    "Choose a nickname: the name people see you as in chat. "
    "You can change it later in settings, or by typing /nick."
)


def guest_nick() -> str:
    return f"Guest{random.randint(1000, 9999)}"


def ask_nickname(parent: wx.Window | None = None) -> str:
    """Asks until a usable nickname is given. Cancel or blank gives a guest name."""
    value = ""
    question = QUESTION
    while True:
        dialog = wx.TextEntryDialog(parent, question, "Your nickname", value)
        try:
            if dialog.ShowModal() != wx.ID_OK:
                return guest_nick()
            value = dialog.GetValue().strip()
        finally:
            dialog.Destroy()
        if not value:
            return guest_nick()
        problem = nick_problem(value)
        if not problem:
            return value
        question = problem + "\n\n" + QUESTION


def ask_own_server(nick: str) -> ServerProfile | None:
    """The Add server window, with your nickname filled in. None if cancelled."""
    dialog = ServerDialog(None, ServerProfile(nick=nick), [], "Add your own server")
    try:
        return dialog.result if dialog.ShowModal() == wx.ID_OK else None
    finally:
        dialog.Destroy()


def ask_server(nick: str) -> ServerProfile | None:
    """Your first server: one from the list, or your own. None if you want none yet.
    Cancelling your own goes back to the list."""
    while True:
        chosen = network_choice.choose_first(None)
        if chosen is None:
            return None
        if isinstance(chosen, str):
            own = ask_own_server(nick)
            if own is not None:
                return own
        else:
            return chosen.profile(nick, network_choice.ask_channel(None, chosen))


def welcome() -> str:
    """Asks for your nickname, then a server, and saves them. Returns the nickname."""
    settings, _problem = read_settings()
    nick = ask_nickname()
    settings = replace(settings, first_nick=nick)
    server = ask_server(nick)
    if server is not None:
        settings = replace(settings, servers=(replace(server, id=new_profile_id()),))
    save_settings(settings)
    return nick
