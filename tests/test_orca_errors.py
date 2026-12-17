"""Release 9.49.5, from issue 25: on Linux, Prism can say Orca failed to speak when it did.
That is not put in the message list, but every real speech error still is. These tests
pretend to be each system, so they run on any of them."""

import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import support  # noqa: F401  (finds the program)

from simple_irc.ui import linux_system, speech
from test_window import WindowTestCase, settle


class PrismSpeakError(OSError):
    """Named as Prism's own is."""


class Failing:
    def __init__(self, name="Orca", error=None):
        self.name = name
        self.error = error or PrismSpeakError("Speak failure")

    def speak(self, text, interrupt=False):
        raise self.error

    output = speak


class OrcaErrorTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(mock.patch.object(speech, "FALSE_FAILURE_LOGGED", False))
        self.enterContext(mock.patch.object(speech, "LAST_SAID", ""))

    def say(self, platform="linux", running=True, braille=False, **backend):
        with (
            mock.patch.object(sys, "platform", platform),
            mock.patch.object(linux_system, "orca_running", return_value=running),
            mock.patch.object(speech, "SPEAKER", Failing(**backend)),
        ):
            speech.say("hello", interrupt=False, braille=braille)

    def test_the_false_one_is_logged_once(self):
        with self.assertLogs("simple_irc", "INFO") as log:
            self.say()
            self.say(braille=True)
        self.assertEqual(len(log.output), 1)
        self.assertNotIn("hello", log.output[0])

    def test_real_ones_are_still_raised(self):
        wrongs: tuple[dict[str, Any], ...] = (
            {"running": False},  # Orca has stopped
            {"platform": "win32"},
            {"platform": "darwin"},
            {"name": "Speech Dispatcher"},
            {"error": RuntimeError("no service")},
        )
        for wrong in wrongs:
            with self.subTest(wrong), self.assertRaises((PrismSpeakError, RuntimeError)):
                self.say(**wrong)

    def test_prism_still_calls_it_that(self):
        from prism.common import PrismSpeakError as real

        self.assertEqual(real.__name__, PrismSpeakError.__name__)

    def test_finding_orca(self):
        with tempfile.TemporaryDirectory() as folder:
            with mock.patch.object(linux_system, "PROC", Path(folder)):
                for number, name in (("12", "bash"), ("self", "orca")):
                    (Path(folder) / number).mkdir()
                    (Path(folder) / number / "comm").write_text(name + "\n", encoding="utf-8")
                self.assertFalse(linux_system.orca_running())
                (Path(folder) / "12" / "comm").write_text("orca\n", encoding="utf-8")
                self.assertTrue(linux_system.orca_running())
            with mock.patch.object(linux_system, "PROC", Path(folder) / "missing"):
                self.assertFalse(linux_system.orca_running())


class MessageListTests(WindowTestCase):
    def errors_with(self, running):
        with (
            mock.patch.object(speech, "false_failure", return_value=running),
            mock.patch.object(speech, "SPEAKER", Failing()),
        ):
            self.frame.add_message("Friend: hello", speak=True)
            settle()
        return [line for line in self.frame.messages.GetStrings() if "Speech error" in line]

    def test_only_a_real_error_gets_a_line(self):
        self.assertEqual(self.errors_with(True), [])
        self.assertEqual(len(self.errors_with(False)), 1)


if __name__ == "__main__":
    unittest.main()
