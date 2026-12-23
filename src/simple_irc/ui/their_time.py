# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""What time it is for someone, worked out on your computer (release 9.42.1).

  /theirtime bob London     saves where bob is, and says the time there
  /theirtime bob +5:30      the same, with hours from UTC instead of a city
  /theirtime bob            says the time for bob
  /theirtime bob off        forgets it
  /theirtime                says the time for everyone saved on this server
  /theirtime this           for whoever sent the message you are on (Alt+Shift+0)
  /theirtime Paris          the time in a city, when no one saved has that name

Nothing is asked of the person, the server or the internet. The city times, with
summer time, are the computer's own: Python's zoneinfo where the system has the
files (macOS, Linux), else the ICU library that is part of Windows. Kept in the
settings for each server, by nickname."""

from __future__ import annotations

import ctypes
import difflib
import re
import sys
import time
import zoneinfo
from datetime import datetime
from functools import lru_cache
from typing import TYPE_CHECKING, Any

from simple_irc.settings.settings_store import place_note, with_place_note
from simple_irc.ui.clock_rejoin_ops import DAYS
from simple_irc.ui.reminders import how_long

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

USAGE = (
    "Usage: /theirtime and a name and a city saves where they are, such as /theirtime bob London. "
    "/theirtime bob says the time for bob, /theirtime bob off forgets it, "
    "and /theirtime on its own says everyone's."
)
TRY = "Try the nearest big city, or hours from UTC, such as +5:30."

# Places people say that are not in the computer's list of cities.
ALSO = {
    "America/New_York": "eastern, est, edt, et, boston, washington, washington dc, miami, "
    "atlanta, philadelphia, florida, nyc, new york city, orlando",
    "America/Chicago": "central, cst, cdt, ct, houston, dallas, austin, texas, san antonio, "
    "new orleans, nashville, minneapolis, st louis, milwaukee",
    "America/Denver": "mountain, mst, mdt, mt, salt lake city, colorado, utah",
    "America/Los_Angeles": "pacific, pst, pdt, pt, la, san francisco, seattle, portland, "
    "san diego, california, las vegas, sacramento, oregon",
    "America/Edmonton": "calgary, alberta",
    "America/Toronto": "quebec, montreal, ontario, ottawa",
    "Pacific/Honolulu": "hawaii",
    "America/Sao_Paulo": "rio, rio de janeiro, brasilia",
    "Europe/London": "uk, england, scotland, wales, britain, great britain, united kingdom, bst, "
    "manchester, birmingham, liverpool, leeds, glasgow, edinburgh, cardiff, bristol",
    "Europe/Dublin": "ireland, cork, galway",
    "Europe/Berlin": "germany, munich, hamburg, frankfurt, cologne, cet, cest",
    "Europe/Paris": "france, lyon, marseille",
    "Europe/Madrid": "spain, barcelona",
    "Europe/Rome": "italy, milan, naples",
    "Europe/Amsterdam": "netherlands, holland, rotterdam",
    "Europe/Brussels": "belgium",
    "Europe/Zurich": "switzerland, geneva",
    "Europe/Vienna": "austria",
    "Europe/Stockholm": "sweden, gothenburg",
    "Europe/Oslo": "norway",
    "Europe/Copenhagen": "denmark",
    "Europe/Helsinki": "finland",
    "Europe/Warsaw": "poland, krakow",
    "Europe/Lisbon": "portugal, porto",
    "Europe/Athens": "greece",
    "Europe/Istanbul": "turkey, ankara",
    "Asia/Kolkata": "india, mumbai, delhi, new delhi, bangalore, chennai, hyderabad",
    "Asia/Shanghai": "china, beijing",
    "Asia/Tokyo": "japan, osaka",
    "Asia/Seoul": "korea, south korea",
    "Asia/Dubai": "uae, abu dhabi",
    "Asia/Ho_Chi_Minh": "vietnam, hanoi, ho chi minh city",
    "Asia/Manila": "philippines",
    "Africa/Johannesburg": "south africa, cape town, pretoria, durban",
    "Africa/Cairo": "egypt",
    "Australia/Sydney": "nsw, new south wales, aest, aedt, newcastle, wollongong",
    "Australia/Melbourne": "victoria",
    "Australia/Brisbane": "queensland, gold coast, cairns",
    "Australia/Perth": "western australia, awst",
    "Australia/Adelaide": "south australia",
    "Australia/Hobart": "tasmania",
    "Pacific/Auckland": "new zealand, nz, wellington, christchurch",
}
OFFSET = re.compile(r"^(?:utc|gmt)?\s*([+-])\s*(\d{1,2})(?::?([0-5]\d))?$", re.ASCII)
FIXED = re.compile(r"^UTC([+-])(\d{2}):(\d{2})$", re.ASCII)  # how one is kept: UTC+05:30

# ---- the computer's own city times ----

ZONE_OFFSET, DST_OFFSET = 15, 16  # ICU's numbers for the two parts of the difference from UTC
SYSTEM32_ONLY = 0x800  # load the library only from Windows' own folder


@lru_cache(maxsize=1)
def windows_icu() -> Any:
    """Windows' own ICU library, or None where there is none (it came in 2019)."""
    if sys.platform != "win32":
        return None
    try:
        icu = ctypes.WinDLL("icu.dll", winmode=SYSTEM32_ONLY)
        pointer, error = ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)
        icu.ucal_openTimeZones.restype, icu.ucal_openTimeZones.argtypes = pointer, [error]
        icu.uenum_next.restype, icu.uenum_next.argtypes = ctypes.c_char_p, [pointer, pointer, error]
        icu.uenum_close.restype, icu.uenum_close.argtypes = None, [pointer]
        icu.ucal_open.restype = pointer
        icu.ucal_open.argtypes = [ctypes.c_wchar_p, ctypes.c_int32, ctypes.c_char_p, ctypes.c_int, error]
        icu.ucal_setMillis.restype, icu.ucal_setMillis.argtypes = None, [pointer, ctypes.c_double, error]
        icu.ucal_get.restype, icu.ucal_get.argtypes = ctypes.c_int32, [pointer, ctypes.c_int, error]
        icu.ucal_close.restype, icu.ucal_close.argtypes = None, [pointer]
    except (OSError, AttributeError):
        return None
    return icu


def icu_zones() -> set[str]:
    icu = windows_icu()
    if icu is None:
        return set()
    error = ctypes.c_int(0)
    listing = icu.ucal_openTimeZones(ctypes.byref(error))
    if not listing or error.value > 0:
        return set()
    found = set()
    while name := icu.uenum_next(listing, None, ctypes.byref(error)):
        found.add(name.decode("ascii", "replace"))
    icu.uenum_close(listing)
    return found


def icu_offset(zone: str, when: float) -> int | None:
    icu = windows_icu()
    if icu is None or zone not in zones():  # ICU takes a name it does not know as UTC
        return None
    error = ctypes.c_int(0)
    calendar = icu.ucal_open(zone, -1, b"en", 0, ctypes.byref(error))
    if not calendar:
        return None
    try:
        icu.ucal_setMillis(calendar, when * 1000, ctypes.byref(error))
        parts = [icu.ucal_get(calendar, part, ctypes.byref(error)) for part in (ZONE_OFFSET, DST_OFFSET)]
    finally:
        icu.ucal_close(calendar)
    return sum(parts) // 1000 if error.value <= 0 else None


@lru_cache(maxsize=1)
def zones() -> frozenset[str]:
    """Every place the computer knows the time in, such as Europe/London."""
    names = zoneinfo.available_timezones() or icu_zones()
    return frozenset(n for n in names if "/" in n and not n.startswith(("Etc/", "SystemV/")))


def offset_at(zone: str, when: float) -> int | None:
    """Seconds a zone is ahead of UTC at a moment, or None if it is not known."""
    if found := FIXED.match(zone):
        seconds = int(found.group(2)) * 3600 + int(found.group(3)) * 60
        return -seconds if found.group(1) == "-" else seconds
    try:
        offset = datetime.fromtimestamp(when, zoneinfo.ZoneInfo(zone)).utcoffset()
    except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
        return icu_offset(zone, when)
    return None if offset is None else int(offset.total_seconds())


# ---- finding a place by what you typed ----


def city(zone: str) -> str:
    """The name to say: "London" for Europe/London."""
    return zone.rsplit("/", 1)[-1].replace("_", " ")


@lru_cache(maxsize=1)
def places() -> dict[str, str]:
    """What you can type, in lower case, and its zone."""
    found: dict[str, str] = {}
    for zone in sorted(zones()):
        found.setdefault(city(zone).lower(), zone)
        found[zone.lower()] = zone
    for zone, names in ALSO.items():
        if zone in zones():
            found.update(dict.fromkeys(names.split(", "), zone))
    return found


def find_zone(text: str) -> str | None:
    """The zone for a city, or for hours from UTC, as typed. None if not known."""
    typed = " ".join(text.lower().replace(",", " ").split())
    if typed in ("utc", "gmt"):
        return "UTC+00:00"
    if found := OFFSET.match(typed):
        hours, minutes = int(found.group(2)), int(found.group(3) or 0)
        if hours * 60 + minutes > 14 * 60:
            return None
        return f"UTC{found.group(1)}{hours:02d}:{minutes:02d}"
    return places().get(typed)


def not_known(text: str) -> str:
    """What you hear for a place that is not known, with the closest name if there is one."""
    if not zones():
        return "This computer has no list of city times. Use hours from UTC, such as +5:30."
    close = difflib.get_close_matches(text.lower(), places(), n=1, cutoff=0.75)
    maybe = f" Did you mean {city(close[0]).title()}?" if close else ""
    return f"I do not know the time in {text}.{maybe} {TRY}"


# ---- what you hear ----


def time_words(zone: str, now: float) -> str | None:
    """ "9:40 PM, Tuesday, 11 hours behind you", or None if the zone is not known."""
    offset = offset_at(zone, now)
    if offset is None:
        return None
    there = time.gmtime(now + offset)
    half = "AM" if there.tm_hour < 12 else "PM"
    words = f"{there.tm_hour % 12 or 12}:{there.tm_min:02d} {half}, {DAYS[there.tm_wday]}"
    gap = offset - time.localtime(now).tm_gmtoff
    if not gap:
        return words + ", the same as you"
    return f"{words}, {how_long(abs(gap))} {'ahead of' if gap > 0 else 'behind'} you"


def told(who: str, zone: str, now: float) -> str:
    words = time_words(zone, now)
    if words is None:
        return f"This computer does not know the time in {city(zone)}, saved for {who}."
    place = "" if FIXED.match(zone) else f" in {city(zone)}"
    return f"For {who}{place} it is {words}."


def not_saved(who: str) -> str:
    return f"No time is saved for {who}. /theirtime {who} and a city saves it."


def command(frame: MainFrame, argument: str) -> None:
    """/theirtime."""
    say = frame.review.speak_now
    conn = frame.servers.active
    if conn is None:
        say("Not connected.")
        return
    server, saved, now = conn.profile.id, frame.settings.person_times, time.time()
    who, _, place = " ".join(argument.split()).partition(" ")
    if not who:
        here = [told(name, zone, now) for s, name, zone in saved if s == server]
        say(" ".join(here) if here else "No one's time is saved on this server. " + USAGE)
        return
    if who.lower() == "this" and not place:
        frame.review.their_time()
        return
    current = place_note(saved, server, who)
    if not place:
        zone = None if current else find_zone(who)
        if current:
            say(told(who, current, now))
        elif zone and not FIXED.match(zone):  # no one of that name, but a city
            say(f"In {city(zone)} it is {time_words(zone, now)}.")
        else:
            say(not_saved(who))
        return
    if place.lower() == "off":
        if not current:
            say(f"No time is saved for {who}.")
            return
        kept = frame.change_settings(person_times=with_place_note(saved, server, who, ""))
        words = f"Forgot where {who} is."
    else:
        # "/theirtime New York" is a city of two words, not a person called New. Nor is
        # "South Korea" someone called South, though Korea is a place too (release 9.43.1).
        whole, zone = find_zone(f"{who} {place}"), find_zone(place)
        if whole:
            say(f"In {city(whole)} it is {time_words(whole, now)}.")
            return
        if zone is None:
            say(not_known(place))
            return
        kept = frame.change_settings(person_times=with_place_note(saved, server, who, zone))
        words = "Saved. " + told(who, zone, now)
    say(words if kept else words + " This could not be saved.")
