# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.10: the title bar can also say your channel and server."""

import unittest

import support  # noqa: F401 (sets up the tests)

from simple_irc.app_info import TITLE
from test_window import WindowTestCase, settle


class TitleOffTests(WindowTestCase):
    def test_only_the_program_as_before(self):
        self.sign_in()
        self.frame.update_title()
        self.assertEqual(self.frame.GetTitle(), TITLE)


class TitleTests(WindowTestCase):
    settings_changes = {"title_place": True}

    def test_channel_and_server(self):
        conn = self.sign_in()
        self.frame.update_title()
        self.assertEqual(self.frame.GetTitle(), f"{TITLE}, #test, {conn.name}")
        self.assertIn("version", TITLE)

    def test_follows_you(self):
        conn = self.sign_in()
        conn.handle_line(":bob!u@h PRIVMSG Apple :hi")
        self.frame.commands.handle("/query bob")
        settle()
        self.frame.update_title()
        self.assertEqual(self.frame.GetTitle(), f"{TITLE}, bob, private, {conn.name}")

    def test_no_channel_yet(self):
        conn = self.frame.servers.active
        assert conn is not None
        conn.channel = None
        self.frame.update_title()
        self.assertEqual(self.frame.GetTitle(), f"{TITLE}, {conn.name}")


if __name__ == "__main__":
    unittest.main()
