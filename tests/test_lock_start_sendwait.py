# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Releases 8.4 to 8.6: marked away while the computer is locked (away_on_lock), starting in
the channel you were in when you closed (start_where_left, last_place), and choosing how
long a message waits before it is sent (/sendwait). Release 9.17: joining again every channel
you were in when you closed (rejoin_all, last_channels)."""

from dataclasses import replace
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.protocol.irc_protocol import parse_channels
from simple_irc.settings.settings_store import DEFAULT_SETTINGS, settings_from_data
from simple_irc.ui import auto_away, start_place
from test_window import WindowTestCase, settle


class LockTests(WindowTestCase):
    settings_changes = {"away_on_lock": True}

    def check(self, locked):
        with (
            mock.patch.object(auto_away, "computer_locked", return_value=locked),
            mock.patch.object(auto_away, "idle_seconds", return_value=1.0),
        ):
            self.frame.auto_away.check()

    def test_locked_then_unlocked(self):
        conn = self.sign_in()
        conn.sent.clear()
        self.check(False)
        self.assertEqual(conn.sent, [])
        self.check(True)
        self.assertEqual(conn.sent, ["AWAY :Away from the computer"])
        self.check(True)
        self.assertEqual(len(conn.sent), 1)  # only once
        self.check(False)
        self.assertEqual(conn.sent[-1], "AWAY")

    def test_off_never_looks(self):
        self.frame.settings = replace(self.frame.settings, away_on_lock=False)
        conn = self.sign_in()
        conn.sent.clear()
        with mock.patch.object(auto_away, "computer_locked") as looked:
            self.frame.auto_away.check()
        looked.assert_not_called()
        self.assertEqual(conn.sent, [])
        self.assertFalse(DEFAULT_SETTINGS.away_on_lock)

    def test_away_by_hand_left_alone(self):
        conn = self.sign_in()
        conn.away_by_hand = True
        conn.sent.clear()
        self.check(True)
        self.check(False)
        self.assertEqual(conn.sent, [])


class StartPlaceTests(WindowTestCase):
    settings_changes = {"start_where_left": True}

    def test_remembered_on_close(self):
        conn = self.sign_in()
        conn.switch_to("#test")
        start_place.remember(self.frame)
        self.assertEqual(self.frame.settings.last_place, ("loc1", "#test"))
        conn.channel = "bob"  # a private conversation is kept too (release 8.9)
        start_place.remember(self.frame)
        self.assertEqual(self.frame.settings.last_place, ("loc1", "bob"))
        conn.channel = "=bob"  # a direct chat is not
        start_place.remember(self.frame)
        self.assertEqual(self.frame.settings.last_place, ())

    def test_chosen_at_start(self):
        self.frame.settings = replace(self.frame.settings, last_place=("oth1", "#python"))
        start_place.choose(self.frame)
        other = self.frame.servers.connections[1]
        self.assertIs(self.frame.servers.active, other)
        self.assertEqual(other.start_place, "#python")

    def test_off_keeps_nothing(self):
        self.frame.settings = replace(self.frame.settings, start_where_left=False, last_place=("oth1", "#x"))
        start_place.choose(self.frame)
        self.assertIs(self.frame.servers.active, self.frame.servers.connections[0])
        self.sign_in()
        start_place.remember(self.frame)
        self.assertEqual(self.frame.settings.last_place, ("oth1", "#x"))

    def test_kept_in_settings(self):
        self.assertEqual(settings_from_data({"last_place": ["a", "#b"]}, []).last_place, ("a", "#b"))
        self.assertEqual(settings_from_data({"last_place": ["a", "bob"]}, []).last_place, ("a", "bob"))
        for wrong in (["a", "=b"], ["a"], "a", ["", "#b"], ["a", "#b c"], 5):
            self.assertEqual(settings_from_data({"last_place": wrong}, []).last_place, ())


class SendWaitTests(WindowTestCase):
    def test_sendwait(self):
        self.frame.commands.handle("/sendwait")
        self.assertIn("Messages wait 3 seconds", self.speaker.spoken[-1])
        self.assertIn("Tick", self.speaker.spoken[-1])
        self.frame.commands.handle("/sendwait 5")
        self.assertIn("Messages now wait 5 seconds", self.speaker.spoken[-1])
        self.assertEqual(self.saved[-1].send_wait, 5)
        for wrong in ("0", "11", "soon"):
            self.frame.commands.handle("/sendwait " + wrong)
            self.assertIn("Usage: /sendwait", self.speaker.spoken[-1])
        self.frame.commands.handle("/sendwait 1s")
        self.assertIn("1 second before", self.speaker.spoken[-1])
        self.assertEqual(settings_from_data({"send_wait": 99}, []).send_wait, 3)
        self.assertEqual(settings_from_data({"send_wait": True}, []).send_wait, 3)

    def test_timer_uses_it(self):
        self.frame.settings = replace(self.frame.settings, wait_to_send=True, send_wait=7)
        self.sign_in()
        with mock.patch("wx.CallLater") as later:
            self.frame.input_box.SetValue("hello")
            self.frame.commands.on_enter(None)  # pyright: ignore[reportArgumentType]
            settle()
        self.assertEqual(later.call_args.args[0], 7000)
        self.frame.commands.waiting.stop()


class KeptTypingTests(WindowTestCase):
    """Releases 8.7 to 8.9: what you typed kept between runs (keep_typed), /autofix in actions,
    and a private conversation as where you left off."""

    settings_changes = {"keep_typed": True, "start_where_left": True}

    def test_kept_and_put_back(self):
        from simple_irc.ui import typed_kept

        history = self.frame.typing.shared
        for line in (
            "hello all",
            "/msg nickserv identify secret",
            "/join #x key",
            "my password is x",
            "/whois bob",
        ):
            history.add(line)
        typed_kept.save(self.frame)
        self.assertEqual(self.frame.settings.typed_lines, ("hello all", "/whois bob"))
        history.lines = []
        typed_kept.load(self.frame)
        self.assertEqual(history.older(""), "/whois bob")
        self.frame.settings = replace(self.frame.settings, keep_typed=False)
        typed_kept.save(self.frame)
        self.assertEqual(self.frame.settings.typed_lines, ())  # unticked: forgotten
        loaded = settings_from_data({"typed_lines": ["a", "", 5, "b\nc", "d"]}, [])
        self.assertEqual(loaded.typed_lines, ("a", "d"))
        self.assertFalse(DEFAULT_SETTINGS.keep_typed)

    def test_autofix_in_actions(self):
        conn = self.sign_in()
        self.frame.commands.handle("/autofix teh = the")
        self.frame.settings = replace(self.frame.settings, capital_start=True)
        conn.sent.clear()
        self.frame.commands.handle("/me eats teh cake")
        self.assertEqual(conn.sent, ["PRIVMSG #test :\x01ACTION eats the cake\x01"])  # no capital

    def test_private_chat_at_start(self):
        self.frame.settings = replace(self.frame.settings, last_place=("oth1", "bob"))
        start_place.choose(self.frame)
        other = self.frame.servers.connections[1]
        self.assertIs(self.frame.servers.active, other)
        self.assertIn("bob", other.queries)
        self.assertEqual(other.start_place, "bob")


class RejoinAllTests(WindowTestCase):
    """Release 9.17: joining again every channel you were in when you closed (rejoin_all)."""

    settings_changes = {"rejoin_all": True}

    def test_remembered_on_close(self):
        conn = self.sign_in()
        conn.handle_line(":Apple!u@h JOIN #python")
        start_place.remember_channels(self.frame)
        self.assertEqual(self.frame.settings.last_channels, (("loc1", "#test"), ("loc1", "#python")))

    def test_server_not_connected_keeps_its_channels(self):
        self.frame.settings = replace(self.frame.settings, last_channels=(("oth1", "#x"), ("loc1", "#old")))
        self.sign_in()
        start_place.remember_channels(self.frame)
        self.assertEqual(self.frame.settings.last_channels, (("loc1", "#test"), ("oth1", "#x")))

    def test_closed_while_reconnecting(self):
        conn = self.frame.servers.connections[1]
        conn.last_joined = ["#dropped", "bob"]
        start_place.remember_channels(self.frame)
        self.assertEqual(self.frame.settings.last_channels, (("oth1", "#dropped"),))

    def test_joined_at_start(self):
        self.frame.settings = replace(
            self.frame.settings, last_channels=(("oth1", "#x"), ("loc1", "#a"), ("loc1", "#b"))
        )
        start_place.choose_channels(self.frame)
        here, other = self.frame.servers.connections[:2]
        self.assertEqual(other.start_channels, ["#x"])
        self.assertEqual(here.start_channels, ["#a", "#b"])
        saved = parse_channels(here.profile.channels)
        here.start_channels = ["#a", "#B", "#A"] + [c.upper() for c in saved]
        self.assertEqual(here.first_channels(), saved + ["#a", "#B"])  # no repeats, any case
        self.assertEqual(here.first_channels(), saved)  # only the first time

    def test_off_keeps_and_joins_nothing(self):
        self.frame.settings = replace(self.frame.settings, rejoin_all=False, last_channels=(("loc1", "#a"),))
        start_place.choose_channels(self.frame)
        self.assertEqual(self.frame.servers.connections[0].start_channels, [])
        self.sign_in()
        start_place.remember_channels(self.frame)
        self.assertEqual(self.frame.settings.last_channels, (("loc1", "#a"),))
        self.assertFalse(DEFAULT_SETTINGS.rejoin_all)

    def test_kept_in_settings(self):
        kept = [["a", "#b"], ["a", "#b"], ["a", "bob"], ["a", "#c d"], "x", ["", "#e"], ["a", "&f"]]
        data = {"last_channels": kept}
        self.assertEqual(settings_from_data(data, []).last_channels, (("a", "#b"), ("a", "&f")))
        self.assertEqual(settings_from_data({"last_channels": 5}, []).last_channels, ())
