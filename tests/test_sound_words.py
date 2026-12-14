"""Release 9.23: each sound also written as words in a status bar (sound_words)."""

from dataclasses import replace
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.settings.settings_store import DEFAULT_SETTINGS
from simple_irc.ui import sound_words, sounds
from test_window import WindowTestCase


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
