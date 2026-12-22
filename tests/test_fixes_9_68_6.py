# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.68.6: numbers 49 to 61, from the fresh eyes audit of 22 December 2026, each
tried the way it went wrong."""

import asyncio
import json
import os
import sys
import tempfile
import threading
import unittest
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import support
from support import make_connection, make_profile, registered

from simple_irc.network import dcc
from simple_irc.scripting.script_host import ScriptHost
from simple_irc.settings import backup, paths, secret, settings_store
from simple_irc.settings.settings_store import DEFAULT_SETTINGS, not_locked_note, save_settings
from simple_irc.ui import closeall_topwords_clear, speech, typed_kept
from test_dcc import TransferTestCase, offer, serve
from test_window import WindowTestCase, settle


def on_another_thread(work):
    """Run work as the network thread would, and wait for it."""
    thread = threading.Thread(target=work, name="as the network")
    thread.start()
    thread.join(10)


class MotdTests(unittest.TestCase):
    """49: /motd while not connected read out the next welcome and stopped the friends list."""

    WELCOME = (
        ":srv 001 Apple :Welcome",
        ":srv 375 Apple :- hi",
        ":srv 372 Apple :- line",
        ":srv 376 Apple :End",
    )

    def setUp(self):
        self.conn = make_connection()

    def test_refused_while_not_connected(self):
        self.conn.handle_command("motd", "")
        self.assertFalse(self.conn.motd_asked)
        self.assertEqual(self.conn.sent, [])
        self.assertEqual(self.conn.frame.last().text, "Not connected right now.")

    def test_typed_during_the_welcome(self):
        self.conn.handle_line(self.WELCOME[0])
        self.conn.handle_command("motd", "")
        for line in self.WELCOME[1:]:
            self.conn.handle_line(line)
        self.assertTrue(self.conn.notify.started)
        self.assertNotIn("line", self.conn.frame.texts())
        for line in self.WELCOME[1:]:  # the answer to /motd
            self.conn.handle_line(line)
        self.assertIn("line", self.conn.frame.texts())
        self.assertFalse(self.conn.motd_asked)

    def test_forgotten_by_the_next_connection(self):
        self.conn.motd_asked = True
        with mock.patch.object(self.conn.members, "clear"):
            begin_connection(self.conn)
        self.assertFalse(self.conn.motd_asked)


def begin_connection(conn):
    """The start of run_connection, up to opening the connection, which fails."""
    with (
        mock.patch("simple_irc.network.server_connection.client_context", side_effect=OSError("no")),
        mock.patch("asyncio.open_connection", side_effect=OSError("no")),
    ):
        asyncio.run(conn.run_connection())


class NicknameTests(unittest.TestCase):
    """58: a nickname the network gave you was asked for again after a drop."""

    def setUp(self):
        self.conn = make_connection()
        registered(self.conn)

    def renamed(self, new):
        self.conn.handle_line(f":{self.conn.nick}!u@h NICK {new}")
        self.assertEqual(self.conn.nick, new)
        return self.conn.wanted_nick

    def test_a_forced_one_is_not_kept(self):
        self.assertEqual(self.renamed("Guest12345"), "Apple")

    def test_your_own_is(self):
        self.conn.handle_command("nick", "Pear")
        self.assertEqual(self.renamed("Pear"), "Pear")
        self.assertEqual(self.renamed("Guest12345"), "Pear")
        self.assertEqual(self.renamed("Apple"), "Apple")

    def test_cut_short_by_the_server(self):
        self.conn.handle_command("nick", "Pineapples")
        self.assertEqual(self.renamed("Pineappl"), "Pineappl")

    def test_asked_with_quote(self):
        self.conn.handle_command("quote", "NICK :Pear")
        self.assertEqual(self.renamed("Pear"), "Pear")


class SharedStateTests(unittest.TestCase):
    """55: your own message was taken for old history while some was arriving."""

    def test_only_the_thread_handling_a_line_sees_it(self):
        conn = make_connection()
        registered(conn)
        when = datetime(2020, 1, 1)
        conn.line_time, conn.line_stamp, conn.replaying = when, "2020", "#test"
        seen = []
        on_another_thread(lambda: seen.append((conn.line_time, conn.line_stamp, conn.replaying)))
        self.assertEqual(seen, [(None, "", None)])
        self.assertEqual((conn.line_time, conn.line_stamp, conn.replaying), (when, "2020", "#test"))

    def test_history_is_still_not_spoken(self):
        conn = make_connection()
        registered(conn)
        conn.handle_line("BATCH +h chathistory #test")
        conn.handle_line("@batch=h;time=2020-01-01T10:00:00.000Z :bob!u@h PRIVMSG #test :old")
        conn.handle_line("BATCH -h")
        old = next(m for m in conn.frame.messages if m.text.endswith("bob: old"))
        self.assertFalse(old.speak)


class BotAndRenameTests(unittest.TestCase):
    """60 and 61: a bot's mark, and what is kept about a channel, follow a new name."""

    def setUp(self):
        self.conn = make_connection()
        registered(self.conn)
        self.conn.handle_line(":srv 353 Apple = #test :Apple robo bob")
        self.conn.members.set_bot("robo")

    def test_a_bots_new_name(self):
        self.conn.handle_line(":robo!u@h NICK robo2")
        self.conn.handle_line(":bob!u@h NICK robo")
        self.assertTrue(self.conn.members.is_bot("robo2"))
        self.assertFalse(self.conn.members.is_bot("robo"))

    def test_a_person_takes_a_bots_name(self):
        self.conn.handle_line(":robo!u@h QUIT :bye")
        self.assertFalse(self.conn.members.is_bot("robo"))

    def test_a_channels_new_name(self):
        self.conn.handle_line(":bob!u@h PRIVMSG #test :hi")
        self.conn.handle_line(":srv RENAME #test #new :x")
        for table in (self.conn.stats, self.conn.stats_since, self.conn.spoken, self.conn.said_lines):
            self.assertEqual(list(table), ["#new"])


class ReceivedFileTests(TransferTestCase):
    """57: a file of yours with the same name, put there meanwhile, was overwritten."""

    def test_yours_is_kept(self):
        port = serve(b"new" * 1000, [])
        offer(self.conn, f"DCC SEND photo.jpg 2130706433 {port} 3000")
        with mock.patch.object(dcc.Dcc, "run") as run:
            self.conn.dcc.accept("")
        (self.folder / "photo.jpg").write_bytes(b"mine")
        self.conn.dcc.run(*run.call_args.args)
        transfer = self.conn.dcc.transfers[-1]
        self.finish(transfer)
        self.assertEqual((self.folder / "photo.jpg").read_bytes(), b"mine")
        self.assertEqual((self.folder / "photo (2).jpg").read_bytes(), b"new" * 1000)
        self.assertEqual(sorted(os.listdir(self.folder)), ["photo (2).jpg", "photo.jpg"])
        self.assertIn("Received photo (2).jpg", self.conn.frame.last().text)


class SettingsFolderTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp(prefix="settings-", dir=support.TEST_APPDATA)
        self.enterContext(mock.patch.dict(os.environ, {"APPDATA": folder}))
        self.enterContext(mock.patch.object(paths, "data_folder", return_value=Path(folder)))
        self.enterContext(mock.patch.object(backup, "data_folder", return_value=Path(folder)))
        self.file = Path(folder) / "settings.json"
        self.enterContext(mock.patch.object(settings_store, "settings_path", return_value=self.file))
        self.folder = Path(folder)


class RestoredLogTests(SettingsFolderTestCase):
    """50: a restore put an older copy of the day's chat log over a newer one."""

    def restore(self, then, now):
        """A backup with then in the log, restored when it holds now (None: not there)."""
        save_settings(DEFAULT_SETTINGS)
        log = self.folder / "logs" / "Local" / "#test 2026-12-22.txt"
        log.parent.mkdir(parents=True)
        log.write_text(then, encoding="utf-8")
        saved = self.folder / "backup.zip"
        backup.make_backup(saved, True)
        if now is None:
            log.unlink()
        else:
            log.write_text(now, encoding="utf-8")
        count, problem = backup.restore_backup(saved)
        self.assertIsNone(problem)
        return count, log.read_text(encoding="utf-8")

    def test_newer_messages_are_kept(self):
        self.assertEqual(self.restore("one\n", "one\ntwo\n"), (1, "one\ntwo\n"))

    def test_other_messages_are_kept(self):
        self.assertEqual(self.restore("one\n", "three\n"), (1, "three\n"))

    def test_a_missing_or_shorter_log_is_put_back(self):
        self.assertEqual(self.restore("one\ntwo\n", None), (2, "one\ntwo\n"))

    def test_a_shorter_log_is_put_back(self):
        self.assertEqual(self.restore("one\ntwo\n", "one\n"), (2, "one\ntwo\n"))


class KeyringFailureTests(SettingsFolderTestCase):
    """53: a password the keyring could not lock was lost, or saved in the open, without a word."""

    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.object(sys, "platform", "linux"))

    def profile(self):
        words = {"password": "hunter2", "connect_commands": "/msg x hunter2", "channels": "#a hunter2"}
        return make_profile(name="Local", id="loc1", **words)

    def save(self, profile, keyring=True, works=False):
        """Save one server, with a keyring that works or not. Returns it as saved."""
        settings = replace(DEFAULT_SETTINGS, linux_keyring=keyring, lock_more=True, servers=(profile,))
        with mock.patch.object(secret, "_system_crypt", return_value=b"locked" if works else None):
            self.assertTrue(save_settings(settings))
        text = self.file.read_text(encoding="utf-8")
        self.assertNotIn("hunter2", text)
        return json.loads(text)["servers"][0]

    def test_what_was_saved_before_is_kept(self):
        profile = make_profile(
            name="Local",
            id="loc1",
            password="hunter2",
            connect_commands="/msg x hunter2",
            channels="#a hunter2",
        )
        before = self.save(profile, works=True)
        self.assertEqual(not_locked_note(), "")
        after = self.save(replace(profile, port=7000))
        self.assertEqual(after, {**before, "port": 7000})
        self.assertIn(
            "could not lock the password, commands or channel passwords of Local", not_locked_note()
        )

    def test_nothing_saved_before(self):
        profile = make_profile(
            name="Local",
            id="loc1",
            password="hunter2",
            connect_commands="/msg x hunter2",
            channels="#a hunter2",
        )
        saved = self.save(profile)
        self.assertEqual((saved["connect_commands"], saved["channels"]), ("", "#a"))
        self.assertIn("Local", not_locked_note())

    def test_without_the_keyring_setting_as_before(self):
        saved = self.save(make_profile(password="hunter2", connect_commands="/away"), keyring=False)
        self.assertNotIn("password_locked", saved)
        self.assertEqual(saved["connect_commands"], "/away")
        self.assertEqual(not_locked_note(), "")


class TypedKeptTests(unittest.TestCase):
    """52: private messages were saved with what you typed."""

    def test_commands_with_private_words(self):
        for line in (
            "/tell bob x",
            "/answer x",
            "/later 5m x",
            "/reply x",
            "/forwardthis bob",
            "/privatethis x",
        ):
            self.assertFalse(typed_kept.keepable(line), line)
        self.assertTrue(typed_kept.keepable("/away lunch"))

    def test_private_conversations(self):
        for place, kept in (
            ("#test", True),
            (None, True),
            ("bob", False),
            ("=bob", False),
            ("NickServ", False),
        ):
            never = set()
            frame = SimpleNamespace(
                servers=SimpleNamespace(active=SimpleNamespace(channel=place)),
                typing=SimpleNamespace(never_kept=never),
            )
            typed_kept.note_typed(frame, "hello")  # pyright: ignore[reportArgumentType]
            self.assertEqual("hello" not in never, kept, place)


class StatusWindowTests(WindowTestCase):
    """51: of several lines sent from a server's status window, only the last was kept."""

    settings_changes = {"buffers": True}

    def test_all_are_kept_and_sent_later(self):
        conn = self.sign_in()
        self.frame.commands.handle("/window 2")
        settle()
        self.assertTrue(self.frame.buffers.in_status_window())
        conn.sent.clear()
        self.frame.input_box.SetValue("half typed")
        self.frame.commands.send_lines(["one", "two", "three"])
        self.assertEqual(self.frame.several.kept, ["one", "two", "three"])
        self.assertEqual(self.frame.input_box.GetValue(), "half typed")
        self.assertEqual(conn.sent, [])
        self.assertIn("3 lines are kept", self.speaker.spoken[-1])
        self.frame.commands.handle("/window #test")
        settle()
        self.frame.input_box.Clear()
        self.frame.commands.on_enter(None)  # pyright: ignore[reportArgumentType]
        sent = [line for line in conn.sent if line.startswith("PRIVMSG")]
        self.assertEqual(sent, [f"PRIVMSG #test :{word}" for word in ("one", "two", "three")])


class TypingClickTests(WindowTestCase):
    """54: the typing click spoke and played its sound from the network thread."""

    settings_changes = {"typing_click": True}

    def test_from_the_windows_thread(self):
        conn = self.sign_in()
        conn.channel = "#test"
        threads = []

        def note(*args, **kwargs):
            threads.append(threading.current_thread())

        with mock.patch.object(self.frame, "play_sound", note), mock.patch.object(speech, "say", note):
            on_another_thread(lambda: conn.handle_line("@+typing=active :bob!u@h TAGMSG #test"))
            self.assertEqual(threads, [])
            settle()
        self.assertEqual(threads, [threading.main_thread()] * 2)


class ScriptMessageTests(WindowTestCase):
    """59: a script's message was shown twice when the server sends yours back."""

    def count_shown(self, echo):
        conn = self.sign_in()
        host = ScriptHost(self.frame)
        with (
            mock.patch.object(host, "ready", return_value=conn),
            mock.patch.object(conn, "echoing", return_value=echo),
        ):
            for send in (host.send_message, host.send_action, host.send_notice):
                send("#test", "from a script")
        settle()
        return sum("from a script" in line for line in self.lines())

    def test_shown_once(self):
        self.assertEqual(self.count_shown(echo=False), 3)

    def test_left_to_the_server(self):
        self.assertEqual(self.count_shown(echo=True), 0)


class BusyChannelTests(WindowTestCase):
    """56: a message arriving while /topwords and others read the latest ones stopped them."""

    def test_a_message_arrives_meanwhile(self):
        conn = self.sign_in()
        conn.channel = "#test"
        for number in range(5):
            conn.handle_line(f":bob!u@h PRIVMSG #test :pineapple {number}")
        real = closeall_topwords_clear.LINK

        class Arriving:
            """Taking links out of a message: another message arrives just then."""

            def sub(self, new, text):
                conn.handle_line(":bob!u@h PRIVMSG #test :pineapple more")
                return real.sub(new, text)

        with mock.patch.object(closeall_topwords_clear, "LINK", Arriving()):
            self.frame.commands.handle("/topwords")
        settle()
        self.assertTrue(any("pineapple 5" in said for said in self.speaker.spoken), self.speaker.spoken)


if __name__ == "__main__":
    unittest.main()
