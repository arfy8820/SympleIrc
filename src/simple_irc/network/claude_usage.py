"""Your Claude usage, for people who ask (release 9.44.1).

  /claudeusage           says your figures, and whether people can ask (Alt+Shift+F12)
  /claudeusage on        answers anyone who types !usage in your channels or privately
  /claudeusage off       stops that; it is off at first (also on the Privacy tab)
  /claudeusage send      says your figures in the channel you are in

The figures come from plain-usage, a mod for Claude Code. With its setting "Save the
figures for other programs" on, it keeps them in the file .plain-usage.json in your user
folder. Nothing is asked of Claude, and no sign-in of yours is used.

Only percentages and the time until each allowance resets are ever sent, in words made
here: nothing else in the file is. An answer is a notice only the person who asked sees.
Each person gets one a minute at most, and all answers count towards the same limit as
CTCP replies, so nobody can use you to flood a server."""

from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from simple_irc.protocol.irc_protocol import irc_lower, remember, strip_codes

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection
    from simple_irc.ui.main_window import MainFrame

ASK = "!usage"
FILE = ".plain-usage.json"
MAX_FILE = 10_000  # bytes: the real file is a few hundred
EACH_PERSON = 60  # seconds between answers to one person
OLD = 10 * 60  # seconds: older figures are said with their age
NAMES = (
    ("seven_day", "this week's allowance"),
    ("five_hour", "the five-hour allowance"),
    ("spend_limit", "the spending limit"),
)
NONE_YET = (
    "There are no Claude usage figures yet. In the plain-usage mod's settings, turn on "
    "Save the figures for other programs, then let Claude answer once."
)
NONE_TO_SEND = "I have no Claude usage figures right now."
USAGE = "Usage: /claudeusage says your figures. Add on or off for people typing !usage, or send."


@dataclass(frozen=True)
class Figures:
    saved: float  # when, as time.time()
    limits: tuple[tuple[str, float, float | None], ...]  # name, percent used, when it resets


def figures_path() -> Path:
    return Path.home() / FILE


def moment(text: object) -> float | None:
    """An ISO time as time.time(), or None."""
    if not isinstance(text, str):
        return None
    try:
        when = datetime.fromisoformat(text)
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
        if math.isfinite(percent) and 0 <= percent <= 1000:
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


def is_question(text: str) -> bool:
    return strip_codes(text).strip().lower() == ASK


def answer(conn: ServerConnection, nick: str) -> None:
    """Someone typed !usage, and you chose to let people ask."""
    now = time.time()
    if not nick or "." in nick or now - conn.usage_told.get(irc_lower(nick), 0.0) < EACH_PERSON:
        return
    if not conn.ctcp.allow_reply():
        return
    remember(conn.usage_told, irc_lower(nick), now)
    figures = read_figures()
    said = f"Claude usage: {words(figures, now)}" if figures else NONE_TO_SEND
    conn.send_raw(f"NOTICE {nick} :{said}")
    conn.add_message(f"{nick} asked for your Claude usage. Told them: {said}")


def command(frame: MainFrame, argument: str) -> None:
    """/claudeusage."""
    say = frame.review.speak_now
    what = argument.strip().lower()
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
            frame.commands.send_text(f"My Claude usage: {words(figures, time.time())}")
    elif what:
        say(USAGE)
    else:
        asking = "can ask with !usage" if frame.settings.claude_usage else "cannot ask for it"
        say(f"{words(figures, time.time()) if figures else NONE_YET} People {asking}.")
