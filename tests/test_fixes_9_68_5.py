# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.68.5: numbers 10, 16 and 21 of the spot audit and 38, 39 and 41 of the high
audit of 22 December 2026, each tried the way it went wrong."""

import asyncio
import os
import socket
import subprocess
import threading
import unittest
from dataclasses import replace
from unittest import mock

import support
from support import FakeFrame, make_connection

from simple_irc.network import dcc
from simple_irc.ui import close_check, now_playing, paste_lines, typed_commands
from simple_irc.ui.paste_lines import PasteDialog
from simple_irc.ui.reminders import Waiting
from test_dcc import LOOPBACK, TransferTestCase, offer, serve
from test_window import WindowTestCase, settle


class SlowWindowsTests(unittest.TestCase):
    """10: when PowerShell was too slow, its whole hidden script was read out."""

    def test_only_a_short_reason_is_said(self):
        slow = subprocess.TimeoutExpired(["powershell.exe", "x" * 4000], now_playing.WAIT_SECONDS)
        with (
            mock.patch.object(now_playing.subprocess, "run", side_effect=slow),
            self.assertRaises(OSError) as caught,
        ):
            support.REAL_ASK_WINDOWS("a script")
        self.assertEqual(str(caught.exception), "Windows did not answer within 15 seconds")


class QuestionsBeforeSendingTests(WindowTestCase):
    """16: two questions about one message took 4 presses of Enter, and three took 8."""

    settings_changes = {"forgot_slash": True, "ask_split": True, "ask_big": True, "ask_repeat": True}

    def setUp(self):
        super().setUp()
        self.conn = self.sign_in()
        self.conn.sent.clear()
        self.enterContext(mock.patch.object(typed_commands, "BIG_CHANNEL", 0))

    def enter(self, text):
        self.frame.input_box.SetValue(text)
        self.frame.commands.on_enter(None)  # pyright: ignore[reportArgumentType]
        settle()

    def presses(self, text):
        """How many presses of Enter it takes to send text."""
        self.conn.sent.clear()
        for count in range(1, 12):
            self.enter(text)
            if any(line.startswith("PRIVMSG") for line in self.conn.sent):
                return count
        return self.fail("never sent")

    def test_one_press_for_each_question(self):
        self.assertEqual(self.presses("hello"), 2, "a big channel")
        self.assertEqual(self.presses("hello"), 3, "a big channel, and the same again")
        self.assertEqual(self.presses("join #python"), 3, "a forgotten slash, and a big channel")
        self.assertEqual(self.presses("msg " + ("word " * 200).strip()), 4, "three questions")

    def test_asked_again_the_next_time(self):
        self.assertEqual(self.presses("one"), 2)
        self.assertEqual(self.presses("two"), 2)
        self.assertEqual(self.presses("one"), 2)

    def test_asked_again_in_another_place(self):
        self.enter("hello")
        self.conn.handle_line(":Apple!u@h JOIN #other")
        self.conn.channel = "#other"
        self.enter("hello")
        self.assertFalse(any(line.startswith("PRIVMSG") for line in self.conn.sent))


class LongPasteTests(WindowTestCase):
    """21: lines after the first 100 were left out without a word."""

    settings_changes = {"ask_paste": True}

    def paste(self, count):
        self.sign_in()
        seen = []

        def show(dialog):
            seen.append((dialog.GetTitle(), dialog.send_button.GetLabel()))
            return 0

        text = "\n".join(f"line {n}" for n in range(count))
        with (
            mock.patch.object(paste_lines, "clipboard_text", return_value=text),
            mock.patch.object(PasteDialog, "ShowModal", show),
        ):
            self.frame.several.on_paste(mock.Mock())
        return seen

    def test_it_says_so(self):
        self.assertEqual(
            self.paste(150),
            [("Send only the first 100 of 150 lines to #test?", "&Send the first 100 lines")],
        )

    def test_a_hundred_all_go(self):
        self.assertEqual(self.paste(100), [("Send 100 lines to #test?", "&Send 100 lines")])


class NicknameTests(unittest.TestCase):
    """38: Apple, then Apple_, then Apple__, one more at each drop."""

    TAKEN = b":srv 433 * Apple :Nickname is already in use\r\n"

    def setUp(self):
        self.conn = make_connection(FakeFrame(), nick="Apple")

    def connect(self, *lines):
        """One connection that says these lines, then drops. The nicknames asked for."""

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
        return [line for line in self.conn.sent if line.startswith("NICK")]

    def test_your_own_is_asked_for_each_time(self):
        for _ in range(3):
            asked = self.connect(self.TAKEN, b":srv 001 Apple_ :Welcome\r\n")
            self.assertEqual(asked, ["NICK Apple", "NICK Apple_"])
        self.assertEqual(self.connect(b":srv 001 Apple :Welcome\r\n"), ["NICK Apple"])

    def test_one_you_chose_is_kept(self):
        self.connect(b":srv 001 Apple :Welcome\r\n")
        self.conn.commands.handle("nick", "Pear")
        self.conn.handle_line(":Apple!u@h NICK Pear")
        self.assertEqual(self.connect(b":srv 001 Pear :Welcome\r\n"), ["NICK Pear"])

    def test_one_that_was_refused_is_not(self):
        self.connect(b":srv 001 Apple :Welcome\r\n")
        self.conn.commands.handle("nick", "Pear")
        self.assertEqual(self.connect(), ["NICK Apple"])


class PartKeptTests(TransferTestCase):
    """39: a part you had was deleted if they did not agree to carry on and then failed."""

    def setUp(self):
        super().setUp()
        self.data = os.urandom(10_000)
        self.part = self.folder / "a.txt.part"
        self.part.write_bytes(self.data[:3_000])
        dcc.write_note(self.folder / "a.txt", "bob", "a.txt", len(self.data))
        self.enterContext(mock.patch.object(dcc, "RESUME_WAIT", 0.1))

    def accept(self, port):
        offer(self.conn, f"DCC SEND a.txt {LOOPBACK} {port} {len(self.data)}")
        self.conn.commands.handle("dcc", "accept")
        transfer = self.conn.dcc.transfers[-1]
        self.finish(transfer)
        return transfer

    def test_they_cannot_be_reached(self):
        with socket.socket() as unused:
            unused.bind(("127.0.0.1", 0))
            port = unused.getsockname()[1]
        transfer = self.accept(port)
        self.assertEqual(transfer.state, dcc.FAILED)
        self.assertEqual(self.part.read_bytes(), self.data[:3_000])
        self.assertIn("The 30 percent received is kept", self.conn.frame.last().text)

    def test_they_send_nothing(self):
        with socket.create_server(("127.0.0.1", 0)) as server:
            hangs_up = threading.Thread(target=lambda: server.accept()[0].close())
            hangs_up.start()
            transfer = self.accept(server.getsockname()[1])
            hangs_up.join(5)
        self.assertTrue(transfer.kept)
        self.assertEqual(self.part.read_bytes(), self.data[:3_000])

    def test_what_arrives_takes_its_place(self):
        self.accept(serve(b"new", []))
        self.assertEqual(self.part.read_bytes(), b"new")


class CloseWithLaterTests(WindowTestCase):
    """41: closing did not mention messages for later, which are then lost."""

    def setUp(self):
        super().setUp()
        self.sign_in()
        self.frame.input_box.SetValue("")
        self.frame.reminders.waiting = [
            Waiting("see you soon", 9e9, "id", "#test"),
            Waiting("check the oven", 9e9),
        ]
        self.addCleanup(self.frame.reminders.waiting.clear)

    def test_said(self):
        self.assertEqual(close_check.unsent(self.frame), ["a message for later"])
        self.frame.reminders.waiting.append(Waiting("bye", 9e9, "id", "#test"))
        self.assertEqual(close_check.unsent(self.frame), ["2 messages for later"])

    def test_not_if_they_are_kept(self):
        self.frame.settings = replace(self.frame.settings, keep_reminders=True)
        self.assertEqual(close_check.unsent(self.frame), [])


if __name__ == "__main__":
    unittest.main()
