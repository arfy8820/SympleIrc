# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Sounds as words (release 9.23): with "Show each sound as words in the status bar" ticked on
the Sounds tab, every sound the program would play is also written in a status bar at the
bottom of the window, such as "Sound: a mention of you, #python, 14:02", for people who
cannot hear it. It is written even when sounds are switched off, so nothing is only heard.
Screen readers can read the status bar (NVDA+End); nothing is spoken.

Release 9.30: /soundwords, Control+Shift+8, or the File menu, turns it on or off; /soundwords on
and /soundwords off choose."""

from __future__ import annotations

import sys
import time
from typing import TYPE_CHECKING

from simple_irc.ui import fonts

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

WORDS = {
    "message": "a message",
    "mention": "a mention of you",
    "private": "a private message",
    "join": "someone joined",
    "leave": "someone left",
    "connect": "connected",
    "disconnect": "disconnected",
    "notify": "a friend came or went",
    "sent": "your message was sent",
    "notice": "a notice",
    "invite": "an invite",
    "kicked": "you were kicked",
    "dcc": "a file or direct chat offered to you",
    "reply": "a reply to you",
    "reaction": "a reaction to you",
    "action": "someone did an action",
    "typing": "someone is typing",
}


def words_for(event: str) -> str:
    return WORDS.get(event, event)


def apply_setting(frame: MainFrame) -> None:
    """Show the status bar when the choice is on, and hide it when it is off."""
    bar = frame.GetStatusBar()
    if frame.settings.sound_words:
        if bar is None:
            bar = frame.CreateStatusBar()
            bar.SetName("Sounds")
            bar.SetStatusText("Sounds are shown here as words.")
            fonts.apply(frame)  # in the text size you chose (release 9.68.2)
        bar.Show()
    elif bar is not None:
        bar.Hide()
    frame.Layout()


def show(frame: MainFrame, event: str, place: str | None = None) -> None:
    """Write a sound as words, if you chose that."""
    if not frame.settings.sound_words:
        return
    bar = frame.GetStatusBar()
    if bar is None:
        apply_setting(frame)
        bar = frame.GetStatusBar()
    parts = ["Sound: " + words_for(event)]
    if place:
        parts.append(place)
    parts.append(time.strftime("%H:%M"))
    bar.SetStatusText(", ".join(parts))


USAGE = "Usage: /soundwords turns sounds as words on or off; /soundwords on or /soundwords off chooses."


def command(frame: MainFrame, argument: str) -> None:
    """/soundwords: sounds as words on or off (release 9.30)."""
    word = argument.strip().lower()
    if word not in ("", "on", "off"):
        frame.add_message(USAGE, speak=True)
        return
    on = not frame.settings.sound_words if word == "" else word == "on"
    saved = frame.change_settings(sound_words=on)
    apply_setting(frame)
    if on:
        said = "Sounds as words on: each sound is written in the status bar"
        said += ", which NVDA+End reads." if sys.platform == "win32" else "."
    else:
        said = "Sounds as words off."
    frame.add_message(said + ("" if saved else " This could not be saved."), speak=True)
