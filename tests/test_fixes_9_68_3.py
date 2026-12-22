# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.68.3: the first five faults of the high audit of 22 December 2026 (33 to 37),
each tried the way it went wrong."""

import asyncio
import json
import socket
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import wx

import support
from support import FakeFrame, make_connection, registered

from simple_irc.network import dcc
from simple_irc.settings import backup, secret
from simple_irc.ui import start_place
from simple_irc.ui.register_dialog import RegisterDialog
from test_dcc import TransferTestCase, wait_for
from test_window import WindowTestCase, settle

WELCOME = b":srv 001 Apple :Welcome\r\n"


def join(channel):
    return f":Apple!u@h JOIN {channel}\r\n".encode()


class ShakyConnectionTests(unittest.TestCase):
    """33: a second drop, before every channel was joined again, forgot the rest."""

    def setUp(self):
        self.conn = make_connection(FakeFrame(), nick="Apple", channels="#a, #b, #c")

    def connect(self, *lines):
        """One connection that says these lines, then drops."""

        async def go():
            reader = asyncio.StreamReader()
            reader.feed_data(b"".join(lines))
            reader.feed_eof()
            writer = mock.Mock()
            writer.wait_closed = mock.AsyncMock()
            with mock.patch.object(self.conn, "open", return_value=(reader, writer)):
                await self.conn.run_connection()

        self.conn.sent.clear()
        asyncio.run(go())
        return [line for line in self.conn.sent if line.startswith("JOIN")]

    def test_every_channel_is_tried_again(self):
        everything = ["JOIN #a", "JOIN #b", "JOIN #c"]
        self.assertEqual(self.connect(WELCOME, join("#a"), join("#b"), join("#c")), everything)
        self.assertEqual(self.connect(WELCOME, join("#a")), everything)
        self.assertEqual(self.connect(WELCOME), everything)
        self.assertEqual(self.connect(WELCOME), everything)

    def test_the_one_you_were_typing_to_comes_back(self):
        self.connect(WELCOME, join("#a"), join("#b"), join("#c"))
        self.conn.last_channel = "#c"
        self.connect(WELCOME, join("#a"))
        self.assertEqual(self.conn.last_channel, "#c")
        self.connect(WELCOME, join("#a"), join("#b"), join("#c"))
        self.assertEqual(self.conn.channel, "#c")

    def test_refused_and_left_ones_are_not(self):
        self.connect(
            WELCOME,
            join("#a"),
            b":srv 474 Apple #b :Cannot join\r\n",
            join("#c"),
            b":Apple!u@h PART #c\r\n",
        )
        self.assertEqual(self.connect(WELCOME), ["JOIN #a"])

    def test_no_such_channel(self):
        self.connect(WELCOME, b":srv 403 Apple #b :No such channel\r\n")
        self.assertEqual(self.connect(WELCOME), ["JOIN #a", "JOIN #c"])

    def test_leaving_one_still_to_be_joined(self):
        self.connect(WELCOME)
        self.conn.commands.handle("part", "#b")
        self.assertEqual(self.conn.places_to_keep(), ["#a", "#c"])

    def test_closing_then_keeps_them_all(self):
        frame = mock.Mock()
        frame.settings.rejoin_all = True
        frame.settings.last_channels = ()
        self.connect(WELCOME, join("#a"))
        self.conn.registered = True
        self.conn.joined, self.conn.still_to_join = ["#a"], ["#b", "#c"]
        frame.servers.connections = [self.conn]
        start_place.remember_channels(frame)
        server = self.conn.profile.id
        frame.change_settings.assert_called_once_with(
            last_channels=((server, "#a"), (server, "#b"), (server, "#c"))
        )


class RegisterTests(WindowTestCase):
    """34: a password already saved is only replaced if you say so."""

    answer = wx.NO

    def setUp(self):
        super().setUp()
        self.asked = []

    def show_modal(self, dialog):
        if isinstance(dialog, RegisterDialog):
            dialog.email, dialog.password = "lisa@example.com", "secret1"
            return wx.ID_OK
        return super().show_modal(dialog)

    def register(self, password, answer, **changes):
        conn = self.sign_in()
        self.frame.set_server_profile(replace(conn.profile, password=password, **changes))
        conn.sent.clear()

        def ask(text, title, style, parent):
            self.asked.append((text, style))
            return answer

        with mock.patch.object(wx, "MessageBox", ask):
            self.frame.commands.handle("/register")
        settle()
        self.assertEqual(conn.sent, ["PRIVMSG NickServ :REGISTER secret1 lisa@example.com"])
        return conn.profile, " ".join(self.speaker.spoken)

    def test_no_keeps_the_old_one(self):
        profile, said = self.register("oldgood", wx.NO)
        self.assertEqual(profile.password, "oldgood")
        self.assertIn("The password saved before is kept", said)
        self.assertTrue(self.asked[0][1] & wx.NO_DEFAULT)
        self.assertNotIn("oldgood", self.asked[0][0])

    def test_yes_replaces_it(self):
        profile, said = self.register("oldgood", wx.YES)
        self.assertEqual(profile.password, "secret1")
        self.assertIn("Your password is saved", said)

    def test_nothing_to_lose_is_not_asked(self):
        self.assertEqual(self.register("", wx.NO)[0].password, "secret1")
        self.assertEqual(self.register("secret1", wx.NO)[0].password, "secret1")
        self.assertEqual(self.asked, [])

    def test_one_still_locked_is_asked_about(self):
        locked = (("password_locked", "LOCKED", ""),)
        self.assertEqual(self.register("", wx.NO, still_locked=locked)[0].still_locked, locked)
        self.assertEqual(len(self.asked), 1)


class HiddenUnreadTests(WindowTestCase):
    """35: Control+J read out messages /hidewords hides."""

    settings_changes = {"hidden_words": ("spoiler",)}

    def post(self, *texts):
        conn = self.sign_in()
        conn.handle_line(":Apple!u@h JOIN #new")
        conn.switch_to("#test")
        for text in texts:
            conn.handle_line(f":bob!b@h PRIVMSG #new :{text}")
        settle()
        return conn

    def jump(self, conn):
        conn.unread.pop("#other", None)  # where sign_in says hello
        self.frame.commands.handle("/jump")
        settle()
        return self.lines()[-1]

    def test_not_counted_or_read(self):
        conn = self.post("a spoiler here")
        self.assertNotIn("#new", conn.unread)
        self.assertNotIn("#new", conn.unread_lines)
        self.assertIn("Nothing unread", self.jump(conn))

    def test_the_rest_still_are(self):
        conn = self.post("one", "a spoiler here", "two", "Apple: a spoiler for you")
        said = self.jump(conn)
        self.assertIn("It had 3 new: bob: one. bob: two. bob: Apple: a spoiler for you.", said)
        self.assertNotIn("a spoiler here", said)

    def test_going_to_the_first(self):
        self.frame.settings = replace(self.frame.settings, jump_first_unread=True)
        said = self.jump(self.post("one", "a spoiler here", "two"))
        self.assertIn("It had 2 new. The first: ", said)
        self.assertTrue(said.endswith("bob: one"), said)


class RestoreChannelsTests(unittest.TestCase):
    """36: channels locked with their passwords hid the backup's channels."""

    def setUp(self):
        self.path = Path(tempfile.mkdtemp(prefix="restore-", dir=support.TEST_APPDATA)) / "settings.json"
        self.works = True
        self.enterContext(mock.patch.object(secret, "_system_crypt", side_effect=self.crypt))

    def crypt(self, data, *, encrypt):
        return bytes(byte ^ 90 for byte in data) if self.works else None

    def restore(self, saved, names, now_names="#secret"):
        locked = secret.lock(saved, True)
        same = {"id": "one", "server": "irc.example.org", "nick": "Apple"}
        now = {"linux_keyring": True, "servers": [same | {"channels": now_names, "channels_locked": locked}]}
        self.path.write_text(json.dumps(now), encoding="utf-8")
        text = json.dumps({"servers": [same | {"channels": names}]})
        restored = backup.merged_settings(text, self.path)
        self.assertNotIn("hunter2", restored, "never saved in the open")
        return json.loads(restored)["servers"][0], locked

    def test_the_backups_channels_come_back(self):
        server, _ = self.restore("#secret hunter2", "#old, #older, #secret")
        self.assertEqual(server["channels"], "#old, #older, #secret")
        self.assertEqual(secret.unlock(server["channels_locked"]), "#old, #older, #secret hunter2")

    def test_a_channel_password_only_here_is_kept(self):
        server, _ = self.restore("#plain, #Secret hunter2", "#old")
        self.assertEqual(secret.unlock(server["channels_locked"]), "#old, #Secret hunter2")

    def test_what_cannot_be_unlocked_is_left_alone(self):
        locked = secret.lock("#secret hunter2", True)
        self.works = False
        with mock.patch.object(secret, "lock", return_value=locked):
            server, _ = self.restore("#secret hunter2", "#old, #secret")
        self.assertEqual((server["channels"], server["channels_locked"]), ("#old, #secret", locked))


class TransfersAfterConnectTests(TransferTestCase):
    """37: /disconnect then /connect lost hold of what was going on."""

    def again(self, old):
        new = registered(make_connection(old.frame))
        new.keep_promises(old)
        self.assertEqual(old.dcc.transfers, [])
        return new

    def test_a_transfer_is_listed_and_stopped(self):
        going = self.conn.dcc.new(dcc.GET, "bob", name="big.iso", size=1000, state=dcc.GOING)
        new = self.again(self.conn)
        self.assertIn("big.iso from bob", " ".join(new.dcc.listing()))
        self.assertEqual(new.dcc.going(), 1, "so closing the program asks first")
        new.commands.handle("dcc", "close bob")
        self.assertEqual(going.state, dcc.CLOSED)

    def test_a_direct_chat_goes_on(self):
        self.conn.commands.handle("dcc", "chat bob")
        _, _, port = self.sent_offer()
        with socket.create_connection(("127.0.0.1", int(port))) as bob:
            self.assertTrue(wait_for(lambda: "=bob" in self.conn.queries))
            new = self.again(self.conn)
            self.assertIn("=bob", new.queries)
            bob.sendall(b"still here\n")
            self.assertTrue(wait_for(lambda: "=bob" in new.unread))
            self.assertNotIn("=bob", self.conn.unread)
            new.send_chat("=bob", "me too")
            bob.settimeout(5)
            self.assertEqual(bob.recv(100), b"me too\n")
            new.close_query("=bob")
            self.assertEqual(bob.recv(100), b"")


if __name__ == "__main__":
    unittest.main()
