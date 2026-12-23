# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.72: numbers 11, 12, 13, 14, 17 and 22 of the spot audit and 42 and 43 of the
high audit of 22 December 2026, each tried the way it went wrong."""

import unittest
from datetime import datetime

from support import FakeFrame, make_connection

from simple_irc.network.said_lines import YOURS, before_words
from simple_irc.ui.alerts import describe, who_said
from simple_irc.ui.missed import MissedLine
from simple_irc.ui.reminders import how_long
from test_window import WindowTestCase, settle

DAY = 86400


class HowLongTests(unittest.TestCase):
    """11: a topic set three years ago was "26280 hours ago"."""

    def test_days_months_and_years(self):
        for seconds, words in (
            (45, "45 seconds"),
            (5400, "1 hour and 30 minutes"),
            (DAY - 60, "23 hours and 59 minutes"),
            (DAY, "1 day"),
            (3 * DAY + 4 * 3600 + 120, "3 days and 4 hours"),
            (59 * DAY, "59 days"),
            (150 * DAY, "5 months"),
            (3 * 365 * DAY, "3 years"),
        ):
            self.assertEqual(how_long(seconds), words)


class WhoSaidTests(unittest.TestCase):
    """12: notes after a name hid who spoke."""

    def test_notes_are_passed_over(self):
        for text in (
            "bob, replying to you: yes",
            "My Server, python, bob, replying to an earlier message: yes",
            "bob (bot): yes",
            "python, bob (bot), to operators, replying to Ann: yes",
            "Private message from bob, about #python, replying to you: yes",
            "Notice from bob, to operators in #test: yes",
            "* bob, replying to you yes",
        ):
            self.assertEqual(who_said(text, "bob"), ("bob", "yes"), text)

    def test_only_the_sender_is_taken(self):
        self.assertIsNone(before_words("bobby: hi", "bob"))
        self.assertEqual(
            who_said("bob: carol, replying to you: hi", "bob"), ("bob", "carol, replying to you: hi")
        )
        self.assertEqual(who_said("bob: hi"), ("bob", "hi"), "a direct chat does not say who")

    def test_notifications_and_missed_messages_name_them(self):
        text = "bob, replying to you: yes"
        self.assertEqual(
            describe(text, "#python", "Libera", False, "bob"), ("bob mentioned you in #python", "yes")
        )
        now = datetime(2026, 12, 22, 12, 0)
        line = MissedLine(text, now, "id", "Libera", "#python", "bob")
        self.assertEqual(line.describe(now, False), "bob in #python, just now: yes")

    def test_your_own(self):
        for text in ("You: hi", "python, You, replying to bob: hi", "You to bob, replying to you: hi"):
            self.assertIsNotNone(YOURS.search(text), text)
        self.assertIsNone(YOURS.search("bob: Yours: hi"))


class ReplyReadingTests(WindowTestCase):
    """12, in the window: /usethis, /answered and /mineback."""

    settings_changes = {"replies": True}

    def test_keys_that_need_the_words(self):
        conn = self.sign_in()
        frame = self.frame
        conn.handle_line("@msgid=a1 :carol!u@h PRIVMSG #test :shall we?")
        conn.handle_line("@msgid=a2;+draft/reply=a1 :bob!u@h PRIVMSG #test :carol: yes")
        settle()
        review = frame.review
        place = len(review.history) - 1
        self.assertIn("bob, replying to carol: carol: yes", review.history[place])
        self.assertEqual(review.body_of(place), "carol: yes")
        self.assertEqual(review.words_of(place), "carol: yes")
        self.assertTrue(review.mine("test, You, replying to carol: hi"))
        self.assertTrue(review.mine("* Apple, replying to carol waves"))
        self.assertFalse(review.mine("* bob, replying to Apple waves"))


class ChannelTestCase(unittest.TestCase):
    settings: dict = {}

    def setUp(self):
        self.frame = FakeFrame(**self.settings)
        self.conn = make_connection(self.frame)
        self.frame.active = self.conn
        for line in (":srv 001 Apple :hi", ":Apple!u@h JOIN #test", ":Apple!u@h JOIN #python"):
            self.conn.handle_line(line)

    def say(self, line):
        self.conn.handle_line(line)
        return self.frame.messages[-1]


class HushedNoticeTests(ChannelTestCase):
    """13: /hush did not cover notices, which many bots use."""

    settings = {"hushed": ("robot",)}

    def test_a_channel_notice_is_shown_not_spoken(self):
        shown = self.say(":robot!u@h NOTICE #test :build passed")
        self.assertEqual(
            (shown.text, shown.speak, shown.sound), ("Notice from robot: build passed", False, None)
        )

    def test_the_rest_is_spoken(self):
        for line in (
            ":robot!u@h NOTICE #test :Apple, build failed",  # it names you
            ":robot!u@h NOTICE Apple :a private one",
            ":bob!u@h NOTICE #test :someone else",
        ):
            shown = self.say(line)
            self.assertEqual((shown.speak, shown.sound), (True, "notice"), line)


class OperatorMessageTests(ChannelTestCase):
    """14: a message to a channel's operators did not say which channel."""

    def test_messages_and_notices(self):
        shown = self.say("@msgid=m1 :bob!u@h PRIVMSG @#test :spam again")
        self.assertEqual((shown.text, shown.place), ("test, bob, to operators: spam again", "#test"))
        self.assertIsNone(shown.ref, "a reply would go to everyone")
        self.assertEqual(shown.who, ("bob", ""), "always with its name, so you hear it is for operators")
        shown = self.say(":bob!u@h PRIVMSG +#test :\x01ACTION nods\x01")
        self.assertEqual(shown.text, "test, * bob, to operators and people with voice nods")
        shown = self.say(":ChanServ!s@s NOTICE @#test :bob was opped")
        self.assertEqual(
            (shown.text, shown.place), ("Notice from ChanServ, to operators in #test: bob was opped", "#test")
        )
        self.assertEqual(self.conn.queries, [])

    def test_a_script_answers_only_them(self):
        self.say(":bob!u@h PRIVMSG @#test :secret")
        event, details = self.frame.script_events[-1][0], self.frame.script_events[-1][1]
        self.assertEqual((event, details["chan"], details["target"]), ("TEXT", "", "bob"))

    def test_which_names_are_a_group(self):
        target = self.conn.group_target
        self.assertEqual(target("@#TEST"), ("#test", "operators"))
        self.assertEqual(target("@+#test")[1], "operators and people with voice")
        self.assertEqual(target("&#test"), ("#test", "admins"))
        for same in ("#test", "bob", "@#elsewhere", "&local", "@", ""):
            self.assertEqual(target(same), (same, ""))
        self.conn.joined.append("&local")
        self.assertEqual(target("@&local"), ("&local", "operators"))
        self.assertEqual(target("&local"), ("&local", ""))

    def test_your_own(self):
        self.conn.show_echo("PRIVMSG", "@#test", "hello ops")
        shown = self.frame.messages[-1]
        self.assertEqual(shown.text, "test, You, to operators: hello ops")
        self.conn.show_echo("NOTICE", "@#test", "hello ops")
        self.assertEqual(self.frame.messages[-1].text, "Notice to operators in #test: hello ops")
        self.assertEqual(self.conn.queries, [], "no conversation called @#test opens")


class PartTests(ChannelTestCase):
    """42: /part in a private conversation asked to leave a channel called bob."""

    def test_nothing_is_sent(self):
        self.conn.open_query("bob")
        self.conn.channel = "bob"
        self.conn.sent.clear()
        self.conn.handle_command("part", "")
        self.assertEqual(self.conn.sent, [])
        self.assertIn("talking privately with bob", self.frame.messages[-1].text)
        self.conn.channel = "#test"
        self.conn.handle_command("part", "")
        self.assertEqual(self.conn.sent, ["PART #test"])


class RenamedPersonTests(ChannelTestCase):
    """43: bob becoming bobby, with both conversations open, listed bobby twice."""

    def test_two_conversations_become_one(self):
        self.conn.channel = "#test"
        for nick, text in (("bobby", "one"), ("carol", "x"), ("bob", "two"), ("bob", "three")):
            self.conn.handle_line(f":{nick}!u@h PRIVMSG Apple :{text}")
        self.conn.handle_line(":bob!u@h NICK bobby")
        self.assertEqual(sorted(self.conn.queries), ["bobby", "carol"])
        self.assertEqual(self.conn.unread["bobby"], (3, 3, "bobby"))
        self.assertEqual(len(self.conn.unread_lines["bobby"]), 3)
        self.assertNotIn("bob", self.conn.unread)

    def test_one_conversation_still_follows(self):
        self.conn.open_query("bob")
        self.conn.channel = "bob"
        self.conn.handle_line(":bob!u@h NICK Bob")
        self.conn.handle_line(":Bob!u@h NICK robert")
        self.assertEqual((self.conn.queries, self.conn.channel), (["robert"], "robert"))
        self.conn.handle_line(":dave!u@h NICK david")
        self.assertEqual(self.conn.queries, ["robert"], "no conversation, so none is made")


class TypingTests(WindowTestCase):
    settings_changes = {"ask_repeat": True, "capital_start": True, "shift_enter_action": True}

    def setUp(self):
        super().setUp()
        self.conn = self.sign_in()
        self.conn.sent.clear()

    def enter(self, text):
        self.frame.input_box.SetValue(text)
        self.frame.commands.on_enter(None)  # pyright: ignore[reportArgumentType]
        settle()

    def said(self):
        return [line for line in self.conn.sent if line.startswith("PRIVMSG")]

    def test_repeat_is_noticed_after_a_capital(self):
        """17: the question never came if a capital or a fix changed the text."""
        self.enter("hello all")
        self.assertEqual(self.said(), ["PRIVMSG #test :Hello all"])
        self.enter("hello all")
        self.assertEqual(len(self.said()), 1, "asked first")
        self.enter("hello all")
        self.assertEqual(len(self.said()), 2)
        self.enter("Hello all")
        self.assertEqual(len(self.said()), 2, "typed as it was sent: asked too")
        self.enter("something else")
        self.assertEqual(len(self.said()), 3)

    def test_shift_enter_after_kept_lines(self):
        """22: "/me waves" was sent as those words."""
        self.frame.several.kept = ["First", "Second"]
        self.frame.input_box.SetValue("waves")
        self.assertTrue(self.frame.typing.send_as_action())
        settle()
        self.assertEqual(
            self.said(),
            ["PRIVMSG #test :First", "PRIVMSG #test :Second", "PRIVMSG #test :\x01ACTION waves\x01"],
        )
        self.assertEqual((self.frame.several.kept, self.frame.input_box.GetValue()), ([], ""))


if __name__ == "__main__":
    unittest.main()
