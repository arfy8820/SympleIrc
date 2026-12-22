# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Faults found by the audit of the older code (release 9.47.1): numbers no server or person
should send, files another program is holding, damaged backups, and /channel with no name."""

import base64
import http.client
import json
import os
import sys
import tempfile
import unittest
import zipfile
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from unittest import mock

import support
from support import FakeFrame, make_connection, registered

from simple_irc.network import certificate_maker, dcc, tells
from simple_irc.protocol.irc_protocol import LATEST_MOMENT, server_moment, server_number
from simple_irc.scripting.mirc_engine import ScriptEngine
from simple_irc.settings import backup, chat_logs, paths, saved_messages
from simple_irc.settings.dcc_choices import parse_ports
from simple_irc.settings.settings_store import DEFAULT_SETTINGS, read_settings, save_settings, settings_path
from simple_irc.ui import sounds, spelling, update_check
from simple_irc.ui.main_window import with_later_changes
from simple_irc.ui.settings_dialog import SettingsDialog
from test_window import WindowTestCase, settle

HUGE = "9" * 400
ODD = ("²", "٣", "-1", "", "1.5", "x", HUGE, "9" * 5000)
LAN = "3232235777"  # 192.168.1.1


class NumberTests(unittest.TestCase):
    def test_only_sensible_numbers(self):
        self.assertEqual(server_number("42"), 42)
        self.assertEqual(server_moment("1700000000"), 1700000000.0)
        self.assertIsNone(server_moment(str(LATEST_MOMENT)))
        for text in ODD:
            with self.subTest(text=text[:20]):
                self.assertIsNone(server_number(text))
                self.assertIsNone(server_moment(text))

    def test_a_server_sending_odd_numbers(self):
        for text in (word for word in ODD if word):
            conn = registered(make_connection())
            for line in (
                f":s 005 me CHATHISTORY={text} MONITOR={text} :are supported",
                f":s 329 me #test {text}",
                f":s 333 me #test bob {text}",
                f":s 317 me bob {text} {text} :seconds idle, signon time",
                f":s 322 me #a {text} :topic",
                f":s 324 me #test +l {text}",
                f"@time={text} :bob!b@h PRIVMSG #test :hello",
            ):
                with self.subTest(line=line[:40]):
                    conn.handle_line(line)
            self.assertIn("hello", conn.frame.last().text)

    def test_odd_digits_typed(self):
        conn = registered(make_connection(FakeFrame(dcc=True)))
        for line in ("dcc accept ²", "dcc close ²", "history ²", "channel ²"):
            with self.subTest(line=line):
                name, _, rest = line.partition(" ")
                conn.commands.handle(name, rest)

    def test_channel_with_only_commas(self):
        conn = registered(make_connection())
        for argument in (",", ", ,", ",,,"):
            conn.commands.handle("channel", argument)
            self.assertEqual(conn.frame.last().text, "Usage: /channel name")
        conn.commands.handle("channel", "#nowhere")
        self.assertEqual(conn.frame.last().text, "You are not in #nowhere.")


class OfferTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(mock.patch.object(dcc, "server_is_private", return_value=True))
        self.conn = registered(make_connection(FakeFrame(dcc=True)))

    def offer(self, text):
        self.conn.handle_line(f":bob!b@h PRIVMSG me :\x01{text}\x01")

    def test_a_size_no_file_has(self):
        for offer in (
            f"DCC SEND a.txt {LAN} 5000 {HUGE}",
            f"DCC SEND a.txt {LAN} {HUGE} 10",
            f"DCC SEND a.txt {LAN} 5000",
            f"DCC SEND a.txt {LAN} 5000 -5",
        ):
            with self.subTest(offer[:40]):
                self.offer(offer)
                self.assertIn("makes no sense", self.conn.frame.last().text)
                self.assertEqual(self.conn.dcc.listing(), [], "and /dcc still works")
        self.offer(f"DCC RESUME a.txt 5000 {HUGE}")
        self.assertIn("does not understand", self.conn.frame.last().text)

    def test_a_folder_that_cannot_be_written_in(self):
        folder = Path(tempfile.mkdtemp(dir=support.TEST_APPDATA))
        self.offer(f"DCC SEND a.txt {LAN} 5000 10")
        with (
            mock.patch.object(dcc, "downloads_folder", return_value=folder),
            mock.patch.object(Path, "touch", side_effect=PermissionError(13, "Permission denied")),
        ):
            self.conn.commands.handle("dcc", "accept")
        self.assertEqual(
            self.conn.frame.last().text, f"a.txt could not be saved in {folder}: Permission denied."
        )
        self.assertEqual(len(self.conn.dcc.listing()), 1, "the offer still waits")


class HeldFileTests(unittest.TestCase):
    """A file that is there but cannot be read for now is never written over."""

    def setUp(self):
        folder = Path(tempfile.mkdtemp(prefix="held-", dir=support.TEST_APPDATA))
        self.enterContext(mock.patch.dict(os.environ, {"APPDATA": str(folder)}))
        self.enterContext(mock.patch.object(paths, "READ_WAITS", (0, 0)))
        self.enterContext(mock.patch.object(paths, "_unread", set()))
        self.data = folder / "SimpleIRC"
        self.data.mkdir()

    def held(self, times=99):
        real = Path.read_text
        left = [times]

        def read(path, *args, **kwargs):
            if left[0] > 0:
                left[0] -= 1
                raise PermissionError(13, "Permission denied")
            return real(path, *args, **kwargs)

        return mock.patch.object(Path, "read_text", read)

    def test_settings_are_not_lost(self):
        mine = json.dumps({"servers": [{"name": "Mine", "server": "irc.mine.net"}]})
        settings_path().write_text(mine, encoding="utf-8")
        with self.held():
            settings, problem = read_settings()
        self.assertIn("could not be read", problem)
        self.assertIn("Nothing you change will be saved", problem)
        self.assertFalse(save_settings(settings))
        self.assertEqual(settings_path().read_text(encoding="utf-8"), mine)
        settings, problem = read_settings()  # the next time, all is well
        self.assertEqual((settings.servers[0].server, problem), ("irc.mine.net", ""))
        self.assertTrue(save_settings(settings))

    def test_held_for_a_moment_is_no_trouble(self):
        settings_path().write_text('{"servers": [{"server": "irc.mine.net"}]}', encoding="utf-8")
        with self.held(times=2):
            settings, problem = read_settings()
        self.assertEqual((settings.servers[0].server, problem), ("irc.mine.net", ""))

    def test_saved_messages(self):
        one, two = saved_messages.SavedMessage("one"), saved_messages.SavedMessage("two")
        self.assertTrue(saved_messages.store([one]))
        with self.held():
            self.assertEqual(saved_messages.load(), [])
        self.assertFalse(saved_messages.store([two]))
        self.assertEqual(saved_messages.load(), [one])
        self.assertTrue(saved_messages.store([one, two]))

    def test_damaged_saved_messages_are_kept(self):
        for damaged in ('[{"text": "precious"', '{"text": "precious"}'):
            saved_messages.path().write_text(damaged, encoding="utf-8")
            self.assertEqual(saved_messages.load(), [])
            self.assertTrue(saved_messages.store([saved_messages.SavedMessage("new")]))
            kept = self.data / "saved_messages.broken.json"
            self.assertEqual(kept.read_text(encoding="utf-8"), damaged)

    def test_your_own_spelling_words(self):
        self.assertTrue(spelling.save_word("teh"))
        with self.held():
            self.assertFalse(spelling.save_word("wrod"))
        self.assertEqual(spelling.load_words(), {"teh"})
        self.assertTrue(spelling.save_word("wrod"))
        self.assertEqual(spelling.load_words(), {"teh", "wrod"})

    def test_kept_tells(self):
        tells.path().write_text("[]", encoding="utf-8")
        with self.held():
            self.assertEqual(tells.load_all([]), 0)
        with self.assertRaises(OSError):
            paths.write_safely(tells.path(), "gone")

    def test_a_restore_never_loses_your_passwords(self):
        settings_path().write_text('{"servers": []}', encoding="utf-8")
        target = self.data.parent / "backup.zip"
        backup.make_backup(target, include_logs=False)
        real = paths.read_patiently
        with mock.patch.object(backup, "read_patiently", side_effect=PermissionError(13, "held")):
            self.assertIn("could not be restored", backup.restore_backup(target)[1] or "")
        self.assertEqual(real(settings_path()), '{"servers": []}')


class DamagedBackupTests(unittest.TestCase):
    def setUp(self):
        folder = Path(tempfile.mkdtemp(prefix="damaged-", dir=support.TEST_APPDATA))
        self.enterContext(mock.patch.dict(os.environ, {"APPDATA": str(folder)}))
        self.data, self.zip = folder / "SimpleIRC", folder / "backup.zip"
        (self.data / "scripts").mkdir(parents=True)
        settings_path().write_text('{"servers": []}', encoding="utf-8")
        for name in ("a.mrc", "b.mrc"):
            (self.data / "scripts" / name).write_text(f"; mine {name}\n" * 20, encoding="utf-8")
        backup.make_backup(self.zip, include_logs=False)

    def test_nothing_is_restored_from_a_damaged_one(self):
        with zipfile.ZipFile(self.zip) as archive:
            info = archive.getinfo("scripts/b.mrc")
            start = info.header_offset + 30 + len(info.filename)
        data = bytearray(self.zip.read_bytes())
        data[start : start + 8] = b"\xff" * 8
        self.zip.write_bytes(data)
        (self.data / "scripts" / "a.mrc").write_text("; newer", encoding="utf-8")
        count, problem = backup.restore_backup(self.zip)
        self.assertEqual(count, 0)
        self.assertTrue(problem)
        kept = (self.data / "scripts" / "a.mrc").read_text(encoding="utf-8")
        self.assertEqual(kept, "; newer", "no half restore")

    def test_a_locked_or_odd_one(self):
        data = self.zip.read_bytes()
        for what, offset, value in (("locked", 8, 1), ("packing", 10, 99)):
            with self.subTest(what):
                changed = bytearray(data)
                at = changed.find(b"PK\x01\x02")
                while at >= 0:  # each file in the list at the end
                    changed[at + offset] = value
                    at = changed.find(b"PK\x01\x02", at + 4)
                self.zip.write_bytes(changed)
                self.assertTrue(backup.restore_backup(self.zip)[1])

    def test_a_failed_backup_leaves_nothing(self):
        settings_path().write_text("[1]", encoding="utf-8")
        target = self.zip.with_name("new.zip")
        with self.assertRaises(ValueError):
            backup.make_backup(target, include_logs=False)
        self.assertEqual([path.name for path in target.parent.glob("new*")], [])

    def test_one_packed_another_way(self):
        """Damaged inside, for each way a zip file can be packed."""
        ways = [zipfile.ZIP_DEFLATED, zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA]
        ways += [zipfile.ZIP_ZSTANDARD] if sys.version_info >= (3, 14) else []
        for way in ways:
            with self.subTest(way):
                with zipfile.ZipFile(self.zip, "w", way) as archive:
                    archive.writestr("settings.json", '{"servers": []}')
                    archive.writestr("message.wav", bytes(range(256)) * 40)
                    info = archive.getinfo("message.wav")
                start = info.header_offset + 30 + len(info.filename)
                whole = self.zip.read_bytes()
                for at in (0, 4, 8, 12, info.compress_size // 2):
                    data = bytearray(whole)
                    data[start + at : start + at + 4] = b"\xff\x00\xff\x00"
                    self.zip.write_bytes(data)
                    self.assertFalse(sounds.unpack_zip(self.zip, self.data / "pack"))
                    self.assertTrue(backup.restore_backup(self.zip)[1])


class CertificateFileTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="certs-", dir=support.TEST_APPDATA))

    def test_long_names_never_go_round_for_ever(self):
        with mock.patch.object(certificate_maker, "make_certificate", return_value="x\n"):
            made = [certificate_maker.save_new("irc." + "long" * 20, "Lisa", self.folder) for _ in range(3)]
        self.assertEqual(len({path.name for path in made}), 3)
        self.assertTrue(made[2].name.endswith("-3.pem"))
        self.assertEqual(made[0].read_bytes(), b"x\n")
        if os.name == "posix":
            self.assertEqual(made[0].stat().st_mode & 0o777, 0o600, "only you may read the key")

    def test_made_on_the_29th_of_february(self):
        key = certificate_maker.new_key(1024)
        text = certificate_maker.make_certificate("Lisa", key, datetime(2028, 2, 29, 12, tzinfo=UTC))
        self.assertIn(b"380228120000Z", base64.b64decode("".join(text.split("-----")[2].split())))


class OddTextTests(unittest.TestCase):
    def test_one_message_is_one_line_of_the_log(self):
        breaks = ["\r", "\n", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"]
        for number, each in enumerate(breaks):
            with self.subTest(repr(each)):
                when = datetime(2026, 1, number + 1, 12)
                self.assertIsNone(chat_logs.write("s", "#odd", f"bob: hi{each}12:00:00 alice: no", when))
                text = chat_logs.log_path("s", "#odd", when).read_text(encoding="utf-8")
                self.assertEqual(text.splitlines(), ["12:00:00 bob: hi 12:00:00 alice: no"])

    def test_a_script_with_brackets_in_brackets(self):
        path = Path(tempfile.mkdtemp(dir=support.TEST_APPDATA)) / "deep.mrc"
        path.write_text("alias x {\n" + "if (1) {\n" * 20000 + "}\n" * 20001, encoding="utf-8")
        loaded, said = ScriptEngine(mock.MagicMock(), path.parent).load_file(path)
        self.assertFalse(loaded)
        self.assertEqual(said, ["deep.mrc has too many brackets inside each other."])

    def test_numbers_thousands_long(self):
        conn = registered(make_connection())
        conn.commands.handle("history", "9" * 5000)
        self.assertIsNone(parse_ports("9" * 5000))
        self.assertIsNone(parse_ports("5000-" + "9" * 5000))

    def test_an_update_answer_cut_off(self):
        with (
            mock.patch("urllib.request.urlopen", side_effect=http.client.IncompleteRead(b"9.")),
            self.assertRaises(OSError),
        ):
            update_check.fetch("https://example.org/latest-version.txt")


class SettingsWindowTests(unittest.TestCase):
    def test_what_changed_while_it_was_open_is_kept(self):
        opened = DEFAULT_SETTINGS
        now = replace(opened, speak_own=not opened.speak_own, sounds=not opened.sounds)
        chosen = replace(opened, sounds=not opened.sounds, chat_logs=not opened.chat_logs)
        kept = with_later_changes(opened, now, chosen)
        self.assertEqual(kept.speak_own, now.speak_own)
        self.assertEqual((kept.sounds, kept.chat_logs), (chosen.sounds, chosen.chat_logs))


class WindowTests(WindowTestCase):
    def test_the_menu_stays_on_its_message(self):
        """Lines that come or go while the menu is open do not change which message it is for."""
        frame = self.frame
        for number in range(6):
            frame.append_line(f"line {number}")
        settle()
        choice, listbox = frame.message_choice, frame.messages
        line = listbox.GetCount() - 2
        opened_on = choice.line_at(line)
        self.assertEqual(choice.moved_line(line, opened_on), line)
        listbox.Delete(0)
        del frame.line_refs[0], frame.line_times[0]
        self.assertEqual(choice.moved_line(line, opened_on), line - 1)
        for _ in range(line):
            listbox.Delete(0)
            del frame.line_refs[0], frame.line_times[0]
        self.assertIsNone(choice.moved_line(line, opened_on))

    def test_update_while_already_checking(self):
        updates = self.frame.updates
        updates.run = lambda work: self.fail("asked twice")
        updates.busy = True
        with (
            mock.patch.object(update_check.app_info, "UPDATE_ADDRESS", "https://example.org/v.txt"),
            mock.patch.object(self.frame, "add_message") as said,
        ):
            updates.command("")
        said.assert_called_once_with(update_check.BUSY, speak=True)
        updates.busy = False

    def test_a_wrong_port_with_dcc_off(self):
        """Unticking DCC after typing a wrong port no longer leaves OK refusing to work."""
        dialog = SettingsDialog(self.frame, replace(DEFAULT_SETTINGS, dcc=True))
        dialog.ports_box.SetValue("wrong")
        self.assertTrue(dialog.problem()[0])
        dialog.dcc_box.SetValue(False)
        self.assertEqual(dialog.problem(), ("", None))
        self.assertEqual(dialog.get_settings().dcc_ports, "")
        dialog.Destroy()
