# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""How a chat line reads: who said it, any notes after their name, and their words.

"bob: hi" and "* bob waves" are the plain ones. After the name there can be "(bot)", which
people in a channel it was sent to, which channel a private message is about, and what it
replies to: "bob, replying to you: yes". Whatever takes a line apart again does it here, so
a new note cannot hide who spoke (release 9.72)."""

from __future__ import annotations

import re
from functools import lru_cache

# The mark in front of a channel's name, when only some people there are sent a message.
GROUPS = {
    "~": "owners",
    "&": "admins",
    "@": "operators",
    "%": "half-operators",
    "+": "operators and people with voice",
}
NOTES = (
    r"(?: \(bot\))?"
    rf"(?:, to (?:{'|'.join(sorted(GROUPS.values(), key=len, reverse=True))})(?: in [#&][^\s,]*)?)?"
    r"(?:, about [#&][^\s,]*)?"
    r"(?:, replying to (?:an earlier message|[^\s:,]+))?"
)
# "You: hi", "You to bob: hi" or "You, replying to bob: hi", at the start or after where it was.
YOURS = re.compile(rf"(?:^|, )You(?: to [^:]+|{NOTES}): ")


@lru_cache(maxsize=500)
def pattern(who: str) -> re.Pattern[str]:
    return re.compile(rf"(?:^|, |from )(?P<star>\* )?{re.escape(who)}{NOTES}(?(star) |: )", re.IGNORECASE)


def before_words(text: str, who: str) -> re.Match[str] | None:
    """The part of a line up to the words who said. Its "star" is None unless it is an action."""
    return pattern(who).search(text) if who else None
