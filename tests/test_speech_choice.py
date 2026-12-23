# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Other screen readers, and braille (release 2.11): ui/speech.py's choices,
the Speech tab's Speak with, voice and speed, and braille. A pretend speech
library stands in for the real one, so nothing here really speaks."""

import sys
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest import mock

import wx

import support  # noqa: F401  (finds the program)

from simple_irc.settings.settings_store import DEFAULT_SETTINGS, SPEAK_WITH, clean_speech_choice
from simple_irc.ui import cthulhu_speech, speech
from simple_irc.ui.settings_dialog import SettingsDialog
from test_window import WindowTestCase, press, settle

ENGINE = speech.ENGINES[-1]
ENGINE_NAME = {"darwin": "AVSpeech", "linux": "Speech Dispatcher"}.get(sys.platform, "SAPI")
UNAVAILABLE = {"darwin": "voiceover", "linux": "orca"}.get(sys.platform, "jaws")
UNAVAILABLE_NAME = speech.label_of(UNAVAILABLE)


class PretendBackend:
    def __init__(self, name, engine=False):
        self.name = name
        self.features = SimpleNamespace(is_speech_engine=engine)
        self.voices = ["Zira", "David"] if engine else []
        self.voice = 0
        self.rate = 0.5
        self.said = []

    @property
    def voices_count(self):
        return len(self.voices)

    def get_voice_name(self, index):
        return self.voices[index]

    def speak(self, text, interrupt=False):
        self.said.append(("speak", text))

    def output(self, text, interrupt=False):
        self.said.append(("output", text))


class PretendContext:
    """Knows NVDA (the best one running) and SAPI. JAWS is not running."""

    def create_best(self):
        return PretendBackend("NVDA")

    def id_of(self, name):
        return name

    def create(self, name):
        if name in ("JAWS", "VoiceOver", "Orca"):
            raise RuntimeError(f"{name} is not running")
        return PretendBackend(name, engine=name in ("SAPI", "OneCore", "AVSpeech", "Speech Dispatcher"))


class ChoiceTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(mock.patch.object(speech, "PRISM_CONTEXT", PretendContext()))
        self.enterContext(mock.patch.object(speech, "SPEAKER", PretendBackend("NVDA")))

    def test_the_same_choices_everywhere(self):
        choices = (*speech.WINDOWS_CHOICES, *speech.MAC_CHOICES, *speech.LINUX_CHOICES)
        self.assertEqual(set(SPEAK_WITH), {key for key, _, _ in choices})

    @unittest.skipUnless(sys.platform == "linux", "requires Prism's Linux backends")
    def test_linux_names_are_ones_prism_knows(self):
        import prism

        context = prism.Context()
        for _key, _label, name in speech.LINUX_CHOICES:
            if name is not None:
                self.assertTrue(context.id_of(name), name)

    def test_checked_when_read(self):
        self.assertEqual(
            clean_speech_choice({"speak_with": "eloquence", "voice_name": 5, "voice_rate": 300}),
            {"speak_with": "auto", "voice_name": "", "voice_rate": 50},
        )
        self.assertEqual(
            clean_speech_choice({"speak_with": "sapi", "voice_name": " David ", "voice_rate": 80}),
            {"speak_with": "sapi", "voice_name": "David", "voice_rate": 80},
        )

    def test_a_windows_voice_with_its_voice_and_speed(self):
        told = speech.use(replace(DEFAULT_SETTINGS, speak_with=ENGINE, voice_name="David", voice_rate=80))
        self.assertEqual(told, f"Speaking with {ENGINE_NAME}.")
        speaker = speech.SPEAKER
        assert isinstance(speaker, PretendBackend)
        self.assertEqual((speaker.name, speaker.voice, speaker.rate), (ENGINE_NAME, 1, 0.8))

    def test_one_that_cannot_be_used(self):
        told = speech.use(replace(DEFAULT_SETTINGS, speak_with=UNAVAILABLE))
        self.assertIn(
            f"{UNAVAILABLE_NAME} could not be used ({UNAVAILABLE_NAME} is not running), "
            "so speaking with NVDA",
            told,
        )
        self.assertEqual(getattr(speech.SPEAKER, "name", None), "NVDA")

    def test_cthulhu_choice_uses_its_native_dbus_service(self):
        self.assertIn(("cthulhu", "Cthulhu", None), speech.LINUX_CHOICES)
        calls = []

        def ask(system, service, path, interface, method, arguments):
            calls.append((service, path, interface, method, tuple(arguments)))
            return "2026.12.01" if method == "GetVersion" else True

        with (
            mock.patch.object(cthulhu_speech, "bus_ask", side_effect=ask),
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.object(speech, "CHOICES", speech.LINUX_CHOICES),
            mock.patch.object(speech, "CHOICE_KEYS", tuple(key for key, _, _ in speech.LINUX_CHOICES)),
        ):
            told = speech.use(replace(DEFAULT_SETTINGS, speak_with="cthulhu"))
        self.assertEqual(told, "Speaking with Cthulhu.")
        self.assertEqual(calls[0][1:], (cthulhu_speech.PATH, cthulhu_speech.SERVICE, "GetVersion", ()))
        self.assertIsInstance(speech.SPEAKER, cthulhu_speech.CthulhuSpeaker)

    def test_auto_uses_native_cthulhu_when_its_service_is_running(self):
        calls = []

        def ask(system, service, path, interface, method, arguments):
            calls.append(method)
            return "2026.12.01" if method == "GetVersion" else True

        with (
            mock.patch.object(cthulhu_speech, "bus_ask", side_effect=ask),
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.object(speech, "CHOICES", speech.LINUX_CHOICES),
            mock.patch.object(speech, "CHOICE_KEYS", tuple(key for key, _, _ in speech.LINUX_CHOICES)),
        ):
            told = speech.use(DEFAULT_SETTINGS)
        self.assertEqual(told, "Speaking with Cthulhu.")
        self.assertEqual(calls, ["GetVersion", "GetVersion"])

    def test_missing_cthulhu_falls_back_with_a_clear_message(self):
        with (
            mock.patch.object(cthulhu_speech, "bus_ask", side_effect=OSError("no service")),
            mock.patch.object(speech.linux_system, "cthulhu_running", return_value=False),
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.object(speech, "CHOICES", speech.LINUX_CHOICES),
            mock.patch.object(speech, "CHOICE_KEYS", tuple(key for key, _, _ in speech.LINUX_CHOICES)),
        ):
            told = speech.use(replace(DEFAULT_SETTINGS, speak_with="cthulhu"))
        self.assertIn("Cthulhu could not be used (no service)", told)
        self.assertTrue(told.endswith("speaking with NVDA."))

    def test_a_screen_reader_keeps_its_own_voice(self):
        speech.use(replace(DEFAULT_SETTINGS, speak_with="nvda", voice_name="David", voice_rate=90))
        self.assertEqual(getattr(speech.SPEAKER, "rate", None), 0.5)

    def test_braille(self):
        speaker = speech.SPEAKER
        assert isinstance(speaker, PretendBackend)
        speech.say("one", interrupt=False)
        speech.say("two", interrupt=False, braille=True)
        self.assertEqual(speaker.said, [("speak", "one"), ("output", "two")])

    def test_voices_listed(self):
        self.assertEqual(speech.voice_names(ENGINE), ["Zira", "David"])
        self.assertEqual(speech.voice_names("nvda"), [])

    def test_no_speech_library(self):
        with mock.patch.object(speech, "PRISM_CONTEXT", None), mock.patch.object(speech, "SPEAKER", None):
            self.assertIn("Speech is not available", speech.use(DEFAULT_SETTINGS))
            speech.say("nothing", interrupt=False)  # does nothing, and does not fail


class SpeechTabTests(WindowTestCase):
    def dialog(self, settings):
        dialog = SettingsDialog(None, settings)  # pyright: ignore[reportArgumentType]
        self.addCleanup(dialog.Destroy)
        return dialog

    def test_voices_follow_the_choice(self):
        dialog = self.dialog(DEFAULT_SETTINGS)
        self.assertEqual(dialog.voice_choice.GetString(0), "The screen reader's own voice")
        dialog.speak_with.SetSelection(speech.CHOICE_KEYS.index(ENGINE))
        dialog.fill_voices()
        self.assertEqual(
            [dialog.voice_choice.GetString(i) for i in range(dialog.voice_choice.GetCount())],
            ["Its own default voice", "Zira", "David"],
        )
        dialog.voice_choice.SetSelection(2)
        dialog.rate_box.SetValue(65)
        got = dialog.get_settings()
        self.assertEqual((got.speak_with, got.voice_name, got.voice_rate), (ENGINE, "David", 65))
        press(dialog.test_voice_button)
        self.assertEqual(self.previews, [(ENGINE, "David", 65, "This is how new messages will sound.")])

    def test_changing_it_switches_speech(self):
        def choose_sapi(dialog):
            if isinstance(dialog, SettingsDialog):
                dialog.speak_with.SetSelection(speech.CHOICE_KEYS.index(ENGINE))
                dialog.fill_voices()
                return wx.ID_OK
            return wx.ID_CANCEL

        with mock.patch.object(self, "show_modal", side_effect=choose_sapi):
            self.frame.open_settings()
        settle()
        self.assertEqual(getattr(self, "speech_used", []), [ENGINE])
        self.assertIn(f"Speaking with {ENGINE}.", self.speaker.spoken)

    def test_nothing_changed_nothing_switched(self):
        with mock.patch.object(self, "show_modal", return_value=wx.ID_OK):
            self.frame.open_settings()
        self.assertEqual(getattr(self, "speech_used", []), [])

    @unittest.skipUnless(support.MAC, "Prism VoiceOver startup is specific to macOS")
    def test_mac_initialises_speech_only_after_the_window_is_shown(self):
        with mock.patch.object(speech, "initialise") as initialise:
            self.assertFalse(self.frame.IsShown())
            self.assertFalse(any(line.startswith("Speech is ready") for line in self.speaker.spoken))
            self.frame.Show()
            settle()
            initialise.assert_called_once_with()
            self.assertIn("Speech is ready, using test speech.", self.speaker.spoken)


class BrailleTests(WindowTestCase):
    settings_changes = {"braille": True}

    def test_new_messages_go_to_braille(self):
        self.frame.add_message("hello braille", speak=True)
        settle()
        self.assertIn("hello braille", getattr(self.speaker, "brailled", []))


if __name__ == "__main__":
    unittest.main()
