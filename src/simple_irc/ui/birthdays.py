# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Birthdays (release 9.42.2).

  /birthday bob 3 march     saves bob's birthday; also march 3, or 3/3 (day first)
  /birthday bob             says it, and how many days until then
  /birthday bob off         forgets it
  /birthday                 says them all, the next one first (Control+Shift+Enter)

A name can be several words, such as Aunt Mary, and need not be anyone on IRC. On
the day, "Today is bob's birthday." is said when the program starts, or just after
midnight if it is running; in your quiet hours it waits until they are over.
Nothing is ever sent to anyone. Someone born on 29 February has it on the 28th in
years without one. Kept in the settings."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import wx

from simple_irc.settings.settings_store import MAX_BIRTHDAY_NAME, with_birthday
from simple_irc.ui.clock_rejoin_ops import MONTHS
from simple_irc.ui.time_tools import parse_date

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

USAGE = (
    "Usage: /birthday and a name and a date saves it, such as /birthday bob 3 march. "
    "/birthday bob says it, /birthday bob off forgets it, and /birthday on its own says them all."
)
LEAP = date(2028, 1, 1)  # a year with a 29 February, to read dates against
CHECK_EVERY = 5 * 60 * 1000  # milliseconds between looks at whether the day has changed


def read_typed(text: str) -> tuple[str, str] | None:
    """("Aunt Mary", "03-04") for "Aunt Mary 4 march", or None without a date at the end."""
    words = text.split()
    for start in range(1, len(words)):
        if found := parse_date(" ".join(words[start:]), LEAP):
            return " ".join(words[:start]), found[0].strftime("%m-%d")
    return None


def in_year(day: str, year: int) -> date:
    try:
        return date(year, int(day[:2]), int(day[3:]))
    except ValueError:
        return date(year, 2, 28)  # 29 February, in a year without one


def days_until(day: str, today: date) -> int:
    this_year = in_year(day, today.year)
    return ((this_year if this_year >= today else in_year(day, today.year + 1)) - today).days


def when_words(day: str, today: date) -> str:
    """ "3 March, in 77 days"."""
    gap = days_until(day, today)
    until = {0: "today", 1: "tomorrow"}.get(gap, f"in {gap} days")
    return f"{int(day[3:])} {MONTHS[int(day[:2]) - 1]}, {until}"


def today_words(names: list[str]) -> str:
    """ "Today is bob's birthday.", or "Birthdays today: bob and carol."."""
    if len(names) == 1:
        return f"Today is {names[0]}'s birthday."
    return f"Birthdays today: {', '.join(names[:-1])} and {names[-1]}."


class Birthdays:
    """Saving birthdays, and saying them on the day."""

    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame
        self.timer: wx.CallLater | None = None
        self.told: set[tuple[date, str]] = set()  # said since the program started

    def check(self) -> None:
        """Say today's birthdays not said yet, and look again in a while."""
        self.stop()
        if not self.frame or not self.frame.settings.birthdays:
            return  # the window has closed, or there are none: saving one starts this again
        today = date.today()
        self.told = {item for item in self.told if item[0] == today}
        names = [
            name
            for name, day in self.frame.settings.birthdays
            if days_until(day, today) == 0 and (today, name.lower()) not in self.told
        ]
        if names and not self.frame.quiet_now():
            self.told.update((today, name.lower()) for name in names)
            self.frame.play_sound("notify")
            self.frame.add_message(today_words(names), speak=True)
        self.timer = wx.CallLater(CHECK_EVERY, self.check)

    def stop(self) -> None:
        if self.timer is not None:
            self.timer.Stop()
            self.timer = None

    def command(self, argument: str) -> None:
        """/birthday."""
        say = self.frame.review.speak_now
        saved, today = self.frame.settings.birthdays, date.today()
        text = " ".join(argument.split())
        if not text:
            coming = sorted(saved, key=lambda item: days_until(item[1], today))
            listed = ". ".join(f"{name}: {when_words(day, today)}" for name, day in coming)
            count = f"{len(saved)} birthday{'' if len(saved) == 1 else 's'}"
            say(f"{count}. {listed}." if saved else "No birthdays are saved. " + USAGE)
            return
        forget = text.lower().endswith(" off")
        name = text[:-4] if forget else text
        match = next((item for item in saved if item[0].lower() == name.lower()), None)
        if forget:
            if match is None:
                say(f"No birthday is saved for {name}.")
                return
            kept = self.frame.change_settings(birthdays=with_birthday(saved, match[0], ""))
            words = f"Forgot {match[0]}'s birthday."
        elif match:
            say(f"{match[0]}'s birthday is {when_words(match[1], today)}.")
            return
        else:
            typed = read_typed(text)
            if typed is None:
                say(
                    f"No birthday is saved for {name}. "
                    "/birthday, the name and a date saves it, such as 3 march."
                )
                return
            who, day = typed[0][:MAX_BIRTHDAY_NAME].strip(), typed[1]
            kept = self.frame.change_settings(birthdays=with_birthday(saved, who, day))
            words = f"Saved. {who}'s birthday is {when_words(day, today)}."
            if days_until(day, today) == 0:
                self.told.add((today, who.lower()))  # it is being said now
            self.check()
        say(words if kept else words + " This could not be saved.")
