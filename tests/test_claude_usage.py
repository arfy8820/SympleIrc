"""Release 9.44.1: /claudeusage (Alt+Shift+F12), and answering !usage. A pretend file
stands in for the one the plain-usage mod saves."""

import json
import tempfile
import time
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder)
from support import FakeFrame, make_connection, registered

from simple_irc.network import claude_usage
from simple_irc.settings.key_bindings import DEFAULT_KEYS
from simple_irc.settings.settings_store import DEFAULT_SETTINGS
from test_window import WindowTestCase, settle

HOUR = 3600


def iso(when):
    return datetime.fromtimestamp(when, UTC).isoformat().replace("+00:00", "Z")


class FileCase(unittest.TestCase):
    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / claude_usage.FILE
        patch = mock.patch.object(claude_usage, "figures_path", return_value=self.file)
        patch.start()
        self.addCleanup(patch.stop)

    def save(self, age=0, week=38, hours=42.4, week_resets=27 * HOUR, hours_resets=2 * HOUR):
        now = time.time() + 5  # so the minutes do not round down while a test runs
        limits = [
            {"kind": "five_hour", "percentUsed": hours, "resetsAt": iso(now + hours_resets)},
            {"kind": "seven_day", "percentUsed": week, "resetsAt": iso(now + week_resets)},
            {"kind": "secret\r\nQUIT", "percentUsed": 5, "resetsAt": "x"},
        ]
        self.file.write_text(
            json.dumps({"version": 1, "savedAt": iso(now - age), "limits": limits, "extra": "private"}),
            encoding="utf-8",
        )


SAID = (
    "38 percent of this week's allowance used, resets in 1 day and 3 hours. "
    "42 percent of the five-hour allowance used, resets in 2 hours."
)


class ReadingTests(FileCase):
    def said(self):
        figures = claude_usage.read_figures()
        assert figures is not None
        return claude_usage.words(figures, time.time())

    def test_words(self):
        self.save()
        self.assertEqual(self.said(), SAID)

    def test_old_figures_say_so(self):
        self.save(age=50 * HOUR)
        self.assertEqual(self.said(), SAID + " These figures are 2 days and 2 hours old.")

    def test_reset_since(self):
        self.save(hours_resets=-HOUR)
        self.assertIn("The five-hour allowance has reset since the last figures.", self.said())
        self.assertNotIn("42", self.said())

    def test_files_that_cannot_be_used(self):
        self.assertIsNone(claude_usage.read_figures())
        good = iso(time.time())
        for text in (
            "",
            "{",
            "[]",
            "[" * 9000,
            "\xff",
            json.dumps({"limits": []}),
            json.dumps({"savedAt": good, "limits": []}),
            json.dumps({"savedAt": good, "limits": [1, {}, {"kind": "seven_day", "percentUsed": True}]}),
            json.dumps({"savedAt": good, "limits": [{"kind": "seven_day", "percentUsed": float("nan")}]}),
            json.dumps({"savedAt": good, "limits": [{"kind": ["seven_day"], "percentUsed": 5}]}),
            json.dumps({"savedAt": "never", "limits": [{"kind": "seven_day", "percentUsed": 5}]}),
        ):
            with self.subTest(text[:40]):
                self.file.write_bytes(text.encode("latin-1"))
                self.assertIsNone(claude_usage.read_figures())


class AnswerTests(FileCase):
    def connect(self, **settings):
        conn = registered(make_connection(FakeFrame(**settings)))
        self.save()
        conn.sent.clear()
        return conn

    def test_off_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.claude_usage)
        conn = self.connect()
        conn.handle_line(":bob!u@h PRIVMSG #test :!usage")
        self.assertEqual(conn.sent, [])

    def test_answered_in_a_channel_and_privately(self):
        conn = self.connect(claude_usage=True)
        conn.handle_line(":bob!u@h PRIVMSG #test :!usage")
        conn.handle_line(f":carol!u@h PRIVMSG {conn.nick} : !Usage ")
        self.assertEqual(
            conn.sent, [f"NOTICE bob :Claude usage: {SAID}", f"NOTICE carol :Claude usage: {SAID}"]
        )
        told = [m for m in conn.frame.messages if m.text.startswith("bob asked for your Claude usage.")]
        self.assertEqual([m.speak for m in told], [False])

    def test_not_for_other_words_notices_or_yourself(self):
        conn = self.connect(claude_usage=True)
        for line in (
            ":bob!u@h PRIVMSG #test :what is !usage",
            ":bob!u@h PRIVMSG #test :usage",
            ":bob!u@h PRIVMSG #test :\x01ACTION !usage\x01",
            ":bob!u@h NOTICE #test :!usage",
            f":{conn.nick}!u@h PRIVMSG #test :!usage",
            ":irc.example.org PRIVMSG #test :!usage",
        ):
            conn.handle_line(line)
        self.assertEqual(conn.sent, [])

    def test_ignored_people_get_none(self):
        conn = self.connect(claude_usage=True, ignored=("bob",))
        conn.handle_line(":bob!u@h PRIVMSG #test :!usage")
        self.assertEqual(conn.sent, [])

    def test_no_flooding(self):
        conn = self.connect(claude_usage=True)
        for _ in range(5):
            conn.handle_line(":bob!u@h PRIVMSG #test :!usage")
        self.assertEqual(len(conn.sent), 1)
        for n in range(20):
            conn.handle_line(f":person{n}!u@h PRIVMSG #test :!usage")
        self.assertEqual(len(conn.sent), 3)

    def test_no_figures(self):
        conn = self.connect(claude_usage=True)
        self.file.unlink()
        conn.handle_line(":bob!u@h PRIVMSG #test :!usage")
        self.assertEqual(conn.sent, ["NOTICE bob :" + claude_usage.NONE_TO_SEND])


class CommandTests(FileCase, WindowTestCase):
    def do(self, text):
        self.frame.commands.handle(text)
        settle()
        return self.speaker.spoken[-1]

    def test_command(self):
        conn = self.sign_in()
        self.assertIn(("Alt+Shift+F12", "/claudeusage", ""), DEFAULT_KEYS)
        self.assertIn("There are no Claude usage figures yet.", self.do("/claudeusage"))
        self.assertIn("There are no Claude usage figures yet.", self.do("/claudeusage send"))
        self.save()
        self.assertEqual(self.do("/claudeusage"), SAID + " People cannot ask for it.")
        self.assertEqual(self.do("/claudeusage on"), "People who type !usage are now told your Claude usage.")
        self.assertTrue(self.frame.settings.claude_usage)
        self.assertEqual(self.do("/claudeusage"), SAID + " People can ask with !usage.")
        self.do("/claudeusage send")
        self.assertIn(f"PRIVMSG #test :My Claude usage: {SAID}", conn.sent)
        self.assertIn("no longer", self.do("/claudeusage off"))
        self.assertFalse(self.frame.settings.claude_usage)
        self.assertEqual(self.do("/claudeusage what"), claude_usage.USAGE)


if __name__ == "__main__":
    unittest.main()
