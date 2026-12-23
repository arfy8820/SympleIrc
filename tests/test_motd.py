# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.7: /motd asks the server for its message of the day again."""

import unittest
from unittest import mock

from support import FakeFrame, make_connection, registered

MOTD = (
    ":srv 375 Apple :- srv Message of the day -",
    ":srv 372 Apple :- Welcome to the test",
    ":srv 376 Apple :End",
)


class MotdTests(unittest.TestCase):
    def setUp(self):
        self.conn = registered(make_connection(FakeFrame()))
        self.conn.notify.started = True  # the server's welcome is over
        self.conn.sent.clear()

    def shown(self, start):
        return [(m.text, m.speak) for m in self.conn.frame.messages[start:]]

    def test_asked_for_it(self):
        start = len(self.conn.frame.messages)
        self.conn.handle_command("motd", "")
        self.assertEqual(self.conn.sent, ["MOTD"])
        with mock.patch.object(self.conn.notify, "start") as start_friends:
            for line in MOTD:
                self.conn.handle_line(line)
        start_friends.assert_not_called()  # not a fresh connection
        self.assertEqual(
            self.shown(start),
            [
                ("Asked the server for its message of the day.", False),
                ("srv Message of the day -", True),
                ("Welcome to the test", True),
                ("That is the end of the message of the day.", False),
            ],
        )
        self.assertFalse(self.conn.motd_asked)

    def test_another_server(self):
        self.conn.handle_command("motd", "irc.example.net extra")
        self.assertEqual(self.conn.sent, ["MOTD irc.example.net"])

    def test_none(self):
        self.conn.handle_command("motd", "")
        start = len(self.conn.frame.messages)
        self.conn.handle_line(":srv 422 Apple :MOTD File is missing")
        self.assertEqual(self.shown(start), [("The server has no message of the day.", True)])

    def test_left_out_when_connecting(self):
        self.conn.notify.started = False
        start = len(self.conn.frame.messages)
        with mock.patch.object(self.conn.notify, "start") as start_friends:
            for line in MOTD:
                self.conn.handle_line(line)
            self.conn.handle_line(":srv 375 Apple")  # nothing after it
        start_friends.assert_called_once()
        self.assertEqual(self.shown(start), [])


if __name__ == "__main__":
    unittest.main()
