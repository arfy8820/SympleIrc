# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.68.1: the most serious faults the audit of 22 December 2026 found, each tried
the way it went wrong."""

import json
import os
import socket
import struct
import tempfile
import threading
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import support
from support import FakeFrame, make_connection, registered

from simple_irc.network import dcc
from simple_irc.network.connection_commands import channels_to_join
from simple_irc.network.message_kinds import is_services
from simple_irc.settings import backup, secret, settings_store
from simple_irc.settings.settings_store import (
    DEFAULT_SETTINGS,
    ServerProfile,
    carry_locked,
    load_settings,
    read_settings,
    save_settings,
)
from simple_irc.ui import typed_kept
from test_buffers import BuffersTestCase
from test_dcc import TransferTestCase
from test_scripts import EngineTestCase
from test_window import WindowConnection, WindowTestCase, settle


def run(conn, command, argument=""):
    return conn.commands.handle(command, argument)


class ReconnectByHandTests(WindowTestCase):
    """/disconnect then /connect makes a new connection, which keeps what was promised."""

    def again(self):
        old = self.frame.servers.active
        assert isinstance(old, WindowConnection)
        old.running = False
        old.connected = False
        self.frame.commands.handle("/connect")
        settle()
        new = self.frame.servers.active
        assert isinstance(new, WindowConnection)
        self.assertIsNot(new, old)
        return old, new

    def test_a_tell_still_waits_and_is_sent(self):
        self.sign_in()
        self.frame.change_settings(keep_reminders=True)
        self.frame.commands.handle("/tell zed see you at 8")
        old, new = self.again()
        self.assertEqual(old.tells.waiting, [])
        self.sign_in()
        self.frame.commands.handle("/tell amy hi")  # saving again keeps both
        from simple_irc.network import tells

        kept = [item["nick"] for item in json.loads(tells.path().read_text(encoding="utf-8"))]
        self.assertEqual(kept, ["zed", "amy"])
        new.sent.clear()
        new.handle_line(":zed!u@h JOIN #test")
        self.assertIn("PRIVMSG zed :see you at 8", new.sent)

    def test_timed_choices_last(self):
        conn = self.sign_in()
        self.frame.commands.handle("/ignore spammer 1h")
        self.frame.commands.handle("/hush carol 30m")
        self.frame.commands.handle("/snooze 30m")
        self.frame.commands.handle("/waitfor dave")
        before = (
            dict(conn.ignored_until),
            dict(conn.hushed_until),
            dict(conn.snoozed),
            set(conn.waiting_for),
        )
        self.assertTrue(all(before))
        _, new = self.again()
        self.assertEqual((new.ignored_until, new.hushed_until, new.snoozed, new.waiting_for), before)

    def test_old_messages_belong_to_the_new_connection(self):
        old = self.sign_in()
        old.handle_line(":bob!u@h PRIVMSG Apple :psst")
        settle()
        review = self.frame.review
        spot = len(review.history) - 1
        while review.history_who[spot] != "bob":
            spot -= 1
        _, new = self.again()
        self.assertFalse(any(where and where[0] is old for where in review.history_where))
        self.sign_in()
        review.chat_pos = spot
        review.private_this()
        self.assertIs(self.frame.servers.active, new)
        self.assertEqual(new.channel, "bob")


class CloseWindowTests(BuffersTestCase):
    def test_moving_on_before_the_server_answers(self):
        conn = self.sign_in()
        conn.handle_line(":Apple!u@h JOIN #third")
        settle()
        self.go("#test")
        self.frame.commands.handle("/closewindow")
        self.go("#third")
        conn.handle_line(":Apple!u@h PART #test")
        settle()
        self.assertEqual(self.frame.buffers.shown[1], "#third")
        self.assertEqual(conn.channel, "#third", "typing stays where you went")
        self.assertNotIn("Local, #test", self.labels())


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.conn = registered(make_connection())

    def sent(self, command, argument):
        self.conn.sent.clear()
        run(self.conn, command, argument)
        return self.conn.sent

    def test_invite(self):
        self.assertEqual(self.sent("invite", "bob linux"), ["INVITE bob #linux"])
        self.assertEqual(self.sent("invite", "bob #linux"), ["INVITE bob #linux"])
        self.assertEqual(self.sent("invite", "bob"), ["INVITE bob #test"])

    def test_kick(self):
        self.assertEqual(self.sent("kick", "#other bob bye now"), ["KICK #other bob :bye now"])
        self.assertEqual(self.sent("kick", "#other"), [])
        self.assertIn("Usage: /kick", self.conn.frame.last().text)

    def test_part(self):
        self.assertEqual(self.sent("part", "#test bye for now"), ["PART #test :bye for now"])
        self.assertEqual(self.sent("part", "#a, #b"), ["PART #a,#b"])
        self.assertEqual(self.sent("part", "test"), ["PART #test"], "one you are in, without its #")
        self.assertEqual(self.sent("part", "test so long"), ["PART #test :so long"])
        self.assertEqual(self.sent("part", "see you"), [])
        self.assertIn("type the channel first", self.conn.frame.last().text)

    def test_join(self):
        for typed, wanted in (
            ("linux", [("#linux", "")]),
            ("#a, #b", [("#a", ""), ("#b", "")]),
            ("linux,python", [("#linux", ""), ("#python", "")]),
            ("linux, python", [("#linux", ""), ("#python", "")]),
            ("#a key, #b", [("#a", "key"), ("#b", "")]),
            ("#a,#b one,two", [("#a", "one"), ("#b", "two")]),
            ("#a,#b one", [("#a", "one"), ("#b", "")]),
            ("#a #b", [("#a", ""), ("#b", "")]),
            ("#secret pa,ss", [("#secret", "pa,ss")]),
            ("#secret key extra", [("#secret", "key")]),
            (",", []),
        ):
            with self.subTest(typed):
                self.assertEqual(channels_to_join(typed), wanted)
        self.assertEqual(self.sent("join", "#a key, #b"), ["JOIN #a key", "JOIN #b"])
        self.assertEqual(self.conn.channel_keys, {"#a": "key"})
        self.assertEqual(self.sent("join", ","), [])


class NotSentTests(unittest.TestCase):
    """Nothing is shown as yours when there was no connection to send it on."""

    def test_every_way_of_sending(self):
        conn = registered(make_connection(FakeFrame(away_announce=True)))
        conn.connected = False
        for command, argument in (
            ("msg", "bob hello"),
            ("amsg", "hello"),
            ("me", "waves"),
            ("notice", "bob hello"),
            ("query", "bob hello"),
        ):
            with self.subTest(command):
                conn.channel = "#test"
                conn.sent.clear()
                conn.frame.messages.clear()
                run(conn, command, argument)
                self.assertEqual(conn.sent, [])
                self.assertEqual(conn.frame.last().text, "Not connected, so that was not sent.")
                self.assertFalse(any(m.sound == "sent" for m in conn.frame.messages))
                self.assertEqual(sum("not sent" in m.text for m in conn.frame.messages), 1)

    def test_going_away_announces_nothing(self):
        conn = registered(make_connection(FakeFrame(away_announce=True)))
        conn.connected = False
        run(conn, "away", "lunch")
        self.assertFalse(any(m.sound == "sent" for m in conn.frame.messages))


class ServicesTests(unittest.TestCase):
    PLACES = ("NickServ@services.dal.net", "Q@CServe.quakenet.org", "X@channels.undernet.org", "NickServ")

    def test_who_they_are(self):
        for place in self.PLACES:
            self.assertTrue(is_services(place), place)
        for place in ("bob", "Q", "#reserv", "&serv", "#a@b", "@#test", ""):
            self.assertFalse(is_services(place), place)

    def test_nothing_goes_in_the_chat_logs(self):
        conn = registered(make_connection(FakeFrame(chat_logs=True)))
        from simple_irc.settings import chat_logs

        with mock.patch.object(chat_logs, "write", return_value="") as write:
            for place in self.PLACES:
                run(conn, "msg", f"{place} AUTH me hunter2")
            write.assert_not_called()
            run(conn, "msg", "bob hello")
            write.assert_called_once()

    def test_nor_in_the_lines_you_typed(self):
        never: set[str] = set()
        frame = SimpleNamespace(
            servers=SimpleNamespace(active=SimpleNamespace(channel="Q@CServe.quakenet.org")),
            typing=SimpleNamespace(never_kept=never),
        )
        typed_kept.note_typed(frame, "AUTH me hunter2")  # pyright: ignore[reportArgumentType]
        self.assertEqual(never, {"AUTH me hunter2"})


class ScriptConditionTests(EngineTestCase):
    def setUp(self):
        super().setUp()
        self.marks = self.host.marks

    def said(self, condition, nick="bob", text="x"):
        self.host.sent.clear()
        self.host.reports.clear()
        loaded, messages = self.load("on *:TEXT:*:#:{\n if " + condition + " { msg $chan yes }\n}")
        self.assertTrue(loaded, messages)
        self.text_event(text, nick=nick)
        return bool(self.host.sent)

    def test_parts_joined_outside_the_brackets(self):
        both = "($nick == owner) && ($1 == me)"
        self.assertFalse(self.said(both, "mallory", "me"))
        self.assertFalse(self.said(both, "owner", "you"))
        self.assertTrue(self.said(both, "owner", "me"))
        either = "($nick == owner) || ($nick == bob) || (!$1)"
        self.assertTrue(self.said(either, "bob"))
        self.assertFalse(self.said(either, "mallory"))
        self.assertEqual(self.host.reports, [])

    def test_ranks(self):
        for word, right in (
            ("isop", {"alice", "root"}),
            ("ishop", {"hal"}),
            ("isvoice", {"vera"}),
            ("ison", {"alice", "vera", "hal", "root", "bob"}),
        ):
            for nick in (*self.marks, "stranger"):
                with self.subTest(word=word, nick=nick):
                    self.assertEqual(self.said(f"($nick {word} $chan)", nick), nick in right)
                    self.assertEqual(self.said(f"($nick !{word} $chan)", nick), nick not in right)

    def test_an_unknown_comparison_stops_the_script(self):
        for word in ("isban", "!isban", "=", "//", "<>"):
            with self.subTest(word):
                self.assertFalse(self.said(f"($nick {word} $chan)"))
                self.assertIn("does not know the comparison", self.host.reports[-1])

    def test_what_people_type_is_never_an_unknown_comparison(self):
        self.assertTrue(self.said("($1-)", text="this isban = that"))
        self.assertEqual(self.host.reports, [])

    def test_what_cannot_be_read_does_not_load(self):
        for line in (
            "if $nick == owner { msg $chan yes }",
            "if ($nick == owner) && $1 == me { msg $chan yes }",
            "if ($nick == owner) && ($1 == me { msg $chan yes }",
            "while %x < 3 { inc %x }",
        ):
            with self.subTest(line):
                loaded, messages = self.load("on *:TEXT:*:#:{\n " + line + "\n}")
                self.assertFalse(loaded and not messages, messages)

    def test_elseif(self):
        self.load(
            "on *:TEXT:*:#:{\n if ($1 == a) { msg $chan first }\n"
            " elseif ($1 == b) && ($nick == bob) { msg $chan second }\n else { msg $chan other }\n}"
        )
        for nick, text, wanted in (("x", "a", "first"), ("bob", "b", "second"), ("x", "b", "other")):
            self.host.sent.clear()
            self.text_event(text, nick=nick)
            self.assertEqual([item[2] for item in self.host.sent], [wanted])


class StillLockedTests(unittest.TestCase):
    """What could not be unlocked at the start is saved again as it was."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="locked-", dir=support.TEST_APPDATA))
        self.enterContext(
            mock.patch.object(settings_store, "settings_path", return_value=self.folder / "s.json")
        )
        self.open = True
        self.enterContext(mock.patch.object(secret, "_system_crypt", side_effect=self.crypt))
        profile = ServerProfile(
            id="one",
            name="Home",
            server="irc.example.org",
            password="hunter2",
            channels="#a, #secret key",
            connect_commands="/msg NickServ identify hunter2",
        )
        self.settings = replace(DEFAULT_SETTINGS, linux_keyring=True, lock_more=True, servers=(profile,))
        self.assertTrue(save_settings(self.settings))

    def crypt(self, data, *, encrypt):
        return bytes(byte ^ 90 for byte in data) if self.open or encrypt else None

    def start_closed(self):
        self.open = False
        settings, problem = read_settings()
        self.open = True
        self.assertIn("password for Home could not be unlocked", problem)
        self.assertIn("It is kept", problem)
        self.assertEqual(settings.servers[0].password, "")
        self.assertEqual(settings.servers[0].channels, "#a, #secret")
        return settings

    def test_saving_something_else_loses_nothing(self):
        settings = self.start_closed()
        self.assertTrue(save_settings(replace(settings, sounds=False)))
        self.assertNotIn("still_locked", settings_store.settings_path().read_text(encoding="utf-8"))
        self.assertEqual(load_settings().servers, self.settings.servers)

    def test_what_you_type_since_wins(self):
        settings = self.start_closed()
        changed = replace(settings.servers[0], password="new", channels="#b", connect_commands="/msg bob hi")
        save_settings(replace(settings, servers=(changed,)))
        after = load_settings().servers[0]
        self.assertEqual(
            (after.password, after.channels, after.connect_commands), ("new", "#b", "/msg bob hi")
        )

    def test_only_kept_for_the_same_server_and_account(self):
        old = self.start_closed().servers[0]
        typed = replace(old, still_locked=(), alt_nicks="Pear")
        self.assertEqual(carry_locked(old, typed).still_locked, old.still_locked)
        for change in ({"server": "evil.example"}, {"account": "eve"}, {"proxy": "tor"}, {"port": 1}):
            self.assertEqual(carry_locked(old, replace(typed, **change)).still_locked, ())

    def test_never_shown(self):
        self.assertNotIn("dpapi", repr(self.start_closed().servers[0]))


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="backup-", dir=support.TEST_APPDATA))
        self.enterContext(mock.patch.object(backup, "data_folder", return_value=self.folder))
        self.zip = self.folder.parent / (self.folder.name + ".zip")
        (self.folder / "logs" / "Libera").mkdir(parents=True)
        self.write({"servers": []})
        for day in range(5):
            (self.folder / "logs" / "Libera" / f"#a {day}.log").write_text("hello", encoding="utf-8")

    def write(self, data):
        (self.folder / "settings.json").write_text(json.dumps(data), encoding="utf-8")

    def read(self):
        return json.loads((self.folder / "settings.json").read_text(encoding="utf-8"))

    def test_too_many_is_said_when_backing_up(self):
        with mock.patch.object(backup, "MAX_FILES", 5):
            with self.assertRaisesRegex(OSError, "without the chat logs"):
                backup.make_backup(self.zip, include_logs=True)
            self.assertFalse(self.zip.exists())
            self.assertEqual(backup.make_backup(self.zip, include_logs=False), 1)
        with mock.patch.object(backup, "MAX_BYTES", 20), self.assertRaisesRegex(OSError, "too big"):
            backup.make_backup(self.zip, include_logs=True)

    def test_whatever_is_made_can_be_restored(self):
        names = ["fine.wav", *(["a:b.wav"] if os.name != "nt" else [])]
        (self.folder / "sounds").mkdir()
        for name in names:
            (self.folder / "sounds" / name).write_bytes(b"RIFF")
        self.assertEqual(backup.left_out(True), len(names) - 1)
        self.assertEqual(backup.make_backup(self.zip, include_logs=True), 7)
        self.assertEqual(backup.restore_backup(self.zip), (7, None))

    def test_scripts_stay_as_they_are_here(self):
        self.write({"servers": [], "scripts": True, "scripts_ask_raw": False})
        backup.make_backup(self.zip, include_logs=False)
        for here, wanted in (
            ({"scripts": False, "scripts_ask_raw": True}, (False, True)),
            ({"scripts": True, "scripts_ask_raw": True}, (True, True)),
            ({"scripts": True, "scripts_ask_raw": False}, (True, False)),
            ({}, (False, True)),
            ({"scripts": "yes"}, (False, True)),
        ):
            with self.subTest(here):
                self.write({"servers": [], **here})
                self.assertIsNone(backup.restore_backup(self.zip)[1])
                after = self.read()
                self.assertEqual((after["scripts"], after["scripts_ask_raw"]), wanted)


class SendingTests(TransferTestCase):
    """A file is only "Sent" once they say all of it came."""

    SIZE = 50_000

    def send(self, answer, wait=0.0):
        path = self.folder / "song.bin"
        path.write_bytes(os.urandom(self.SIZE))
        self.conn.commands.handle("dcc", f"send bob {path}")
        port = int(self.sent_offer()[2])

        def take():
            with socket.create_connection(("127.0.0.1", port)) as there:
                got = 0
                while got < self.SIZE and (more := there.recv(65536)):
                    got += len(more)
                answer(there)

        thread = threading.Thread(target=take, daemon=True)
        thread.start()
        transfer = self.conn.dcc.transfers[-1]
        with mock.patch.object(dcc, "LAST_ACK_WAIT", 1):
            self.finish(transfer)
        thread.join(10)
        return transfer.state, self.conn.frame.last().text

    def test_hanging_up_early(self):
        state, said = self.send(lambda there: there.sendall(struct.pack("!I", 1000)))
        self.assertEqual(state, dcc.FAILED)
        self.assertEqual(said, "song.bin with bob failed: bob stopped after confirming 2 percent.")

    def test_never_confirming(self):
        state, said = self.send(lambda there: None)
        self.assertEqual(state, dcc.DONE)
        self.assertEqual(said, "Sent song.bin to bob, but their program did not confirm that it arrived.")

    def test_a_count_in_two_pieces(self):
        whole = struct.pack("!II", 1000, self.SIZE)

        def answer(there):
            there.sendall(whole[:6])
            threading.Event().wait(0.1)
            there.sendall(whole[6:])

        self.assertEqual(self.send(answer), (dcc.DONE, "Sent song.bin to bob."))


class LinuxTestToolTests(unittest.TestCase):
    def test_it_installs_what_the_program_needs(self):
        """tools/linux-orca keeps its own copy of the versions: they must match."""
        import tomllib

        project = tomllib.loads((support.ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        for name in ("run-wsl.sh", "Dockerfile"):
            text = (support.ROOT / "tools" / "linux-orca" / name).read_text(encoding="utf-8")
            for needed in project["project"]["dependencies"]:
                self.assertIn(needed, text, name)


if __name__ == "__main__":
    unittest.main()
