# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.61: speak through Cthulhu's native D-Bus interface, not Orca compatibility."""

import unittest

import support  # noqa: F401  (finds the program)

from simple_irc.ui.cthulhu_speech import PATH, SERVICE, CthulhuSpeaker, available


class NativeCthulhuTests(unittest.TestCase):
    def setUp(self):
        self.calls = []

    def ask(self, system, service, path, interface, method, arguments):
        self.calls.append((system, service, path, interface, method, tuple(arguments)))
        return "2026.12.01" if method == "GetVersion" else True

    def test_checks_the_native_session_service_without_starting_it(self):
        self.assertTrue(available(self.ask))
        self.assertEqual(self.calls, [(False, SERVICE, PATH, SERVICE, "GetVersion", ())])

    def test_speech_and_braille_use_native_commands(self):
        speaker = CthulhuSpeaker(self.ask)
        speaker.speak("new message", interrupt=True)
        speaker.output("show on braille", interrupt=True)
        speaker.stop()
        self.assertEqual(
            [call[4:] for call in self.calls],
            [
                ("GetVersion", ()),
                ("SpeakText", ("new message", True)),
                ("CancelSpeech", ()),
                ("PresentMessage", ("show on braille",)),
                ("CancelSpeech", ()),
            ],
        )
        for system, service, path, interface, _method, _arguments in self.calls:
            self.assertFalse(system)
            self.assertEqual((service, path, interface), (SERVICE, PATH, SERVICE))

    def test_no_service_and_rejected_requests_are_reported(self):
        def missing(*_arguments):
            raise OSError("no Cthulhu service")

        self.assertFalse(available(missing))
        with self.assertRaisesRegex(OSError, "no Cthulhu service"):
            CthulhuSpeaker(missing)
        speaker = CthulhuSpeaker(lambda *_args: "version" if _args[4] == "GetVersion" else False)
        with self.assertRaisesRegex(OSError, "did not accept SpeakText"):
            speaker.speak("hello")


if __name__ == "__main__":
    unittest.main()
