# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.73: numbers 20, 23, 24, 25 and 26 of the spot audit and 40, 44 and 45 of the
high audit of 22 December 2026, each tried the way it went wrong."""

import http.client
import http.server
import socket
import ssl
import threading
import time
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

import support  # noqa: F401  (first: it tells Python where the program is)

from simple_irc.network import dcc, link_titles
from simple_irc.ui.time_tools import days_text, parse_date
from simple_irc.ui.unit_convert import convert_text
from test_dcc import TransferTestCase, offer
from test_window import WindowTestCase, settle

CERTIFICATE = Path(__file__).parent / "certificates" / "test_certificate.pem"


class ConvertTests(unittest.TestCase):
    """20: /convert 0,125 kg to g answered 125,000 grams."""

    def test_a_comma_before_decimals(self):
        for asked, said in (
            ("0,125 kg to g", "0.12 kilograms is 125 grams."),
            ("-0,500 km to m", "-0.5 kilometres is -500 metres."),
            ("1234,567 m to m", "1,234.57 metres is 1,234.57 metres."),
            ("1,125 kg to kg", "1,125 kilograms is 1,125 kilograms."),
            ("1,5 kg to g", "1.5 kilograms is 1,500 grams."),
            ("1,234,567.5 g to g", "1,234,567.5 grams is 1,234,567.5 grams."),
        ):
            self.assertEqual(convert_text(asked), said)


class LeapDayTests(unittest.TestCase):
    """44: /days 29 feb gave the usage message unless this year was a leap year."""

    def test_the_next_one(self):
        for today, year in ((date(2026, 12, 22), 2028), (date(2028, 3, 1), 2032), (date(2097, 1, 1), 2104)):
            self.assertEqual(parse_date("29 feb", today), (date(year, 2, 29), False))
        self.assertEqual(days_text("feb 29", date(2028, 2, 28)), "Tuesday 29 February is tomorrow.")
        for never in ("29 feb 2027", "30 feb", "31/11"):
            self.assertIsNone(parse_date(never, date(2026, 12, 22)))


class RiskyFileTests(unittest.TestCase):
    """45: some kinds of file that can run programs were offered without a warning."""

    def test_they_are_named(self):
        for kind in ("jnlp", "rdp", "iqy", "dotm", "msu", "pyz", "website", "webloc"):
            self.assertIn(
                f"Careful: .{kind} files can run programs", dcc.risky_note(f"Report.{kind.upper()}")
            )
        self.assertEqual(dcc.risky_note("report.pdf"), "")


class OfferedAgainTests(TransferTestCase):
    """25: a missed offer held on to the part, so the next one started from the beginning."""

    def test_the_next_offer_carries_on(self):
        path = self.folder / "a.txt"
        dcc.part_of(path).write_bytes(b"x" * 25)
        dcc.write_note(path, "bob", "a.txt", 100)
        for port in (5000, 5001):
            offer(self.conn, f"DCC SEND a.txt 2130706433 {port} 100")
            self.assertIn("You have 25 percent of it", self.conn.frame.last().text)
        [waiting] = self.conn.dcc.transfers
        self.assertEqual((waiting.port, waiting.resume_from), (5001, 25))

    def test_other_offers_stay(self):
        for nick, name, size in (
            ("bob", "a.txt", 100),
            ("bob", "b.txt", 100),
            ("bob", "a.txt", 7),
            ("al", "a.txt", 100),
        ):
            offer(self.conn, f"DCC SEND {name} 2130706433 5000 {size}", nick=nick)
        self.assertEqual(len(self.conn.dcc.transfers), 4)


class TitleAddressTests(unittest.TestCase):
    """24: titles were missing or garbled."""

    def test_addresses_in_plain_letters(self):
        for typed, asked in (
            ("https://example.com/a%20b?q=1#x", "https://example.com/a%20b?q=1#x"),
            (
                "https://de.wikipedia.org/wiki/Schön?a=é&b=%C3",
                "https://de.wikipedia.org/wiki/Sch%C3%B6n?a=%C3%A9&b=%C3",
            ),
            ("http://bücher.example:8080/", "http://xn--bcher-kva.example:8080/"),
        ):
            self.assertEqual(link_titles.plain_address(typed), asked)

    def test_the_encoding_a_page_names_itself(self):
        def title(data, named=None):
            return link_titles.title_in(link_titles.page_text(data, link_titles.page_charset(data, named)))

        word = "Привет"
        for start in (
            '<meta charset="windows-1251">',
            "<META http-equiv=x content='text/html; charset=windows-1251'>",
        ):
            page = f"<html>{start}<title>{word}</title>".encode("windows-1251")
            self.assertEqual(title(page), word)
        page = f'<meta charset="utf-16"><title>{word}</title>'.encode()
        self.assertEqual(title(page), word, "it was read, so it is not UTF-16")
        self.assertEqual(title(f"\ufeff<title>{word}</title>".encode("utf-16-le")), word)
        self.assertEqual(title(f"<title>{word}</title>".encode("koi8-r"), "koi8-r"), word, "the site said")
        self.assertEqual(title(f"<title>{word}</title>".encode()), word)
        self.assertEqual(title(b'<meta charset="punycode"><title>hi</title>'), "hi")


class SecureTitleTests(unittest.TestCase):
    """23: the 8 second limit did nothing for https."""

    def fetch(self, answer, deadline=1.5, page="slow"):
        """(the title, or None if it failed; how long it took), from a real https server."""
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(CERTIFICATE)
        trusting = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        trusting.check_hostname, trusting.verify_mode = False, ssl.CERT_NONE
        server = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(server.close)
        stop = threading.Event()
        self.addCleanup(stop.set)

        def serve():
            try:
                client = server.accept()[0]
                with client:
                    answer(client, context, stop)
            except OSError:
                pass

        threading.Thread(target=serve, daemon=True).start()
        started = time.monotonic()
        with (
            mock.patch.object(link_titles, "public", return_value=True),
            mock.patch.object(link_titles, "client_context", return_value=trusting),
            mock.patch.object(link_titles, "DEADLINE", deadline),
        ):
            try:
                title = link_titles.fetch_title(f"https://127.0.0.1:{server.getsockname()[1]}/{page}")
            except (OSError, ValueError, http.client.HTTPException):
                title = None
        return title, time.monotonic() - started

    def test_an_ordinary_page(self):
        def answer(client, context, stop):
            with context.wrap_socket(client, server_side=True) as secure:
                asked = secure.recv(4096)
                secure.sendall(
                    b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<title>" + asked[4:11] + b"</title>"
                )

        self.assertEqual(self.fetch(answer, 8, "ö")[0], "/%C3%B6")

    def test_a_page_that_drips_is_stopped(self):
        def answer(client, context, stop):
            with context.wrap_socket(client, server_side=True) as secure:
                secure.recv(4096)
                for byte in b"HTTP/1.1 200 OK\r\nX: " + b"y" * 40:
                    if stop.wait(0.3):
                        return
                    secure.sendall(bytes([byte]))

        title, took = self.fetch(answer)
        self.assertIsNone(title)
        self.assertLess(took, 4)

    def test_a_silent_start_is_stopped(self):
        title, took = self.fetch(lambda client, context, stop: stop.wait(10))
        self.assertIsNone(title)
        self.assertLess(took, 4)

    def test_silence_part_way_is_stopped(self):
        """Also where cutting the connection does not wake the read, as on Windows."""

        def answer(client, context, stop):
            with context.wrap_socket(client, server_side=True) as secure:
                secure.recv(4096)
                stop.wait(1)
                secure.sendall(b"HTTP/1.1 200 OK\r\nX: ")
                stop.wait(10)

        for silent in (answer, lambda client, context, stop: stop.wait(10)):
            with mock.patch.object(link_titles, "cut"):
                title, took = self.fetch(silent)
            self.assertIsNone(title)
            self.assertLess(took, 4)


class UpdateTwiceTests(WindowTestCase):
    """26: /update during a download could start a second one."""

    def test_only_one_download(self):
        updates = self.frame.updates
        jobs = []
        updates.run = jobs.append
        with mock.patch("wx.MessageBox", return_value=2) as box:  # wx.YES
            updates.offer("https://example.com/latest-version.txt", "99.1")
            updates.offer("https://example.com/latest-version.txt", "99.1")
        self.assertEqual((box.call_count, len(jobs)), (1, 1))
        with mock.patch("simple_irc.app_info.UPDATE_ADDRESS", "https://example.com/latest-version.txt"):
            self.frame.commands.handle("/update")
            settle()
            self.assertIn("already checking or downloading", self.speaker.spoken[-1])
            with mock.patch.object(updates, "fetch_bytes", side_effect=OSError("no")):
                jobs.pop()()  # it fails
            self.assertFalse(updates.downloading)
            self.frame.commands.handle("/update")
        self.assertEqual(len(jobs), 1, "and it can be asked again")


class SleepTests(WindowTestCase):
    """40: timers can stand still while the computer sleeps, so reminders came late."""

    def setUp(self):
        super().setUp()
        self.conn = self.sign_in()
        self.conn.sent.clear()
        self.reminders = self.frame.reminders
        self.addCleanup(self.reminders.stop_all)

    def wake(self, seconds):
        """The computer slept, and the timers with it: only the clock went on."""
        for item in self.reminders.waiting:
            item.due -= seconds
        self.reminders.look()
        settle()

    def test_a_reminder_comes_on_waking(self):
        self.frame.commands.handle("/remind 10m check the oven")
        self.assertTrue(self.reminders.looks.IsRunning())
        self.wake(60)
        self.assertEqual(len(self.reminders.waiting), 1, "not yet")
        timer = self.reminders.waiting[0].timer
        self.wake(3600)
        self.assertTrue(self.lines()[-1].endswith("Reminder: check the oven"))
        self.assertEqual(self.reminders.waiting, [])
        assert timer is not None
        self.assertFalse(timer.IsRunning())
        self.reminders.look()
        self.assertFalse(self.reminders.looks.IsRunning(), "nothing waits, so it stops looking")

    def test_a_repeating_one_comes_once(self):
        self.frame.commands.handle("/remind every 1h stretch")
        self.wake(5.5 * 3600)
        self.assertEqual(sum(line.endswith("Reminder: stretch") for line in self.lines()), 1)
        [item] = self.reminders.waiting
        self.assertAlmostEqual(item.due - time.time(), 1800, delta=5)

    def test_a_message_is_not_sent_hours_late(self):
        self.frame.commands.handle("/later 10m good night")
        self.wake(8 * 3600)
        self.assertEqual(self.conn.sent, [])
        self.assertIn("while the computer was asleep, so it was not sent: good night", self.lines()[-1])
        self.frame.commands.handle("/later 10m see you")
        self.wake(630)
        self.assertEqual(self.conn.sent, ["PRIVMSG #test :see you"], "half a minute late is fine")


if __name__ == "__main__":
    unittest.main()
