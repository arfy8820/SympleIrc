# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Counting votes in a channel (release 9.42.3).

  /poll tea, coffee     counts votes in the channel you are in, from now on
  /poll                 says the score (Control+S)
  /poll send            sends the score to that channel
  /poll stop            says the score, and stops counting

You ask the question yourself. A message counts as a vote when it names just one of
the choices, as whole words, or is only its number: 1 for the first. Each person has
one vote, and their newest one counts, also after they change nickname. Your own
messages are not counted. Nothing is sent unless you type /poll send. One poll at a
time, kept only while the program runs."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from simple_irc.protocol.irc_protocol import irc_lower, strip_codes

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection
    from simple_irc.ui.main_window import MainFrame

USAGE = (
    "Usage: /poll and the choices with commas between, such as /poll tea, coffee, starts counting. "
    "/poll says the score, /poll send sends it to the channel, and /poll stop ends it."
)
MOST_CHOICES = 9
LONGEST_CHOICE = 40


class Poll:
    """One poll: its channel, its choices and who voted for what."""

    def __init__(self, conn: ServerConnection, channel: str, choices: list[str]) -> None:
        self.server = conn.profile.id  # not conn: /connect makes a new one (release 9.43.1)
        self.channel = channel
        self.choices = choices
        self.votes: dict[str, int] = {}  # nickname in lower case, and the choice's place
        # The longest first, so "green tea" is not also a vote for "tea".
        names = "|".join(re.escape(c.lower()) for c in sorted(choices, key=len, reverse=True))
        self.pattern = re.compile(rf"(?<!\w)(?:{names})(?!\w)")
        self.places = {choice.lower(): place for place, choice in enumerate(choices)}

    def choice_in(self, text: str) -> int | None:
        """Which choice a message votes for, or None if it is not a vote."""
        words = " ".join(strip_codes(text).lower().split())
        named = set(self.pattern.findall(words))
        if named:
            return self.places[named.pop()] if len(named) == 1 else None
        number = words.strip(" .!#)")
        if len(number) == 1 and number in "123456789" and int(number) <= len(self.choices):
            return int(number) - 1
        return None

    def same_server(self, conn: ServerConnection | None) -> bool:
        return conn is not None and conn.profile.id == self.server

    def is_in(self, conn: ServerConnection | None, channel: str | None) -> bool:
        return self.same_server(conn) and irc_lower(channel or "") == irc_lower(self.channel)

    def heard(self, conn: ServerConnection, channel: str, nick: str, text: str) -> None:
        """Someone else said something: count it, if it is a vote here."""
        if self.is_in(conn, channel) and (choice := self.choice_in(text)) is not None:
            self.votes[irc_lower(nick)] = choice

    def renamed(self, conn: ServerConnection, old: str, new: str) -> None:
        """A vote follows a changed nickname, so nobody votes twice that way."""
        if self.same_server(conn) and irc_lower(old) in self.votes:
            self.votes[irc_lower(new)] = self.votes.pop(irc_lower(old))

    def score(self) -> str:
        """ "tea 3, coffee 1. 4 votes", the most votes first."""
        votes = list(self.votes.values())  # once: messages are counted on another thread
        counts = [votes.count(place) for place in range(len(self.choices))]
        order = sorted(range(len(counts)), key=lambda place: -counts[place])
        total = len(votes)
        listed = ", ".join(f"{self.choices[place]} {counts[place]}" for place in order)
        return f"{listed}. {total} vote{'' if total == 1 else 's'}"


def command(frame: MainFrame, argument: str) -> None:
    """/poll."""
    say = frame.review.speak_now
    text = " ".join(argument.split())
    poll, conn = frame.poll, frame.servers.active
    if text.lower() in ("", "send", "stop"):
        if poll is None:
            say("No poll is running. " + USAGE)
        elif not text:
            say(f"Votes in {poll.channel}: {poll.score()}.")
        elif text.lower() == "stop":
            frame.poll = None
            say(f"Poll ended in {poll.channel}: {poll.score()}.")
        elif conn is None or not poll.is_in(conn, conn.channel):
            say(f"The poll is in {poll.channel}. Go there first to send its score.")
        else:
            frame.commands.send_text(f"Votes so far: {poll.score()}.")
        return
    choices = [choice.strip()[:LONGEST_CHOICE].strip() for choice in text.split(",") if choice.strip()]
    if not 2 <= len(choices) <= MOST_CHOICES:
        say(f"A poll needs 2 to {MOST_CHOICES} choices. {USAGE}")
        return
    if len({choice.lower() for choice in choices}) != len(choices):
        say("Two of those choices are the same.")
        return
    if poll is not None:
        say(f"A poll is already running in {poll.channel}. /poll stop ends it.")
        return
    if conn is None or not conn.channel or conn.channel[:1] not in ("#", "&"):
        say("Go to a channel first.")
        return
    frame.poll = Poll(conn, conn.channel, choices)
    numbered = ", ".join(f"{number} {choice}" for number, choice in enumerate(choices, 1))
    say(f"Counting votes in {conn.channel}: {numbered}. Nothing was sent, so ask your question now.")
