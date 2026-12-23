# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.50: /nowplaying link, Alt+comma, sends a link with what is playing.
No browser is really asked: what the Windows script prints is made up here."""

import unittest
from dataclasses import replace
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder, and Windows never really asked)

from simple_irc.settings.key_bindings import DEFAULT_KEYS, spoken_key
from simple_irc.ui import actions, now_playing
from simple_irc.ui.now_playing import choose, parse
from simple_irc.ui.song_links import SEARCH, SEARCH_LONGEST, search_link, song_link, with_link
from test_now_playing import SPOTIFY_PAUSED, YOUTUBE, answered
from test_window import WindowTestCase, settle

VIDEO = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
ADDRESS = (
    "L\t(3) Gorilla Facts - YouTube - Google Chrome\tyoutube.com/watch?v=dQw4w9WgXcQ&list=PLmine&t=42s\r\n"
)
SPOTIFY = "S\tSpotify.exe\tPlaying\tBlue Song\tThe Band\tBlue Album\r\n"


class LinkTests(unittest.TestCase):
    def test_links_are_cleaned(self):
        track = "4uLU6hMCjMI75M1A2tKUQC"
        for address, wanted in (
            ("youtube.com/watch?v=dQw4w9WgXcQ&list=PLmine&t=42s&si=who", ("YouTube", VIDEO)),
            ("https://m.youtube.com/watch?app=desktop&v=dQw4w9WgXcQ#top", ("YouTube", VIDEO)),
            ("www.youtube.com/shorts/dQw4w9WgXcQ?feature=share", ("YouTube", VIDEO)),
            (
                "music.youtube.com/watch?v=dQw4w9WgXcQ&list=RD",
                ("YouTube Music", "https://music.youtube.com/watch?v=dQw4w9WgXcQ"),
            ),
            (f"spotify:track:{track}", ("Spotify", f"https://open.spotify.com/track/{track}")),
            (
                "soundcloud.com/the-band/blue-song?utm_source=clipboard",
                ("SoundCloud", "https://soundcloud.com/the-band/blue-song"),
            ),
            (
                "theband.bandcamp.com/track/blue-song?from=fan",
                ("Bandcamp", "https://theband.bandcamp.com/track/blue-song"),
            ),
            ("twitch.tv/videos/123?t=1h", ("Twitch", "https://www.twitch.tv/videos/123")),
            ("www.twitch.tv/some_one", ("Twitch", "https://www.twitch.tv/some_one")),
            ("vimeo.com/76979871", ("Vimeo", "https://vimeo.com/76979871")),
        ):
            with self.subTest(address):
                self.assertEqual(song_link(address, "Blue Song"), wanted)

    def test_other_addresses_are_never_used(self):
        for address in (
            "",
            "youtube",
            "youtube.com/feed/history",
            "youtube.com/watch?v=short",
            "youtube.com.evil.example/watch?v=dQw4w9WgXcQ",
            "evil.example/youtube.com/watch?v=dQw4w9WgXcQ",
            "me:secret@youtube.com/watch?v=dQw4w9WgXcQ",
            "youtube.com:8080/watch?v=dQw4w9WgXcQ",
            "javascript://youtube.com/watch?v=dQw4w9WgXcQ",
            "file:///C:/Users/me/song.mp3",
            "http://[bad/watch",
            "mail.google.com/mail/u/0/#inbox",
            "open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC",  # it may play another song
            "spotify:local:band:album:song:200",
            "soundcloud.com/the-band/blue-song/s-SeCrEt",  # a private link
            "soundcloud.com/you/library",
            "theband.bandcamp.com/",
            "twitch.tv/directory",
            "vimeo.com/76979871/abcdef0123",  # an unlisted video
            "blue song youtube.com/watch?v=dQw4w9WgXcQ",
        ):
            with self.subTest(address):
                self.assertEqual(song_link(address, "Blue Song"), ("", ""))

    def test_search(self):
        self.assertEqual(search_link("Blue & Song", "Band"), SEARCH + "Blue+%26+Song+Band")
        for title in ("word " * 100, "歌" * 100, "x" * 900):
            link = search_link(title)
            self.assertGreater(len(link), len(SEARCH))
            self.assertLessEqual(len(link), len(SEARCH) + SEARCH_LONGEST)

    def test_a_long_title_never_cuts_the_link(self):
        for link in (VIDEO, ""):
            text = with_link("is listening to " + "歌" * 300, "歌" * 300, "", link, 380)
            self.assertLessEqual(len(text.encode()), 380)
            self.assertTrue(text.endswith(link or search_link("歌" * 300)))

    def test_address_goes_with_its_own_window(self):
        playing = choose(parse(YOUTUBE + ADDRESS))
        assert playing is not None
        self.assertEqual((playing.site, playing.link), ("YouTube", VIDEO))
        other = "L\tAnother Video - YouTube - Google Chrome\tyoutube.com/watch?v=dQw4w9WgXcQ\r\n"
        playing = choose(parse(YOUTUBE + other))
        assert playing is not None
        self.assertEqual(playing.link, "")
        self.assertEqual([entry.link for entry in parse(SPOTIFY + ADDRESS)], [""])

    def test_mac_rows(self):
        row = (
            "S\tSafari\tPlaying\tGorilla Facts\t\t\tYouTube\thttps://www.youtube.com/watch?v=dQw4w9WgXcQ&t=9"
        )
        self.assertEqual(parse(row)[0].link, VIDEO)
        row = "S\tSpotify\tPlaying\tBlue Song\tThe Band\tBlue Album\t\tspotify:track:4uLU6hMCjMI75M1A2tKUQC"
        playing = parse(row)[0]
        self.assertEqual(playing.source, "Spotify")
        self.assertEqual(playing.link, "https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC")


class CommandTests(WindowTestCase):
    def setUp(self):
        super().setUp()
        windows = mock.patch("simple_irc.ui.now_playing.sys.platform", "win32")
        windows.start()
        self.addCleanup(windows.stop)

    def test_sends_the_link(self):
        conn = self.sign_in()
        with answered(YOUTUBE + ADDRESS):
            self.frame.commands.handle("/nowplaying link")
        settle()
        said = f"is listening to Gorilla Facts by Animal Channel on YouTube: {VIDEO}"
        self.assertIn(f"PRIVMSG #test :\x01ACTION {said}\x01", conn.sent)
        self.assertTrue(any(f"* Apple {said}" in line for line in self.lines()))

    def test_sends_a_search_when_there_is_no_address(self):
        conn = self.sign_in()
        self.frame.settings = replace(self.frame.settings, now_playing_words="is jamming to")
        with answered(SPOTIFY):
            self.frame.commands.handle("/np link")
        self.assertIn(
            "PRIVMSG #test :\x01ACTION is jamming to Blue Song by The Band on Spotify. "
            f"YouTube search: {SEARCH}Blue+Song+The+Band\x01",
            conn.sent,
        )

    def test_a_long_title_is_one_message(self):
        conn = self.sign_in()
        before = len(conn.sent)
        with answered(f"S\tSpotify.exe\tPlaying\t{'long words ' * 60}\tThe Band\t\r\n"):
            self.frame.commands.handle("/np link")
        self.assertEqual(len(conn.sent), before + 1)

    def test_paused_sends_nothing(self):
        conn = self.sign_in()
        before = len(conn.sent)
        with answered(SPOTIFY_PAUSED):
            self.frame.commands.handle("/nowplaying link")
        self.assertEqual(len(conn.sent), before)
        self.assertIn("nothing was sent", self.speaker.spoken[-1])

    def test_not_in_a_channel(self):
        self.frame.commands.handle("/nowplaying link")
        self.assertIn("You are not in a channel", self.speaker.spoken[-1])

    def test_the_browser_is_only_looked_at_for_a_link(self):
        self.sign_in()
        with mock.patch.object(now_playing, "in_background") as background:
            for command in ("/nowplaying", "/nowplaying me"):
                self.frame.commands.handle(command)
                self.assertNotIn("UIAutomationClient", background.call_args.args[0])
            self.frame.song_watch.look()
            self.assertNotIn("UIAutomationClient", background.call_args.args[0])
            self.frame.commands.handle("/nowplaying link")
            self.assertIn("UIAutomationClient", background.call_args.args[0])
        # Windows takes no more than 32767 characters in one command line.
        longest = now_playing.SCRIPT_WITH_FASTPLAY + now_playing.ADDRESSES
        self.assertLess(len(longest) * 2 * 4 / 3, 30000)
        self.assertNotIn("{MT}", longest)

    def test_key_and_action(self):
        self.assertIn(("Alt+,", "/nowplaying link", ""), DEFAULT_KEYS)
        self.assertIn("/nowplaying link", [command for command, _ in actions.ACTIONS])
        with mock.patch("simple_irc.settings.key_bindings.sys.platform", "win32"):
            self.assertEqual(spoken_key("Alt+,"), "Alt+comma")


if __name__ == "__main__":
    unittest.main()
