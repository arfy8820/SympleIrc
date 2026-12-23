# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.46.2: /sharelink and /addserver, sharing a server with a friend."""

import ssl
import unittest
from dataclasses import replace
from unittest import mock

import wx

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.network.server_connection import explain_connect_error
from simple_irc.settings.server_links import ServerLink, make_link, read_address, read_link
from simple_irc.settings.settings_store import ServerProfile
from simple_irc.ui import share_server
from simple_irc.ui.server_dialog import ServerDialog
from test_window import WindowTestCase


class LinkTests(unittest.TestCase):
    def channels(self, text):
        link = read_link(text)
        assert link is not None
        return link.channels

    def test_round_trip(self):
        for server, port, channel in (
            ("irc.blufudge.net", 6697, "#chat"),
            ("irc.x.net", 7000, "##c++"),
            ("irc.x.net", 6697, "#café?50%"),
            ("::1", 6697, "&local"),
        ):
            with self.subTest(channel):
                link = make_link(server, port, channel)
                self.assertTrue(link.isascii())
                self.assertEqual(read_link(link), ServerLink(server, port, (channel,)))
        self.assertEqual(make_link("irc.x.net", 6697, "#a"), "ircs://irc.x.net:6697/#a")
        self.assertEqual(make_link("irc.x.net", 6697), "ircs://irc.x.net:6697/")
        self.assertEqual(make_link("irc.x.net", 6697, "#secret key"), "ircs://irc.x.net:6697/")

    def test_other_ways_of_writing_one(self):
        expected = ServerLink("irc.x.net", 6697, ("#python",))
        for text in (
            "ircs://irc.x.net/python",
            "IRC://irc.x.net/%23python",
            "irc://irc.x.net:+6697/#python",
            "irc://irc.x.net/python,needkey",
            "irc://irc.x.net/#python?key=secret",
            "<bob> join us: ircs://irc.x.net/#python, ok?",
            "(ircs://irc.x.net/#python)",
        ):
            with self.subTest(text):
                self.assertEqual(read_link(text), expected)
        self.assertEqual(read_link("irc://irc.x.net"), ServerLink("irc.x.net"))
        self.assertEqual(read_link("irc://irc.x.net/bob,isnick"), ServerLink("irc.x.net"))
        self.assertEqual(self.channels("irc://irc.x.net/#a,#b,#A"), ("#a", "#b"))

    def test_port_that_is_not_secure(self):
        self.assertEqual(read_link("irc://irc.x.net:6667/a"), ServerLink("irc.x.net", 6697, ("#a",), True))

    def test_refused(self):
        for text in (
            "",
            "https://irc.x.net/",
            "irc://",
            "irc://bob:secret@irc.x.net/",
            "irc://irc.libera.chat@evil.example/",
            "irc://irc.x.net:99999/",
            "irc://irc.x.net:0/",
            "irc://irc.x.net:12a/",
            "irc://[nope]/",
            "ircs://[fe80::1%x\x01y]/a",  # release 9.47.1: an address that hides characters
            "ircs://[fe80::1%eth0]/a",
            "irc://-x.net/",
            "irc://x..net/",
            "irc://" + "a" * 300 + "/",
            "irc://irc.x.net/" + "a" * 2000,
        ):
            with self.subTest(text[:40]):
                self.assertIsNone(read_link(text))

    def test_nothing_hidden_in_a_channel(self):
        for bad in ("%0d%0aQUIT", "a%20key", "a%00", "%E2%80%AE" + "x", "%2Cb%0a"):
            with self.subTest(bad):
                self.assertEqual(self.channels("irc://irc.x.net/" + bad), ())
        many = ",".join(f"#c{n}" for n in range(50))
        self.assertEqual(len(self.channels("irc://irc.x.net/" + many)), 10)

    def test_address_alone(self):
        self.assertEqual(read_address("irc.x.net"), ServerLink("irc.x.net"))
        self.assertEqual(read_address("irc.x.net:7000"), ServerLink("irc.x.net", 7000))
        for text in ("banana", "two words", "irc.x.net/#a", ""):
            self.assertIsNone(read_address(text))


class ShareTests(WindowTestCase):
    def setUp(self):
        super().setUp()
        self.spoken = []
        real = self.frame.add_message

        def add_message(text, *args, **kwargs):
            self.spoken.append(text)
            return real(text, *args, **kwargs)

        patcher = mock.patch.object(self.frame, "add_message", add_message)
        patcher.start()
        self.addCleanup(patcher.stop)

    def share(self, text="/sharelink", channel="#chat", certificate=False, **changes):
        conn = self.frame.servers.active
        assert conn is not None
        conn.profile = replace(conn.profile, server="irc.x.net", port=6697, **changes)
        conn.channel = channel
        known = {"irc.x.net:6697": "AB"} if certificate else {}
        with (
            mock.patch.object(share_server, "copy_to_clipboard", return_value=True) as copy,
            mock.patch.object(share_server.known_certificates, "load", return_value=known),
        ):
            self.frame.commands.handle(text)
        return copy.call_args.args[0] if copy.called else None

    def test_share(self):
        self.assertEqual(self.share(), "ircs://irc.x.net:6697/#chat")
        self.assertIn("/addserver", self.spoken[-1])
        self.assertNotIn("Alt+A", self.spoken[-1])
        self.assertEqual(self.share("/sharelink server"), "ircs://irc.x.net:6697/")
        self.assertEqual(self.share("/sharelink #other"), "ircs://irc.x.net:6697/#other")
        self.assertIsNone(self.share("/sharelink banana"))
        self.assertTrue(self.spoken[-1].startswith("Usage"))
        self.share(certificate=True)
        self.assertIn("Alt+A", self.spoken[-1])

    def test_never_shares_private_things(self):
        self.assertEqual(self.share(channel="bob"), "ircs://irc.x.net:6697/")
        self.assertNotIn("bob", self.spoken[-1])
        link = self.share(
            channels="#chat hunter2", password="pass99", account="myname", nick="Lisa", bouncer_network="net1"
        )
        self.assertEqual(link, "ircs://irc.x.net:6697/#chat")
        self.assertIn("#chat needs a password", self.spoken[-1])
        self.assertIn("bouncer", self.spoken[-1])
        for private in ("hunter2", "pass99", "myname", "Lisa"):
            self.assertNotIn(private, self.spoken[-1])

    def add(self, text, answer=wx.ID_CANCEL, clipboard="", change=None):
        """Type /addserver, and answer its window. Returns the window's boxes, or None."""
        seen = {}

        def show(dialog):
            seen.update({name: box.GetValue() for name, box in dialog.boxes.items()})
            seen["channels"] = dialog.channels_box.GetValue()
            seen["trust"] = dialog.trust_box.GetValue()
            seen["note"] = dialog.note_box.GetValue()
            if answer == wx.ID_OK:
                if change:
                    change(dialog)
                dialog.on_ok(mock.Mock())
            return answer

        with (
            mock.patch.object(ServerDialog, "ShowModal", show),
            mock.patch.object(share_server, "clipboard_text", return_value=clipboard),
            mock.patch.object(share_server, "save_settings", return_value=True) as self.save,
            mock.patch("simple_irc.ui.servers_support.ServerConnection.start") as self.start,
        ):
            self.frame.commands.handle(text)
        return seen or None

    def test_add_from_the_clipboard(self):
        before = self.frame.settings.servers
        seen = self.add("/addserver", wx.ID_OK, "bob says ircs://irc.blufudge.net:6697/#chat")
        assert seen is not None
        self.assertEqual(
            (seen["name"], seen["server"], seen["port"]), ("Blufudge", "irc.blufudge.net", "6697")
        )
        self.assertEqual(seen["channels"], "#chat")
        self.assertFalse(seen["trust"])
        self.assertIn("irc.blufudge.net, port 6697, and channel #chat", seen["note"])
        servers = self.frame.settings.servers
        self.assertEqual(servers[:-1], before)
        self.assertEqual((servers[-1].server, bool(servers[-1].id)), ("irc.blufudge.net", True))
        self.save.assert_called_once()
        self.start.assert_called_once()
        self.assertEqual(self.frame.connections[-1].name, "Blufudge")
        self.assertIn("/server Blufudge", self.spoken[-1])

    def test_not_connected_if_unticked(self):
        self.add("/addserver irc.y.net", wx.ID_OK, change=lambda d: d.auto_box.SetValue(False))
        self.start.assert_not_called()
        self.assertIn("/connect Y", self.spoken[-1])

    def test_cancel_changes_nothing(self):
        before = self.frame.settings
        self.assertIsNotNone(self.add("/addserver irc.y.net"))
        self.assertIs(self.frame.settings, before)
        self.save.assert_not_called()
        self.start.assert_not_called()
        self.assertEqual(self.spoken[-1], "No server was added.")

    def test_no_link_or_already_there(self):
        self.assertIsNone(self.add("/addserver", clipboard="just words"))
        self.assertIn("No IRC link was found", self.spoken[-1])
        there = self.frame.settings.servers[0]
        self.assertIsNone(self.add(f"/addserver {make_link(there.server.upper(), there.port, '#z')}"))
        self.assertIn(f"as {there.name}. Type /server {there.name}, then /join #z", self.spoken[-1])

    def test_names(self):
        self.assertEqual(share_server.free_name("Libera", ["libera", "Libera 2"]), "Libera 3")
        self.assertEqual(share_server.profile_for(self.frame, ServerLink("10.0.0.1")).name, "10.0.0.1")

    def test_menu(self):
        commands = self.frame.menu_commands.values()
        self.assertIn("/sharelink", commands)
        self.assertIn("/addserver", commands)

    def test_note_only_for_a_link(self):
        dialog = ServerDialog(
            self.frame, ServerProfile(name="Libera", server="irc.libera.chat"), [], "Edit server"
        )
        self.assertIsNone(dialog.note_box)
        dialog.Destroy()


class RefusedTests(unittest.TestCase):
    def test_refusal_says_which_box(self):
        for code, tip in ((18, True), (20, True), (10, False), (62, False)):
            error = ssl.SSLCertVerificationError()
            error.verify_code = code
            said = explain_connect_error(error, "irc.x.net", 6697) or ""
            with self.subTest(code):
                self.assertEqual("Alt+A" in said, tip)


if __name__ == "__main__":
    unittest.main()
