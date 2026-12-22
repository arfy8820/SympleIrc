# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Asking before the password is sent (release 9.71): signing in (sasl_login.py) with
"Sign in without sending my password" ticked, and the question itself (password_question.py)."""

import time
import unittest
from dataclasses import replace
from unittest import mock

import wx

from support import FakeFrame, make_connection

from simple_irc.network import sasl_login
from simple_irc.network.sasl_login import LOGIN_TIMEOUT, SignInStage
from test_window import WindowTestCase, settle

PLAIN = "AUTHENTICATE PLAIN"


class AskingTests(unittest.TestCase):
    def setUp(self):
        # Answers are handed to the network thread: here, there and then.
        self.enterContext(
            mock.patch.object(sasl_login.network, "call", lambda function, *args: function(*args))
        )
        self.restarts: list[str] = []

    def connect(self, conn=None, offered="sasl=PLAIN", **changes):
        if conn is None:
            details = {"password": "pencil", "account": "user", "scram": True, **changes}
            conn = make_connection(FakeFrame(), **details)
            conn.running = True
            conn.restart = self.restarts.append  # pyright: ignore[reportAttributeAccessIssue]
        conn.sent.clear()
        conn.caps.start()
        conn.handle_line(f":srv CAP * LS :{offered}")
        conn.handle_line(":srv CAP * ACK :sasl")
        return conn

    def leave_it(self, conn):
        """No answer until the server can wait no longer."""
        with mock.patch.object(sasl_login.time, "time", return_value=time.time() + LOGIN_TIMEOUT + 1):
            conn.caps.check_timeout()

    def test_nothing_is_sent_while_asking(self):
        conn = self.connect()
        self.assertEqual(conn.sign_in.stage, SignInStage.ASKING)
        conn.handle_line("AUTHENTICATE +")
        self.assertFalse([line for line in conn.sent if line.startswith("AUTHENTICATE")])
        self.assertNotIn("CAP END", conn.sent, "the server is kept waiting for the answer")

    def test_yes_sends_it_and_is_remembered(self):
        conn = self.connect()
        conn.frame.password_answered(True)
        self.assertEqual(conn.sent[-1], PLAIN)
        conn.handle_line("AUTHENTICATE +")
        conn.handle_line(":srv 903 user :ok")
        self.assertTrue(conn.sign_in.signed_in)
        self.connect(conn)
        self.assertEqual(conn.sent[-1], PLAIN)
        self.assertEqual(len(conn.frame.password_questions), 1, "not asked again")

    def test_a_yes_is_only_for_the_same_details(self):
        for change in (
            {"server": "irc.elsewhere.net"},
            {"password": "new"},
            {"account": "other"},
            {"port": 7000},
        ):
            with self.subTest(change):
                conn = self.connect()
                conn.frame.password_answered(True)
                conn.profile = replace(conn.profile, **change)
                self.connect(conn)
                self.assertNotIn(PLAIN, conn.sent)
                self.assertEqual(len(conn.frame.password_questions), 2)

    def test_no_carries_on_and_holds_when_it_reconnects_by_itself(self):
        conn = self.connect()
        conn.frame.password_answered(False)
        self.assertEqual(conn.sent[-1], "CAP END")
        self.connect(conn)
        self.assertNotIn(PLAIN, conn.sent)
        self.assertEqual(conn.sent[-1], "CAP END")
        self.assertEqual(len(conn.frame.password_questions), 1)
        self.assertIn("As you chose, it was not sent", conn.frame.last().text)

    def test_connecting_again_yourself_asks_again(self):
        conn = self.connect()
        conn.frame.password_answered(False)
        type(conn).restart(conn, "manual")  # /reconnect
        self.connect(conn)
        self.assertEqual(len(conn.frame.password_questions), 2)

    def test_no_answer_in_time_then_yes_connects_again(self):
        conn = self.connect()
        self.leave_it(conn)
        self.assertEqual(conn.sent[-1], "CAP END")
        self.assertNotIn(PLAIN, conn.sent)
        self.assertIn("The server cannot wait any longer", conn.frame.last().text)
        conn.frame.password_answered(True)
        self.assertEqual(self.restarts, ["manual"])
        self.connect(conn)
        self.assertEqual(conn.sent[-1], PLAIN)

    def test_no_answer_in_time_then_no(self):
        conn = self.connect()
        self.leave_it(conn)
        conn.frame.password_answered(False)
        self.assertEqual(self.restarts, [])
        self.assertEqual(conn.frame.last().text, "Your password was not sent.")

    def test_yes_after_disconnecting_does_not_connect(self):
        conn = self.connect()
        conn.sign_in.connection_ended()
        conn.running = False
        conn.frame.password_answered(True)
        self.assertEqual(self.restarts, [])
        self.assertNotIn(PLAIN, conn.sent)

    def test_one_question_however_often_it_reconnects(self):
        conn = self.connect()
        for _ in range(3):
            conn.sign_in.connection_ended()
            self.connect(conn)
        self.assertEqual(len(conn.frame.password_questions), 1)
        conn.frame.password_answered(True)
        self.assertEqual(conn.sent[-1], PLAIN)

    def test_details_changed_while_asking_asks_again(self):
        conn = self.connect()
        conn.profile = replace(conn.profile, password="new")
        conn.frame.password_answered(True)
        self.assertNotIn(PLAIN, conn.sent, "that yes was for the old password")
        self.assertEqual(len(conn.frame.password_questions), 2)
        conn.frame.password_answered(True)
        self.assertEqual(conn.sent[-1], PLAIN)

    def test_after_a_certificate_is_not_accepted(self):
        conn = self.connect(offered="sasl=EXTERNAL,PLAIN", certificate="mine.pem")
        self.assertEqual(conn.sent[-1], "AUTHENTICATE EXTERNAL")
        conn.handle_line(":srv 904 user :no")
        self.assertNotIn(PLAIN, conn.sent)
        self.assertEqual(len(conn.frame.password_questions), 1)
        self.assertIn("Your certificate was not accepted.", conn.frame.texts())

    def welcomed(self, conn=None, nick="Apple_", signed_in=True):
        """Signed in without sending the password, but someone has your nickname."""
        if conn is None:
            conn = make_connection(FakeFrame(), password="pencil", scram=True, regain=True)
        conn.sent.clear()
        conn.sign_in.start()
        conn.sign_in.signed_in = signed_in
        conn.handle_line(f":srv 001 {nick} :Welcome")
        return conn

    def told_nickserv(self, conn):
        return "PRIVMSG NickServ :REGAIN Apple pencil" in conn.sent

    def test_nickserv_is_not_sent_it_while_asking(self):
        conn = self.welcomed()
        self.assertFalse(any("pencil" in line for line in conn.sent))
        self.assertTrue(conn.frame.asked_nickserv)
        self.assertIn("Someone has your nickname Apple", conn.frame.password_questions[0])

    def test_nickserv_yes(self):
        conn = self.welcomed()
        conn.frame.password_answered(True)
        self.assertTrue(self.told_nickserv(conn))
        self.welcomed(conn)
        self.assertTrue(self.told_nickserv(conn))
        self.assertEqual(len(conn.frame.password_questions), 1, "not asked again")
        self.assertIsNone(conn.sign_in.usual_way.yes, "a yes for NickServ is not one for signing in")

    def test_nickserv_no_holds_until_you_reconnect(self):
        conn = self.welcomed()
        conn.frame.password_answered(False)
        self.welcomed(conn)
        self.assertFalse(self.told_nickserv(conn))
        self.assertEqual(len(conn.frame.password_questions), 1)
        self.assertIn("As you chose, your password was not sent to NickServ", conn.frame.last().text)
        conn.sign_in.ask_again()  # /reconnect
        self.welcomed(conn)
        self.assertEqual(len(conn.frame.password_questions), 2)

    def test_nickserv_yes_too_late(self):
        conn = self.welcomed()
        conn.nick = "Apple"
        conn.frame.password_answered(True)
        self.assertFalse(self.told_nickserv(conn), "you have your nickname already")
        conn = self.welcomed()
        conn.connected = False
        conn.frame.password_answered(True)
        self.assertFalse(self.told_nickserv(conn), "disconnected")

    def test_nickserv_yes_when_no_longer_signed_in(self):
        conn = self.welcomed()
        self.welcomed(conn, signed_in=False)
        conn.frame.password_answered(True)
        self.assertFalse(self.told_nickserv(conn), "that NickServ may not be the real one")

    def test_nickserv_details_changed_while_asking(self):
        conn = self.welcomed()
        conn.profile = replace(conn.profile, password="new")
        conn.frame.password_answered(True)
        self.assertFalse(any("REGAIN" in line for line in conn.sent))
        self.assertEqual(len(conn.frame.password_questions), 2)

    def test_nickserv_not_asked_about_after_a_yes_for_signing_in(self):
        conn = self.connect(regain=True)
        conn.frame.password_answered(True)
        conn.handle_line(":srv 903 user :ok")
        conn.handle_line(":srv 001 Apple_ :Welcome")
        self.assertTrue(self.told_nickserv(conn))
        self.assertEqual(len(conn.frame.password_questions), 1)


class QuestionTests(WindowTestCase):
    """The question, in the real window."""

    def ask(self, answer):
        self.styles = 0
        self.seen = []

        def show(dialog):
            self.seen.append((dialog.GetMessage(), dialog.GetOKLabel(), dialog.GetCancelLabel()))
            self.styles = dialog.GetMessageDialogStyle()
            return answer

        self.answers: list[bool] = []
        with mock.patch.object(wx.MessageDialog, "ShowModal", show):
            for conn in self.frame.connections:
                self.frame.ask_send_password(conn, "This server does not offer it", self.answers.append)
            settle()

    def test_each_server_asks_in_turn(self):
        self.ask(wx.ID_OK)
        self.assertEqual(self.answers, [True, True])
        self.assertIn("Local: This server does not offer it.", self.seen[0][0])
        self.assertIn("Other: This server does not offer it.", self.seen[1][0])

    def test_only_the_send_button_sends(self):
        for answer in (wx.ID_CANCEL, wx.ID_NONE, wx.ID_NO):
            with self.subTest(answer):
                self.ask(answer)
                self.assertEqual(self.answers, [False, False])

    def test_starts_on_do_not_send_and_no_letter_presses_a_button(self):
        self.ask(wx.ID_CANCEL)
        self.assertTrue(self.styles & wx.CANCEL_DEFAULT)
        self.assertEqual(self.seen[0][1:], ("Send my password", "Do not send it"))

    def test_the_nickserv_question(self):
        seen = []

        def show(dialog):
            seen.append(dialog.GetMessage())
            return wx.ID_CANCEL

        answers: list[bool] = []
        with mock.patch.object(wx.MessageDialog, "ShowModal", show):
            self.frame.ask_send_password(self.frame.connections[0], "Someone has it", answers.append, True)
            settle()
        self.assertEqual(answers, [False])
        self.assertIn("Send your password to NickServ", seen[0])

    def test_waits_for_another_window(self):
        questions = self.frame.password_questions
        with (
            mock.patch.object(questions, "window_open", return_value=True),
            mock.patch("wx.CallLater") as later,
        ):
            self.ask(wx.ID_OK)
        self.assertEqual((self.answers, self.seen), ([], []))
        later.assert_called_once()
        with mock.patch.object(wx.MessageDialog, "ShowModal", lambda dialog: wx.ID_OK):
            questions.show_next()
        self.assertEqual(self.answers, [True, True])


if __name__ == "__main__":
    unittest.main()
