# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Releases 9.42.1 to 9.42.3: someone's time (/theirtime, Alt+Shift+0), birthdays
(/birthday, Control+Shift+Enter) and counting votes (/poll, Control+S)."""

import unittest
from dataclasses import replace
from datetime import UTC, date, datetime
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.settings.key_bindings import DEFAULT_KEYS
from simple_irc.settings.settings_store import Settings, settings_from_data
from simple_irc.ui import birthdays, their_time
from test_window import WindowTestCase, settle

JANUARY = datetime(2027, 1, 15, 12, 0, tzinfo=UTC).timestamp()
JULY = datetime(2027, 7, 15, 12, 0, tzinfo=UTC).timestamp()


class PlaceTests(unittest.TestCase):
    def test_places(self):
        for typed, zone in (
            ("London", "Europe/London"),
            ("new  york", "America/New_York"),
            ("Europe/Paris", "Europe/Paris"),
            ("Seattle", "America/Los_Angeles"),
            ("New Zealand", "Pacific/Auckland"),
            ("+5:30", "UTC+05:30"),
            ("UTC-3", "UTC-03:00"),
            ("gmt", "UTC+00:00"),
            ("+15", None),
            ("nowhere", None),
        ):
            with self.subTest(typed):
                self.assertEqual(their_time.find_zone(typed), zone)

    def test_every_extra_name_has_a_real_zone(self):
        self.assertEqual([zone for zone in their_time.ALSO if zone not in their_time.zones()], [])

    def test_summer_time(self):
        for zone, winter, summer in (
            ("Europe/London", 0, 1),
            ("America/New_York", -5, -4),
            ("Australia/Sydney", 11, 10),
            ("Asia/Kolkata", 5.5, 5.5),
            ("UTC-03:00", -3, -3),
        ):
            with self.subTest(zone):
                self.assertEqual(their_time.offset_at(zone, JANUARY), winter * 3600)
                self.assertEqual(their_time.offset_at(zone, JULY), summer * 3600)

    def test_a_zone_not_known(self):
        self.assertIsNone(their_time.offset_at("Mars/Base", JANUARY))
        self.assertIsNone(their_time.offset_at("../secret", JANUARY))
        self.assertIn("does not know the time in Base", their_time.told("bob", "Mars/Base", JANUARY))

    def test_words(self):
        with mock.patch("simple_irc.ui.their_time.time.localtime") as here:
            here.return_value.tm_gmtoff = 11 * 3600
            self.assertEqual(
                their_time.told("bob", "Europe/London", JANUARY),
                "For bob in London it is 12:00 PM, Friday, 11 hours behind you.",
            )
            self.assertEqual(
                their_time.told("bob", "UTC+13:00", JANUARY),
                "For bob it is 1:00 AM, Saturday, 2 hours ahead of you.",
            )
            self.assertIn("the same as you", their_time.told("bob", "Australia/Sydney", JANUARY))

    def test_no_list_of_cities(self):
        with mock.patch("simple_irc.ui.their_time.zones", return_value=frozenset()):
            self.assertIn("Use hours from UTC", their_time.not_known("London"))


class BirthdayDateTests(unittest.TestCase):
    def test_typed(self):
        for typed, found in (
            ("bob 3 march", ("bob", "03-03")),
            ("bob march 3", ("bob", "03-03")),
            ("bob 25/12", ("bob", "12-25")),
            ("Aunt Mary 4 march 1960", ("Aunt Mary", "03-04")),
            ("bob 29 feb", ("bob", "02-29")),
            ("bob 31 feb", None),
            ("3 march", None),
            ("bob", None),
        ):
            with self.subTest(typed):
                self.assertEqual(birthdays.read_typed(typed), found)

    def test_days(self):
        self.assertEqual(birthdays.when_words("03-03", date(2026, 12, 16)), "3 March, in 77 days")
        self.assertEqual(birthdays.when_words("12-16", date(2026, 12, 16)), "16 December, today")
        self.assertEqual(birthdays.when_words("01-01", date(2026, 12, 31)), "1 January, tomorrow")
        self.assertEqual(birthdays.days_until("02-29", date(2027, 2, 28)), 0)
        self.assertEqual(birthdays.days_until("02-29", date(2028, 2, 28)), 1)


class WindowTests(WindowTestCase):
    def setUp(self):
        super().setUp()
        self.conn = self.sign_in()
        self.addCleanup(self.frame.birthdays.stop)

    def do(self, text):
        self.frame.commands.handle(text)
        settle()
        return self.speaker.spoken[-1]

    def hear(self, who, text, where="#test"):
        self.conn.handle_line(f":{who}!u@h PRIVMSG {where} :{text}")
        settle()

    def test_nothing_at_first_and_the_keys(self):
        self.assertEqual((Settings().person_times, Settings().birthdays), ((), ()))
        self.assertIsNone(self.frame.poll)
        self.assertIsNone(self.frame.birthdays.timer)
        for key, command in (
            ("Alt+Shift+0", "/theirtime this"),
            ("Ctrl+Shift+Enter", "/birthday"),
            ("Ctrl+S", "/poll"),
        ):
            self.assertEqual([c for k, c, _ in DEFAULT_KEYS if k == key], [command])

    # ---- /theirtime ----

    def test_their_time(self):
        self.assertIn("No one's time is saved", self.do("/theirtime"))
        self.assertTrue(self.do("/theirtime Bob London").startswith("Saved. For Bob in London it is "))
        self.assertTrue(self.do("/theirtime bob").startswith("For bob in London it is "))
        self.assertTrue(self.do("/theirtime").startswith("For bob in London it is "))
        self.assertEqual(self.saved[-1].person_times[0][1:], ("bob", "Europe/London"))
        self.assertIn("Did you mean Paris?", self.do("/theirtime bob Pariss"))
        self.assertEqual(self.do("/theirtime bob off"), "Forgot where bob is.")
        self.assertEqual(self.do("/theirtime bob off"), "No time is saved for bob.")
        self.assertIn("No time is saved for bob.", self.do("/theirtime bob"))

    def test_a_city_alone(self):
        self.assertTrue(self.do("/theirtime Paris").startswith("In Paris it is "))
        self.assertTrue(self.do("/theirtime New York").startswith("In New York it is "))
        self.assertEqual(self.frame.settings.person_times, ())

    def test_their_time_for_a_message(self):
        self.hear("carol", "hi")
        self.frame.review.chat_pos = None
        self.frame.review.step("chat", -1)
        self.assertIn("No time is saved for carol.", self.do("/theirtime this"))
        self.do("/theirtime carol Tokyo")
        self.assertTrue(self.do("/theirtime this").startswith("For carol in Tokyo it is "))

    # ---- /birthday ----

    def on(self, day):
        fake = mock.Mock(wraps=date)
        fake.today.return_value = day
        patch = mock.patch("simple_irc.ui.birthdays.date", fake)
        patch.start()
        self.addCleanup(patch.stop)

    def test_birthday(self):
        self.on(date(2026, 12, 16))
        self.assertIn("No birthdays are saved.", self.do("/birthday"))
        self.assertEqual(self.do("/birthday bob 3 march"), "Saved. bob's birthday is 3 March, in 77 days.")
        self.do("/birthday Aunt Mary dec 25")
        self.assertEqual(
            self.do("/birthday"),
            "2 birthdays. Aunt Mary: 25 December, in 9 days. bob: 3 March, in 77 days.",
        )
        self.assertEqual(self.do("/birthday BOB"), "bob's birthday is 3 March, in 77 days.")
        self.do("/birthday bob 4 march")
        self.assertEqual(self.saved[-1].birthdays, (("Aunt Mary", "12-25"), ("bob", "03-04")))
        self.assertEqual(self.do("/birthday aunt mary off"), "Forgot Aunt Mary's birthday.")
        self.assertIn("No birthday is saved for zed.", self.do("/birthday zed"))

    def test_said_once_on_the_day(self):
        self.on(date(2027, 3, 3))
        self.frame.settings = replace(self.frame.settings, birthdays=(("bob", "03-03"), ("carol", "03-03")))
        with mock.patch.object(self.frame, "quiet_now", return_value=True):
            self.frame.birthdays.check()
            settle()
        self.assertNotIn("Birthdays today: bob and carol.", self.speaker.spoken, "waits for quiet hours")
        for _ in range(2):
            self.frame.birthdays.check()
            settle()
        self.assertEqual(self.speaker.spoken.count("Birthdays today: bob and carol."), 1)
        self.assertEqual(sum("Birthdays today: bob and carol." in line for line in self.lines()), 1)

    def test_saving_todays_says_it_once(self):
        self.on(date(2027, 3, 3))
        self.assertEqual(self.do("/birthday bob 3 march"), "Saved. bob's birthday is 3 March, today.")
        self.assertNotIn("Today is bob's birthday.", self.speaker.spoken)

    def test_birthdays_read_from_the_file(self):
        raw = [["Aunt  Mary", "02-29"], ["bob", "13-01"], ["", "01-01"], 5, ["carol", "03-03"]]
        loaded = settings_from_data({"birthdays": raw}, [])
        self.assertEqual(loaded.birthdays, (("Aunt Mary", "02-29"), ("carol", "03-03")))

    # ---- /poll ----

    def test_poll(self):
        self.assertIn("No poll is running.", self.do("/poll"))
        self.assertIn("needs 2 to 9 choices", self.do("/poll tea"))
        self.assertEqual(self.do("/poll tea, Tea"), "Two of those choices are the same.")
        sent = len(self.conn_lines())
        self.assertIn("1 tea, 2 green tea, 3 coffee", self.do("/poll tea, green tea, coffee"))
        self.assertIn("already running in #test", self.do("/poll a, b"))
        self.hear("bob", "Tea please!")
        self.hear("carol", "green tea")
        self.hear("dave", "3")
        self.hear("erin", "tea or coffee?")  # two choices: not a vote
        self.hear("frank", "steak")  # "tea" is only part of a word
        self.hear("gina", "10")
        self.hear("bob", "coffee actually")  # the newest counts
        self.hear("helen", "tea", "#other")
        self.assertEqual(self.do("/poll"), "Votes in #test: coffee 2, green tea 1, tea 0. 3 votes.")
        self.conn.handle_line(":bob!u@h NICK :bobby")
        self.hear("bobby", "tea")
        self.assertEqual(self.do("/poll"), "Votes in #test: tea 1, green tea 1, coffee 1. 3 votes.")
        self.assertEqual(len(self.conn_lines()), sent, "nothing was sent")
        self.do("/poll send")
        self.assertIn("Votes so far: tea 1, green tea 1, coffee 1. 3 votes.", self.conn_lines()[-1])
        self.assertIn("Poll ended in #test: tea 1", self.do("/poll stop"))
        self.assertIsNone(self.frame.poll)

    def test_poll_counts_on_after_connecting_again(self):
        self.do("/poll tea, coffee")
        self.hear("bob", "tea")
        self.conn.running = False
        with mock.patch("simple_irc.network.server_connection.ServerConnection.start"):
            self.frame.servers.connect(self.conn)
        fresh, poll = self.frame.servers.active, self.frame.poll
        assert fresh is not None and poll is not None
        self.assertIsNot(fresh, self.conn)
        poll.heard(fresh, "#test", "carol", "coffee")
        poll.renamed(fresh, "bob", "rob")
        poll.heard(fresh, "#test", "rob", "coffee")
        self.assertEqual(self.do("/poll"), "Votes in #test: coffee 2, tea 0. 2 votes.")
        self.assertTrue(poll.is_in(fresh, "#test"))

    def test_places_of_two_words_are_not_people(self):
        self.do("/theirtime south London")  # someone really called South
        saved = self.frame.settings.person_times
        for place in sorted(their_time.places()):
            if " " in place:
                with self.subTest(place):
                    self.assertTrue(self.do(f"/theirtime {place}").startswith("In "))
        self.assertEqual(self.frame.settings.person_times, saved)

    def test_poll_score_only_goes_to_its_channel(self):
        self.do("/poll tea, coffee")
        sent = len(self.conn_lines())
        self.conn.channel = "#other"
        self.assertIn("The poll is in #test.", self.do("/poll send"))
        self.assertEqual(len(self.conn_lines()), sent)

    def test_poll_follows_a_renamed_channel(self):
        self.do("/poll tea, coffee")
        self.frame.channel_renamed(self.conn, "#test", "#new")
        settle()
        self.hear("bob", "tea", "#new")
        self.assertEqual(self.do("/poll"), "Votes in #new: tea 1, coffee 0. 1 vote.")

    def conn_lines(self):
        return list(self.conn.sent)


if __name__ == "__main__":
    unittest.main()
