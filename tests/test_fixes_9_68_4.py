# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.68.4: numbers 18, 19 and 32 of the spot audit. /history finds older
messages, clock times are right when the clocks change, and a saved file is on
the disk before it takes the old one's place."""

import os
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

import support  # noqa: F401 - finds the program

from simple_irc.settings import paths
from simple_irc.ui.reminders import seconds_until
from simple_irc.ui.until_clock import until_text
from test_ircv3 import T1, T2, connected

T0 = "2026-12-05T09:00:00.000Z"
HOUR = 3600
set_time_zone = getattr(time, "tzset", None)  # not on Windows


class HistoryCommandTests(unittest.TestCase):
    def setUp(self):
        self.conn = connected(caps=("server-time", "batch", "draft/chathistory"))

    def history(self, *lines):
        self.conn.handle_line(":srv BATCH +h chathistory #test")
        for line in lines:
            self.conn.handle_line(f"@batch=h;{line}")
        self.conn.handle_line(":srv BATCH -h")

    def test_asks_for_older_than_what_you_have(self):
        self.conn.handle_line(f"@time={T1} :bob!u@h PRIVMSG #test :hi")
        self.conn.handle_line(f"@time={T2} :bob!u@h PRIVMSG #test :again")
        self.conn.handle_command("history", "")
        self.assertEqual(self.conn.sent[-1], f"CHATHISTORY BEFORE #test timestamp={T1} 50")

    def test_each_time_goes_further_back(self):
        self.conn.handle_line(f"@time={T2} :bob!u@h PRIVMSG #test :hi")
        self.conn.handle_command("history", "1")
        self.history(f"time={T1} :bob!u@h PRIVMSG #test :older")
        self.conn.handle_command("history", "1")
        self.assertEqual(self.conn.sent[-1], f"CHATHISTORY BEFORE #test timestamp={T1} 1")

    def test_gets_past_people_you_ignore(self):
        self.conn.handle_line(f"@time={T2} :bob!u@h PRIVMSG #test :hi")
        with mock.patch.object(self.conn, "is_ignored", return_value=True):
            self.history(f"time={T0} :pest!u@h PRIVMSG #test :noise")
        self.conn.handle_command("history", "")
        self.assertEqual(self.conn.sent[-1], f"CHATHISTORY BEFORE #test timestamp={T0} 50")

    def test_starts_from_the_latest_after_joining_again(self):
        self.conn.handle_line(f"@time={T1} :bob!u@h PRIVMSG #test :hi")
        self.conn.handle_line(":Apple!u@h JOIN #test")
        self.conn.handle_command("history", "")
        self.assertEqual(self.conn.sent[-1], "CHATHISTORY LATEST #test * 50")

    def test_finding_nothing_is_said_only_if_you_asked(self):
        self.history()
        self.assertFalse(self.conn.frame.last().speak)
        self.conn.handle_command("history", "")
        self.history()
        self.assertEqual(self.conn.frame.last().text, "No earlier messages in #test.")
        self.assertTrue(self.conn.frame.last().speak)
        self.history()
        self.assertFalse(self.conn.frame.last().speak)


@unittest.skipIf(set_time_zone is None, "Windows cannot change the time zone of one program")
class ClocksChangeTests(unittest.TestCase):
    """In Sydney the clocks go forward on 3 October 2027, and back on 4 April 2027."""

    def setUp(self):
        change = mock.patch.dict(os.environ, {"TZ": "AEST-10AEDT,M10.1.0,M4.1.0/3"})
        change.start()
        assert set_time_zone is not None
        set_time_zone()
        self.addCleanup(set_time_zone)
        self.addCleanup(change.stop)  # runs before the one above

    def test_forward(self):
        self.assertEqual(seconds_until(8, 0, datetime(2027, 10, 2, 22, 0)), 9 * HOUR)

    def test_back(self):
        self.assertEqual(seconds_until(8, 0, datetime(2027, 4, 3, 22, 0)), 11 * HOUR)

    def test_an_ordinary_night(self):
        self.assertEqual(seconds_until(8, 0, datetime(2027, 6, 1, 22, 0)), 10 * HOUR)

    def test_until(self):
        self.assertEqual(until_text(8, 0, datetime(2027, 4, 3, 22, 0)), "11 hours until 8:00 AM tomorrow.")
        self.assertEqual(
            until_text(23, 30, datetime(2027, 4, 4, 1, 0)), "23 hours and 30 minutes until 11:30 PM."
        )


class WriteSafelyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "settings.json"
        self.path.write_text("old", encoding="utf-8")

    def test_on_the_disk_before_it_takes_the_old_ones_place(self):
        done = []
        real_sync, real_replace = os.fsync, os.replace

        def sync(number):
            self.assertEqual(os.fstat(number).st_size, len("new"), "all of it is written by now")
            done.append("sync")
            real_sync(number)

        def replace(old, new):
            done.append("replace")
            real_replace(old, new)

        with mock.patch.object(paths.os, "fsync", sync), mock.patch.object(paths.os, "replace", replace):
            paths.write_safely(self.path, "new")
        self.assertEqual(done, ["sync", "replace"])
        self.assertEqual(self.path.read_text(encoding="utf-8"), "new")

    def test_the_old_file_stays_if_the_disk_fails(self):
        with (
            mock.patch.object(paths.os, "fsync", side_effect=OSError("disk")),
            self.assertRaises(OSError),
        ):
            paths.write_safely(self.path, "new")
        self.assertEqual(self.path.read_text(encoding="utf-8"), "old")


if __name__ == "__main__":
    unittest.main()
