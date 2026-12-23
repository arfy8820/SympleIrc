# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Your Claude usage, for people who ask (release 9.44.1).

  /claudeusage           says your figures, and whether people can ask (Alt+Shift+F12)
  /claudeusage on        answers anyone who types !usage in your channels or privately
  /claudeusage off       stops that; it is off at first (also on the Privacy tab)
  /claudeusage send      says your figures in the channel you are in
  /claudeusage bob       asks bob for theirs, privately (release 9.44.2)
  /claudeusage ask       asks everyone in the channel you are in, by typing !usage there
  /claudeusage link      says where to get plain-usage, in the channel you are in (release 9.45.1)
  /claudeusage link on   tells anyone who types !plainusage the same, in a notice; link off stops

/claude usage, with a space, is the same command (release 9.46.1).

The figures come from plain-usage, a mod for Claude Code. With its setting "Save the
figures for other programs" on, it keeps them in the file .plain-usage.json in your user
folder. Nothing is asked of Claude, and no sign-in of yours is used.

Only percentages and the time until each allowance resets are ever sent, in words made
here: nothing else in the file is. An answer is a notice only the person who asked sees.
Each person gets one a minute at most, and all answers count towards the same limit as
CTCP replies, so nobody can use you to flood a server."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from simple_irc.protocol.irc_protocol import irc_lower, nick_problem, remember, strip_codes
from simple_irc.ui.clock_rejoin_ops import DAYS, MONTHS

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection
    from simple_irc.ui.main_window import MainFrame

ASK = "!usage"
ASK_LINK = "!plainusage"
WHERE = (  # what /claudeusage link and !plainusage say; nothing about you
    "plain-usage says your Claude usage in plain words, for Claude Code: "
    "https://github.com/liseo21/plain-usage To install it, type this in Claude Code: "
    "/plugin install plain-usage --marketplace liseo21/plain-usage"
)
FILE = ".plain-usage.json"
MAX_FILE = 10_000  # bytes: the real file is a few hundred
EACH_PERSON = 60  # seconds between answers to one person
OLD = 10 * 60  # seconds: older figures are said with their age
NAMES = (
    ("seven_day", "this week's allowance"),
    ("five_hour", "the five-hour allowance"),
    ("spend_limit", "the spending limit"),
)
SHORT = (  # the order and words of /claudeusage send
    ("the five-hour allowance", "five-hour allowance"),
    ("this week's allowance", "weekly allowance"),
    ("the spending limit", "spending limit"),
)
NONE_YET = (
    "There are no Claude usage figures yet. In the plain-usage mod's settings, turn on "
    "Save the figures for other programs, then let Claude answer once."
)
NONE_TO_SEND = "I have no Claude usage figures right now."
USAGE = (
    "Usage: /claudeusage says your figures. Add a name to ask for theirs, ask to ask the channel, "
    "send to say yours there, or on or off for people typing !usage. Link says there where to get "
    "the plain-usage mod, and link on or link off is for people typing !plainusage."
)
WHO_ANSWERS = "Only people with the plain-usage mod, and a Simple IRC that lets people ask, can answer."


@dataclass(frozen=True)
class Figures:
    saved: float  # when, as time.time()
    limits: tuple[tuple[str, float, float | None], ...]  # name, percent used, when it resets


def figures_path() -> Path:
    return Path.home() / FILE


def moment(text: object) -> float | None:
    """An ISO time as time.time(), or None. Years no real figures have are refused, as
    Windows cannot say the date of some of them (release 9.47.1)."""
    if not isinstance(text, str):
        return None
    try:
        when = datetime.fromisoformat(text)
        if not 2000 <= when.year <= 2100:
            return None
        return (when if when.tzinfo else when.replace(tzinfo=UTC)).timestamp()
    except (ValueError, OverflowError, OSError):
        return None


def read_figures() -> Figures | None:
    """What plain-usage saved last, or None if there is nothing usable."""
    try:
        with figures_path().open("rb") as file:
            data = json.loads(file.read(MAX_FILE))
    except (OSError, ValueError, RecursionError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("limits"), list):
        return None
    saved = moment(data.get("savedAt"))
    if saved is None:
        return None
    found: dict[str, tuple[float, float | None]] = {}
    for item in data["limits"]:
        if not isinstance(item, dict):
            continue
        kind, percent = item.get("kind"), item.get("percentUsed")
        if not isinstance(kind, str) or isinstance(percent, bool) or not isinstance(percent, int | float):
            continue
        if 0 <= percent <= 1000:  # not so for NaN, infinity or a number too long to use
            found[kind] = (float(percent), moment(item.get("resetsAt")))
    limits = tuple((name, *found[kind]) for kind, name in NAMES if kind in found)
    return Figures(saved, limits) if limits else None


def span(seconds: float) -> str:
    """ "1 day and 3 hours", "2 hours and 5 minutes", "4 minutes"."""
    minutes = max(1, round(seconds / 60))
    days, rest = divmod(minutes, 24 * 60)
    parts = [(days, "day"), (rest // 60, "hour"), (0 if days else rest % 60, "minute")]
    return " and ".join(f"{count} {name}{'' if count == 1 else 's'}" for count, name in parts if count)


def words(figures: Figures, now: float) -> str:
    """The figures as sentences. Times are said as how long, not as a clock time, as the
    reader may live anywhere, and need not learn where you do."""
    said = []
    for name, percent, resets in figures.limits:
        if resets is not None and resets <= now:
            said.append(f"{name[0].upper()}{name[1:]} has reset since the last figures.")
            continue
        when = f", resets in {span(resets - now)}" if resets is not None else ""
        said.append(f"{round(percent)} percent of {name} used{when}.")
    if now - figures.saved > OLD:
        said.append(f"These figures are {span(now - figures.saved)} old.")
    return " ".join(said)


def date_words(when: float) -> str:
    """ "2 AM on Tuesday 22 December, UTC+11", in your own time."""
    at = time.localtime(when)
    clock = f"{at.tm_hour % 12 or 12}" + (f":{at.tm_min:02d}" if at.tm_min else "")
    half = "AM" if at.tm_hour < 12 else "PM"
    hours, rest = divmod(abs(at.tm_gmtoff) // 60, 60)
    zone = f"{'-' if at.tm_gmtoff < 0 else '+'}{hours}" + (f":{rest:02d}" if rest else "")
    date = f"{DAYS[at.tm_wday]} {at.tm_mday} {MONTHS[at.tm_mon - 1]}"
    return f"{clock} {half} on {date}, UTC{zone if at.tm_gmtoff else ''}"


def announcement(nick: str, figures: Figures, now: float) -> str:
    """What /claudeusage send says in the channel, worded as you asked: "Claude: apple has
    used 75 percent of the five-hour allowance, which resets at 3 PM on Wednesday 16 December,
    UTC+11." You chose to send it, so it has your own time, with the difference from UTC, as
    the readers may live anywhere. Answers to !usage never have it."""
    used = {name: (percent, resets) for name, percent, resets in figures.limits}
    said = []
    for name, short in SHORT:
        if name not in used:
            continue
        percent, resets = used[name]
        if resets is not None and resets <= now:
            said.append(f"the {short} has reset")
            continue
        when = f", which resets at {date_words(resets)}" if resets is not None else ""
        said.append(f"{nick} has used {round(percent)} percent of the {short}{when}")
    text = f"Claude: {'; '.join(said)}."
    if now - figures.saved > OLD:
        text += f" These figures are {span(now - figures.saved)} old."
    return text


def heard(conn: ServerConnection, nick: str, text: str) -> None:
    """Someone else said something: answer it if it is a question you chose to answer."""
    said = strip_codes(text).strip().lower()
    if said == ASK and conn.frame.settings.claude_usage:
        answer(conn, nick)
    elif said == ASK_LINK and conn.frame.settings.plain_usage_link and may_tell(conn, nick, ASK_LINK):
        conn.send_raw(f"NOTICE {nick} :{WHERE}")
        conn.add_message(f"{nick} asked where to get plain-usage. Told them.")


def may_tell(conn: ServerConnection, nick: str, question: str) -> bool:
    """Whether to answer this person now; if so, it is remembered."""
    key, now = f"{irc_lower(nick)} {question}", time.time()
    if not nick or "." in nick or now - conn.usage_told.get(key, 0.0) < EACH_PERSON:
        return False
    if not conn.ctcp.allow_reply():
        return False
    remember(conn.usage_told, key, now)
    return True


def answer(conn: ServerConnection, nick: str) -> None:
    """Someone typed !usage, and you chose to let people ask."""
    if not may_tell(conn, nick, ASK):
        return
    now = time.time()
    figures = read_figures()
    said = f"Claude usage: {words(figures, now)}" if figures else NONE_TO_SEND
    conn.send_raw(f"NOTICE {nick} :{said}")
    conn.add_message(f"{nick} asked for your Claude usage. Told them: {said}")


def ask(frame: MainFrame, nick: str) -> None:
    """/claudeusage bob: ask one person, privately. Their program answers with a notice,
    which is spoken, as other people's notices are."""
    say = frame.review.speak_now
    conn = frame.servers.active
    if nick_problem(nick):
        say(USAGE)
    elif conn is None or not conn.registered:
        say("Not connected right now.")
    else:
        conn.send_raw(f"PRIVMSG {nick} :{ASK}")
        say(f"Asked {nick} for their Claude usage. {WHO_ANSWERS}")


def command(frame: MainFrame, argument: str) -> None:
    """/claudeusage."""
    say = frame.review.speak_now
    what = argument.strip().lower()
    active = frame.servers.active
    if active is not None and irc_lower(argument.strip()) == irc_lower(active.nick):
        what = ""  # your own name
    figures = read_figures()
    if what in ("on", "off"):
        kept = frame.change_settings(claude_usage=what == "on")
        if what == "on":
            said = "People who type !usage are now told your Claude usage."
            said += "" if figures else " " + NONE_YET
        else:
            said = "People who type !usage are no longer answered."
        say(said if kept else said + " This could not be saved.")
    elif what == "send":
        conn = frame.servers.active
        if figures is None:
            say(NONE_YET)
        elif conn is None or not conn.channel:
            say("Go to a channel first.")
        else:
            frame.commands.send_text(announcement(conn.nick, figures, time.time()))
    elif what in ("link on", "link off"):
        kept = frame.change_settings(plain_usage_link=what == "link on")
        told = "now told where to get plain-usage" if what == "link on" else "no longer answered"
        say(f"People who type !plainusage are {told}." + ("" if kept else " This could not be saved."))
    elif what == "link":
        if active is None or not active.channel:
            say("Go to a channel first.")
        else:
            frame.commands.send_text(WHERE)
    elif what == "ask":
        if active is None or not active.channel:
            say("Go to a channel first.")
        else:
            frame.commands.send_text(ASK)
    elif what:
        ask(frame, argument.strip())
    else:
        asking = "can ask with !usage" if frame.settings.claude_usage else "cannot ask for it"
        say(f"{words(figures, time.time()) if figures else NONE_YET} People {asking}.")
