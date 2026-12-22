# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""What counts as a bot, and what is done with messages from bots and services (/bots).

They always have reading buffers of their own (reading_buffers.py, release 9.49). If you
choose it (Buffers tab, or /bots on; off at first), they go there and nowhere
else: not in the message list, the windows, Control+Up and Down, Control+M, Control+0,
Control+J or /peek (release 9.48.2). They are spoken as they arrive, unless you choose
/bots quiet; messages that mention you, and notices to you alone, always are."""

from __future__ import annotations

from typing import TYPE_CHECKING

from simple_irc.protocol.irc_protocol import irc_lower
from simple_irc.settings.settings_store import clean_channel_list

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

NOT_SAVED = " This could not be saved, so it lasts until you close the program."
USAGE = (
    "Usage: /bots on, off, quiet, aloud, add and a name, or remove and a name, "
    "such as /bots add #idlerpg. Alt+End goes to the next reading buffer."
)


class BotSettings:
    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame

    def command(self, argument: str) -> None:
        """/bots, with on, off, quiet, aloud, add or remove; on its own, how it is set."""
        word, _, rest = argument.strip().partition(" ")
        word, names = word.lower(), clean_channel_list(rest)
        if not word:
            self.say_state()
        elif word in ("on", "off") and not names:
            if word == "on":
                said = "New messages from bots and services, and notices, go only in their reading buffers."
            else:
                said = "New messages from bots and services, and notices, go in the message list too."
            self.save(said, bot_buffer=word == "on")
        elif word in ("quiet", "aloud") and not names:
            if word == "quiet":
                said = "Messages from bots and services are not spoken as they arrive. Mentions still are."
            else:
                said = "Messages from bots and services are spoken as they arrive."
            self.save(said, bot_quiet=word == "quiet")
        elif word in ("add", "remove") and names:
            self.change_names(word == "add", names)
        else:
            self.frame.review.speak_now(USAGE)

    def change_names(self, add: bool, names: tuple[str, ...]) -> None:
        kept = self.frame.settings.bot_names
        have = {irc_lower(name) for name in kept}
        given = {irc_lower(name) for name in names}
        listed = ", ".join(names)
        if add:
            new = (*kept, *(name for name in names if irc_lower(name) not in have))
            said = f"Messages from {listed} go in the bots buffer."
        elif given & have:
            new = tuple(name for name in kept if irc_lower(name) not in given)
            said = f"Messages from {listed} no longer go in the bots buffer."
        else:
            self.frame.review.speak_now(f"{listed} was not on the list.")
            return
        self.save(said, bot_names=new)

    def save(self, said: str, **changes: object) -> None:
        saved = self.frame.change_settings(**changes)
        self.frame.review.speak_now(said if saved else said + NOT_SAVED)

    def say_state(self) -> None:
        settings = self.frame.settings
        only = "only in their own reading buffers" if settings.bot_buffer else "in the message list too"
        aloud = "not spoken" if settings.bot_quiet else "spoken"
        said = f"Messages from bots and services go {only}, and are {aloud} as they arrive. "
        said += f"Also counted as bots: {', '.join(settings.bot_names) or 'nobody'}."
        self.frame.review.speak_now(said)
