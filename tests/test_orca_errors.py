# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.49.5, from issue 25: on Linux, Prism can say Orca failed to speak when it did.
That is not put in the message list, but every real speech error still is. These tests
pretend to be each system, so they run on any of them."""

import sys
import tempfile
import threading
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import support  # noqa: F401  (finds the program)

from simple_irc.ui import linux_system, speech
from simple_irc.ui.orca_queue import OrcaQueue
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


class Listening:
    """An Orca that is slow to say it stopped, as it is just after a key press."""

    name = "Orca"

    def __init__(self):
        self.heard = []
        self.threads = set()

    def stop(self):
        self.heard.append("stop")
        raise PrismSpeakError("Speak failure")

    def speak(self, text, interrupt=False):
        self.threads.add(threading.current_thread())
        if interrupt:
            raise PrismSpeakError("Speak failure")
        self.heard.append(text)


class OrcaErrorTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(mock.patch.object(speech, "FALSE_FAILURE_LOGGED", False))
        self.enterContext(mock.patch.object(speech, "LAST_SAID", ""))
        self.enterContext(mock.patch.object(speech, "ORCA", OrcaQueue()))
        self.problems = []
        speech.ORCA.report = self.problems.append

    def say(self, platform="linux", running=True, cthulhu=False, braille=False, **backend):
        with (
            mock.patch.object(sys, "platform", platform),
            mock.patch.object(linux_system, "orca_running", return_value=running),
            mock.patch.object(linux_system, "cthulhu_running", return_value=cthulhu),
            mock.patch.object(speech, "SPEAKER", Failing(**backend)),
        ):
            speech.say("hello", interrupt=False, braille=braille)
            speech.ORCA.waiting.join()

    def test_the_false_one_is_logged_once(self):
        with self.assertLogs("simple_irc", "INFO") as log:
            self.say()
            self.say(braille=True)
        self.assertEqual(len(log.output), 1)
        self.assertNotIn("hello", log.output[0])

    def test_real_ones_are_still_raised(self):
        wrongs: tuple[dict[str, Any], ...] = (
            {"platform": "win32"},
            {"platform": "darwin"},
            {"name": "Speech Dispatcher"},
        )
        for wrong in wrongs:
            with self.subTest(wrong), self.assertRaises(PrismSpeakError):
                self.say(**wrong)
        self.assertEqual(self.problems, [])

    def test_prism_false_failure_can_come_from_cthulhu_compatibility_service(self):
        with self.assertLogs("simple_irc", "INFO") as log:
            self.say(running=False, cthulhu=True)
        self.assertIn("screen reader could not speak", log.output[0])
        self.assertNotIn("hello", log.output[0])

    def test_real_ones_from_orca_are_reported(self):
        self.say(running=False)  # Orca has stopped
        self.say(error=RuntimeError("no service"))
        self.assertEqual(self.problems, ["Speak failure", "no service"])

    def test_an_answer_is_said_even_if_orca_is_slow_to_stop(self):
        orca = Listening()
        with mock.patch.object(sys, "platform", "linux"), mock.patch.object(speech, "SPEAKER", orca):
            speech.say("the answer", interrupt=True)
            speech.ORCA.waiting.join()
        self.assertEqual(orca.heard, ["stop", "the answer"])
        self.assertNotIn(threading.current_thread(), orca.threads)  # the window is never held up

    def test_in_order_until_interrupted(self):
        heard, first, go_on = [], threading.Event(), threading.Event()

        def slow():
            first.set()
            go_on.wait(5)
            heard.append("one")

        speech.ORCA.add(slow, interrupt=False)
        self.assertTrue(first.wait(5))
        speech.ORCA.add(lambda: heard.append("not said"), interrupt=False)
        speech.ORCA.add(lambda: heard.append("two"), interrupt=True)
        speech.ORCA.add(lambda: heard.append("three"), interrupt=False)
        go_on.set()
        speech.ORCA.waiting.join()
        self.assertEqual(heard, ["one", "two", "three"])

    def test_prism_still_calls_it_that(self):
        from prism.common import PrismSpeakError as real

        self.assertEqual(real.__name__, PrismSpeakError.__name__)

    def test_finding_orca(self):
        with tempfile.TemporaryDirectory() as folder:
            with mock.patch.object(linux_system, "PROC", Path(folder)):
                for number, name in (("12", "bash"), ("self", "orca"), ("14", "cthulhu")):
                    (Path(folder) / number).mkdir()
                    (Path(folder) / number / "comm").write_text(name + "\n", encoding="utf-8")
                self.assertFalse(linux_system.orca_running())
                self.assertTrue(linux_system.cthulhu_running())
                self.assertTrue(linux_system.screen_reader_running())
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
            settle()  # the window shows it, and has it said
            speech.ORCA.waiting.join()  # on Linux that is from a thread of its own
            settle()
        return [line for line in self.frame.messages.GetStrings() if "Speech error" in line]

    def test_an_error_from_orcas_thread_gets_a_line(self):
        thread = threading.Thread(target=self.frame.speech_problem, args=("no service",))
        thread.start()
        thread.join()
        settle()
        self.assertIn("Speech error: no service", "\n".join(self.frame.messages.GetStrings()))

    def test_only_a_real_error_gets_a_line(self):
        self.assertEqual(self.errors_with(True), [])
        self.assertEqual(len(self.errors_with(False)), 1)


if __name__ == "__main__":
    unittest.main()
