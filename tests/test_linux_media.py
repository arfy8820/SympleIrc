# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Now playing and /media on Linux, through MPRIS (linux_media.py, release 9.54),
with pretend players answering over a pretend D-Bus."""

import sys
import unittest
from unittest import mock

import support

from simple_irc.ui import linux_media, now_playing
from simple_irc.ui.linux_idle import Boxed

SERVICE = "org.mpris.MediaPlayer2.spotify"


class FakeBus:
    """Players answering D-Bus questions, recording what they were asked to do."""

    def __init__(self, players=None, refuse=()):
        self.players = players if players is not None else {SERVICE: self.spotify()}
        self.refuse = set(refuse)  # methods that fail
        self.done = []

    @staticmethod
    def spotify(**changes):
        player = {
            "Identity": "Spotify",
            "PlaybackStatus": "Playing",
            "Metadata": {
                "xesam:title": "Song\tOne",
                "xesam:artist": ["Artist", "Friend"],
                "xesam:album": "Album",
                "xesam:url": "https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC",
                "mpris:length": 225_000_000,
            },
            "Position": 83_000_000,
            "Shuffle": False,
            "LoopStatus": "None",
            "CanGoNext": True,
            "CanSeek": True,
        }
        player.update(changes)
        return player

    def __call__(self, system, service, path, interface, method, arguments=()):
        if system:
            raise OSError("not the system bus")
        if method in self.refuse:
            raise OSError(f"{method} failed")
        if method == "ListNames":
            return ["org.freedesktop.DBus", ":1.5", *self.players]
        player = self.players.get(service)
        if player is None:
            raise OSError("The name is not activatable")
        if method == "Get":
            name = arguments[1]
            if name not in player:
                raise OSError("No such property")
            return player[name]
        if method == "GetAll":
            return {key: value for key, value in player.items() if key != "Identity"}
        if method == "Set":
            _, name, boxed = arguments
            self.done.append(("Set", service, name, boxed.value))
            player[name] = boxed.value
            return None
        self.done.append((method, service, *arguments))
        if method == "PlayPause":
            player["PlaybackStatus"] = "Paused" if player["PlaybackStatus"] == "Playing" else "Playing"
        elif method == "Pause":
            player["PlaybackStatus"] = "Paused"
        elif method == "Next":
            player["Metadata"] = {"xesam:title": "Song Two", "xesam:artist": ["Artist"]}
        elif method == "Seek":
            player["Position"] = max(0, player["Position"] + arguments[0])
        return None


def answer(action, bus, delta=0):
    return linux_media.answer(action, delta, ask=bus, wait=lambda seconds: None)


class QueryTests(unittest.TestCase):
    def test_what_plays_reads_as_the_windows_lines_do(self):
        output = answer("query", FakeBus())
        found = now_playing.parse(output)
        self.assertEqual(len(found), 1)
        playing = found[0]
        self.assertEqual((playing.app, playing.status), ("Spotify", "Playing"))
        self.assertEqual(playing.title, "Song One", "a tab in a title would break the line")
        self.assertEqual(playing.artist, "Artist, Friend")
        self.assertEqual(playing.album, "Album")
        self.assertEqual(playing.site, "", "a player's own name is said, not a site")
        self.assertEqual(playing.link, "", "Spotify pages are never sent (song_links.py)")
        self.assertEqual(
            now_playing.heard(playing),
            "Playing in Spotify: Song One by Artist, Friend, from Album.",
        )

    def test_a_browser_says_the_site_and_its_link(self):
        video = {"xesam:title": "A Video", "xesam:url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=x"}
        player = FakeBus.spotify(Identity="Mozilla Firefox", Metadata=video)
        bus = FakeBus({"org.mpris.MediaPlayer2.firefox.instance_1_23": player})
        playing = now_playing.parse(answer("query", bus))[0]
        self.assertEqual((playing.app, playing.site), ("Firefox", "YouTube"))
        self.assertEqual(
            playing.link, "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "only the video, not the list"
        )
        self.assertEqual(now_playing.shared(playing), "is listening to A Video on YouTube")

    def test_nothing_running(self):
        self.assertEqual(answer("query", FakeBus({})), "")
        self.assertEqual(now_playing.parse(""), [])

    def test_the_playing_one_is_chosen(self):
        bus = FakeBus(
            {
                "org.mpris.MediaPlayer2.vlc": FakeBus.spotify(
                    Identity="VLC media player", PlaybackStatus="Paused"
                ),
                "org.mpris.MediaPlayer2.firefox.instance_1_23": FakeBus.spotify(Identity="Mozilla Firefox"),
            }
        )
        chosen = now_playing.choose(now_playing.parse(answer("query", bus)))
        self.assertEqual(chosen.app if chosen else None, "Firefox")

    def test_a_player_without_a_name_is_named_from_its_service(self):
        player = FakeBus.spotify()
        del player["Identity"]
        bus = FakeBus({"org.mpris.MediaPlayer2.firefox.instance_1_23": player})
        self.assertEqual(now_playing.parse(answer("query", bus))[0].app, "Firefox")

    def test_a_player_that_does_not_answer_is_left_out(self):
        bus = FakeBus({SERVICE: FakeBus.spotify()})
        bus.refuse.add("GetAll")
        self.assertEqual(answer("query", bus), "")

    def test_no_dbus_is_a_problem_said(self):
        def broken(*args):
            raise OSError("no D-Bus")

        with self.assertRaises(OSError):
            linux_media.answer("query", ask=broken)


class ControlTests(unittest.TestCase):
    def test_pause_then_says_what_plays(self):
        bus = FakeBus()
        output = answer("pause", bus)
        self.assertIn(("PlayPause", SERVICE), bus.done)
        self.assertEqual(
            now_playing.media_answer(output),
            "Paused in Spotify: Song One by Artist, Friend, from Album.",
        )

    def test_next(self):
        bus = FakeBus()
        output = answer("next", bus)
        self.assertIn(("Next", SERVICE), bus.done)
        self.assertEqual(now_playing.parse(output)[0].title, "Song Two")

    def test_a_player_that_cannot_skip(self):
        bus = FakeBus({SERVICE: FakeBus.spotify(CanGoNext=False)})
        self.assertEqual(now_playing.media_answer(answer("next", bus)), "Spotify did not do that.")
        self.assertEqual(bus.done, [], "it was asked anyway")

    def test_no_player(self):
        output = answer("pause", FakeBus({}))
        self.assertEqual(output, "NONE")
        with mock.patch.object(now_playing.sys, "platform", "linux"):
            self.assertIn("MPRIS", now_playing.media_answer(output))

    def test_sleep_only_pauses(self):
        bus = FakeBus()
        answer("sleep", bus)
        self.assertIn(("Pause", SERVICE), bus.done)
        paused = FakeBus({SERVICE: FakeBus.spotify(PlaybackStatus="Paused")})
        self.assertEqual(answer("sleep", paused), "F\tSpotify", "a paused player is never started")
        self.assertEqual(paused.done, [])


class ShuffleRepeatTests(unittest.TestCase):
    def test_shuffle_turns(self):
        bus = FakeBus()
        self.assertEqual(now_playing.toggle_answer(answer("shuffle", bus)), "Shuffle is on in Spotify.")
        self.assertIn(("Set", SERVICE, "Shuffle", True), bus.done)

    def test_shuffle_off_when_off_changes_nothing(self):
        bus = FakeBus()
        self.assertEqual(now_playing.toggle_answer(answer("shuffle off", bus)), "Shuffle is off in Spotify.")
        self.assertEqual(bus.done, [])

    def test_shuffle_status(self):
        bus = FakeBus({SERVICE: FakeBus.spotify(Shuffle=True)})
        self.assertEqual(
            now_playing.toggle_answer(answer("shuffle status", bus)), "Shuffle is on in Spotify."
        )
        self.assertEqual(bus.done, [])

    def test_repeat_goes_round(self):
        bus = FakeBus()
        said = [now_playing.toggle_answer(answer("repeat", bus)) for _ in range(3)]
        self.assertEqual(
            said,
            [
                "Repeat is on, for all in Spotify.",
                "Repeat is on, for this song in Spotify.",
                "Repeat is off in Spotify.",
            ],
        )

    def test_a_player_without_them(self):
        player = FakeBus.spotify()
        del player["Shuffle"], player["LoopStatus"]
        bus = FakeBus({SERVICE: player})
        self.assertEqual(
            now_playing.toggle_answer(answer("shuffle", bus)), "Spotify cannot do that, or not from here."
        )
        self.assertEqual(
            now_playing.toggle_answer(answer("repeat", bus)), "Spotify cannot do that, or not from here."
        )


class TimelineTests(unittest.TestCase):
    def test_where(self):
        self.assertEqual(
            now_playing.timeline_answer(answer("where", FakeBus())), "1:23 of 3:45, playing in Spotify."
        )

    def test_forward_and_rewind(self):
        bus = FakeBus()
        self.assertEqual(
            now_playing.timeline_answer(answer("forward", bus, 30)), "1:53 of 3:45, playing in Spotify."
        )
        self.assertIn(("Seek", SERVICE, 30_000_000), bus.done)
        self.assertEqual(
            now_playing.timeline_answer(answer("rewind", bus, -100)), "0:13 of 3:45, playing in Spotify."
        )

    def test_forward_past_the_end_stops_short_of_the_next_song(self):
        bus = FakeBus()
        answer("forward", bus, 600)
        self.assertEqual(bus.players[SERVICE]["Position"], 224_000_000)

    def test_a_player_that_cannot_jump(self):
        bus = FakeBus({SERVICE: FakeBus.spotify(CanSeek=False)})
        said = now_playing.timeline_answer(answer("forward", bus, 10))
        self.assertEqual(said, "Spotify cannot jump, or does not say how long it is.")


class WiredTests(unittest.TestCase):
    def test_linux_asks_mpris(self):
        got = []
        with (
            mock.patch.object(now_playing.sys, "platform", "linux"),
            mock.patch.object(linux_media, "answer", return_value="NONE") as asked,
            mock.patch.object(now_playing.wx, "GetApp", return_value=None),
            mock.patch.object(now_playing.threading, "Thread") as thread,
        ):
            support.REAL_IN_BACKGROUND(
                "script", lambda output, problem: got.append(output), mac_action="next"
            )
            thread.call_args.kwargs["target"]()
        asked.assert_called_once_with("next", 0)

    def test_linux_is_no_longer_turned_away(self):
        self.assertIn("linux", now_playing.PLATFORMS)

    def test_boxed_is_what_set_sends(self):
        bus = FakeBus()
        answer("shuffle on", bus)
        self.assertEqual(bus.done, [("Set", SERVICE, "Shuffle", True)])
        self.assertEqual(Boxed(True).value, True)


@unittest.skipUnless(sys.platform == "linux", "needs Linux")
class RealBusTests(unittest.TestCase):
    def test_asking_the_real_bus_does_not_fail_badly(self):
        try:
            found = linux_media.players()
        except OSError:
            return  # no session bus here: said as a problem, not a crash
        self.assertIsInstance(found, list)


if __name__ == "__main__":
    unittest.main()
