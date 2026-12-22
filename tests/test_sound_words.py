# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.23: each sound also written as words in a status bar (sound_words)."""

from dataclasses import replace
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.settings.settings_store import DEFAULT_SETTINGS
from simple_irc.ui import sound_words, sounds
from test_window import WindowTestCase, settle


class SoundWordsTests(WindowTestCase):
    def setUp(self):
        super().setUp()
        self.frame.sound_files = sounds.make_sound_files()  # in the tests' own folder

    def status(self):
        bar = self.frame.GetStatusBar()
        return bar.GetStatusText() if bar is not None and bar.IsShown() else ""

    def test_off_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.sound_words)
        with mock.patch.object(sounds, "play_file"):
            self.frame.play_sound("mention")
        self.assertEqual(self.status(), "")

    def test_written_even_with_sounds_off(self):
        self.frame.settings = replace(self.frame.settings, sound_words=True, sounds=False)
        sound_words.apply_setting(self.frame)
        self.assertTrue(self.frame.GetStatusBar().IsShown())
        with mock.patch.object(sounds, "play_file") as played:
            self.frame.play_sound("mention", self.frame.servers.active, "#python")
        played.assert_not_called()
        self.assertTrue(self.status().startswith("Sound: a mention of you, #python, "))

    def test_written_when_played(self):
        self.frame.settings = replace(self.frame.settings, sound_words=True, sounds=True)
        with (
            mock.patch.object(sounds, "play_file") as played,
            mock.patch.object(sounds, "at_volume", lambda path, percent: path),
        ):
            self.frame.play_sound("reply|message")
        played.assert_called_once()
        self.assertEqual(self.status().split(",")[0], "Sound: a message")  # the one that played

    def test_hidden_when_switched_off(self):
        self.frame.settings = replace(self.frame.settings, sound_words=True)
        sound_words.apply_setting(self.frame)
        self.frame.settings = replace(self.frame.settings, sound_words=False)
        sound_words.apply_setting(self.frame)
        self.assertFalse(self.frame.GetStatusBar().IsShown())

    def test_every_sound_has_words(self):
        for event in sounds.SOUND_NOTES:
            with self.subTest(event):
                self.assertNotEqual(sound_words.words_for(event), event)


class SoundWordsCommandTests(WindowTestCase):
    """Release 9.30: /soundwords, Control+Shift+8 and the File menu turn it on or off."""

    def said(self, text):
        self.frame.commands.handle(text)
        settle()
        return self.speaker.spoken[-1]

    def test_on_and_off(self):
        said = self.said("/soundwords")
        self.assertTrue(said.startswith("Sounds as words on"))
        self.assertTrue(self.frame.settings.sound_words)
        self.assertTrue(self.saved[-1].sound_words)
        self.assertTrue(self.frame.GetStatusBar().IsShown())
        self.assertEqual(self.said("/soundwords"), "Sounds as words off.")
        self.assertFalse(self.frame.settings.sound_words)
        self.assertFalse(self.frame.GetStatusBar().IsShown())

    def test_on_or_off_chosen(self):
        self.said("/soundwords on")
        self.said("/soundwords on")
        self.assertTrue(self.frame.settings.sound_words)
        self.said("/soundwords off")
        self.assertFalse(self.frame.settings.sound_words)
        self.assertTrue(self.said("/soundwords loud").startswith("Usage: /soundwords"))

    def test_the_key_and_menu(self):
        from simple_irc.settings.key_bindings import DEFAULT_KEYS

        self.assertIn(("Ctrl+Shift+8", "/soundwords", ""), DEFAULT_KEYS)
        self.assertIn("/soundwords", self.frame.menu_commands.values())
