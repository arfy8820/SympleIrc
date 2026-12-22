# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.43.1: the fixes from the security review of 16 December 2026. Nothing here
uses the internet or another computer."""

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.network import client_certificate, link_titles
from simple_irc.protocol.links import find_links
from simple_irc.settings import backup
from simple_irc.settings.dcc_choices import folder_problem
from simple_irc.settings.paths import on_another_computer, windows_tool
from simple_irc.ui import now_playing, pc_flip_wifi
from test_words_sounds_titles import FakeFrame, make_connection, registered

ELSEWHERE = (r"\\evil\share\x.wav", "//evil/share/x.wav", r"\/evil\share\x.wav", r" /\evil\share\x.wav")


class TitleTests(unittest.TestCase):
    def test_pages_made_to_be_slow(self):
        size = link_titles.MAX_BYTES
        for piece in ("<title", "<title>", "<title ", "</title", "<title></title", "<title>&", " "):
            with self.subTest(piece):
                page = "<title>" * (piece == " ") + piece * (size // len(piece))
                start = time.perf_counter()
                link_titles.title_in(page)
                self.assertLess(time.perf_counter() - start, 2)  # it was up to 30 seconds

    def test_ordinary_titles(self):
        for page, title in (
            ("<title>One</title><title>Two</title>", "One"),
            ('<title data-x="y">\n A &amp; B\n</TITLE >', "A & B"),
            ("<title>a < b</title>", "a < b"),
            ("<title></title>", ""),
            ("<title>never closed", ""),
        ):
            with self.subTest(page):
                self.assertEqual(link_titles.title_in(page), title)

    def test_slow_encodings_are_not_used(self):
        for name in ("punycode", "IDNA", "no-such", "bad\0name", "hex"):
            with self.subTest(name):
                self.assertEqual(link_titles.page_text(b"caf\xc3\xa9", name), "caf\u00e9")
        self.assertEqual(link_titles.page_text(b"caf\xe9", "latin-1"), "caf\u00e9")

    def test_not_for_a_hidden_message(self):
        conn = make_connection(FakeFrame(link_titles=True, hidden_words=("spam",)))
        registered(conn)
        with mock.patch.object(link_titles, "say_title") as say:
            conn.handle_line(":bob!u@h PRIVMSG #test :spam https://example.com")
            say.assert_not_called()
            conn.handle_line(":bob!u@h PRIVMSG #test :ham https://example.com")
            say.assert_called_once()


class LinkTests(unittest.TestCase):
    def test_thousands_of_brackets(self):
        start = time.perf_counter()
        for _ in range(20):
            self.assertEqual(find_links("http://a.com" + ")" * 60000), ["http://a.com"])
        self.assertLess(time.perf_counter() - start, 3)  # it was over 10 seconds

    def test_trimming_is_the_same(self):
        for text, link in (
            ("https://a.com/x_(y)).", "https://a.com/x_(y)"),
            ("https://a.com/[b]]!)", "https://a.com/[b]"),
            ("https://a.com/(", "https://a.com/("),
        ):
            with self.subTest(text):
                self.assertEqual(find_links(text), [link])


class CertificateTests(unittest.TestCase):
    def test_not_from_another_computer(self):
        for path in ELSEWHERE:
            context = mock.Mock()
            with self.subTest(path), mock.patch.object(client_certificate, "Path") as opened:
                with self.assertRaisesRegex(client_certificate.CertificateFileError, "another computer"):
                    client_certificate.load_into(context, path)
                self.assertEqual(client_certificate.fingerprints(path), {})
                context.load_cert_chain.assert_not_called()
                opened.assert_not_called()


class RestoreTests(unittest.TestCase):
    def restored(self, **changes):
        now = {"id": "a1", "server": "irc.example.org", "nick": "Apple", "port": 6697, "password_locked": "x"}
        theirs = {k: v for k, v in now.items() if k != "password_locked"} | changes
        with tempfile.TemporaryDirectory() as folder:
            current = Path(folder) / "settings.json"
            current.write_text(json.dumps({"servers": [now]}), encoding="utf-8")
            text = backup.merged_settings(json.dumps({"servers": [theirs]}), current)
        return json.loads(text)["servers"][0]

    def test_the_same_way_keeps_the_password(self):
        for changes in ({}, {"proxy": ""}, {"trust_own_certificate": False}):
            with self.subTest(changes):
                self.assertIn("password_locked", self.restored(**changes))

    def test_another_way_does_not(self):
        for changes in (
            {"port": 7000},
            {"proxy": "http://evil.example:8080"},
            {"trust_own_certificate": True},
        ):
            with self.subTest(changes):
                self.assertNotIn("password_locked", self.restored(**changes))


class PathTests(unittest.TestCase):
    def test_folders_on_another_computer(self):
        for path in ELSEWHERE:
            with self.subTest(path):
                self.assertTrue(on_another_computer(path))
                self.assertIn("on this computer", folder_problem(path))
        for path in (r"C:\Files", "x.wav", r"\Files", "/home/you", ""):
            with self.subTest(path):
                self.assertFalse(on_another_computer(path))

    def test_a_script_cannot_play_one(self):
        from simple_irc.scripting.script_host import ScriptHost

        frame = mock.Mock(sound_files={})
        for path in ELSEWHERE:
            with self.subTest(path), mock.patch("simple_irc.scripting.script_host.scripts_folder") as folder:
                ScriptHost(frame).play(path)
                folder.assert_not_called()


@unittest.skipUnless(sys.platform == "win32", "Windows' own programs")
class WindowsToolTests(unittest.TestCase):
    def test_they_are_there(self):
        for path in (windows_tool("netsh.exe"), now_playing.POWERSHELL):
            with self.subTest(path):
                self.assertTrue(Path(path).is_absolute() and Path(path).is_file())

    def test_they_are_what_is_run(self):
        done = mock.Mock(returncode=0, stdout=b"", stderr=b"")
        with mock.patch("subprocess.run", return_value=done) as run:
            pc_flip_wifi.ask_netsh()
        self.assertEqual(run.call_args.args[0][0], windows_tool("netsh.exe"))
        # support.py stops tests asking Windows, so now playing's own call is read instead.
        source = Path(now_playing.__file__).read_text(encoding="utf-8")
        self.assertIn('[POWERSHELL, "-NoProfile"', source)
        self.assertNotIn('["powershell', source)


if __name__ == "__main__":
    unittest.main()
