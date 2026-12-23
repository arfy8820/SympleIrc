# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The update check (release 2.0): ui/update_check.py, /update and the Privacy tab,
with a pretend web address, so nothing is ever asked of the internet. Also the
installer script, installer.iss."""

import hashlib
import json
import runpy
import sys
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

import wx

import support

from simple_irc import app_info
from simple_irc.settings.settings_store import DEFAULT_SETTINGS
from simple_irc.ui import update_check
from simple_irc.ui.settings_dialog import SettingsDialog
from simple_irc.ui.update_check import is_newer, load_state, parse_version, save_state, state_file
from test_window import WindowTestCase, check_labels, settle

ADDRESS = "https://example.org/simpleirc-version.txt"
NOON = datetime(2026, 12, 6, 12, 0)
HERE = Path(__file__).resolve().parent.parent


class VersionTests(unittest.TestCase):
    def test_reading_a_version(self):
        self.assertEqual(parse_version("2.1\n"), (2, 1))
        self.assertEqual(parse_version(" 10.0.3 "), (10, 0, 3))
        for wrong in ("", "v2.1", "2.1 beta", "<html>", "2..1", "1.2.3.4.5", "99999"):
            self.assertIsNone(parse_version(wrong), wrong)

    def test_newer(self):
        self.assertTrue(is_newer((2, 1), (2, 0)))
        self.assertTrue(is_newer((2, 0, 1), (2, 0)))
        self.assertTrue(is_newer((10,), (9, 9)))
        self.assertFalse(is_newer((2, 0, 0), (2, 0)), "the same")
        self.assertFalse(is_newer((1, 11), (2, 0)))

    def test_only_https(self):
        with self.assertRaises(ValueError):
            update_check.fetch("http://example.org/version.txt")


def releases(*tags, **changes):
    """GitHub's list of releases, as it answers: each a pre-release with one of these tags."""
    return json.dumps(
        [{"tag_name": tag, "prerelease": True, "draft": False, "body": "Notes", **changes} for tag in tags]
    ).encode()


class NewestDevelopmentTests(unittest.TestCase):
    """Release 9.41.3: each development version is its own pre-release."""

    def test_the_newest_counts(self):
        newest = update_check.newest_development
        self.assertEqual(newest(releases("v9.41.9", "v9.41.10", "v9.40.1")), (9, 41, 10))
        self.assertEqual(newest(releases("development", "9.50", "v9.41.3", "vnext")), (9, 41, 3))

    def test_others_do_not(self):
        newest = update_check.newest_development
        self.assertIsNone(newest(releases("v9.41", prerelease=False)), "a stable version")
        self.assertIsNone(newest(releases("v9.41.3", draft=True)), "not out yet")
        self.assertIsNone(newest(b"[]"))
        self.assertIsNone(newest(b'["v9.41.3", {}]'))

    def test_not_a_list(self):
        for wrong in (b"<html>", b'{"message": "Not Found"}', b""):
            with self.assertRaises(ValueError):
                update_check.newest_development(wrong)


class StateFileTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(tempfile.mkdtemp(dir=support.TEST_APPDATA)) / "update_check.txt"

    def test_kept_and_read(self):
        self.assertEqual(load_state(self.path), (None, ""), "no file yet")
        save_state(NOON, "2.1", self.path)
        self.assertEqual(load_state(self.path), (NOON, "2.1"))

    def test_nonsense_is_ignored(self):
        self.path.write_text("yesterday\nnot a version\n", encoding="utf-8")
        self.assertEqual(load_state(self.path), (None, ""))


class PretendAddressCase(WindowTestCase):
    """A window whose update check asks a pretend address."""

    def setUp(self):
        super().setUp()
        state_file().unlink(missing_ok=True)
        self.addCleanup(state_file().unlink, missing_ok=True)
        patcher = mock.patch.object(app_info, "UPDATE_ADDRESS", ADDRESS)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.answer = app_info.VERSION
        self.asked = []
        self.time = NOON
        updates = self.frame.updates
        updates.fetch = self.fetch
        updates.run = lambda work: work()
        updates.now = lambda: self.time

    def fetch(self, address):
        self.asked.append(address)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer

    def said(self):
        settle()
        return self.speaker.spoken[-1]


class UpdateCommandTests(PretendAddressCase):
    def test_no_address(self):
        with mock.patch.object(app_info, "UPDATE_ADDRESS", ""):
            self.frame.commands.handle("/update")
        self.assertIn(update_check.NO_ADDRESS, self.said())
        self.assertEqual(self.asked, [])

    def test_already_newest(self):
        self.frame.commands.handle("/update")
        self.assertEqual(self.asked, [ADDRESS])
        self.assertIn(f"You have the newest version, {app_info.VERSION}.", self.said())

    def test_a_new_version(self):
        self.answer = "99.1\n"
        with mock.patch.object(app_info, "UPDATE_PAGE", "https://example.org/simpleirc"):
            self.frame.commands.handle("/update")
        self.assertIn(
            f"Version 99.1 of Simple IRC Client is out; you have {app_info.VERSION}. "
            "It is at https://example.org/simpleirc.",
            self.said(),
        )
        self.assertEqual(load_state(), (NOON, "99.1"))

    def test_cannot_ask(self):
        self.answer = OSError("no internet")
        self.frame.commands.handle("/update")
        self.assertIn("Could not check for a new version: no internet.", self.said())
        self.answer = "<html>"
        self.frame.commands.handle("/update")
        self.assertIn("Could not check for a new version: no version number.", self.said())

    def test_off_never_asks_by_itself(self):
        self.frame.updates.look()
        self.assertEqual(self.asked, [], "the checkbox is off at first")


class StableAndDevelopmentTests(PretendAddressCase):
    """Release 9.40: development versions, only if you choose them."""

    def setUp(self):
        super().setUp()
        self.development: bytes | Exception = releases("v99.2.1")
        self.frame.updates.fetch_bytes = self.fetch_releases

    def fetch_releases(self, address, limit):
        self.assertEqual(address, app_info.DEVELOPMENT_ADDRESS)
        self.asked.append(address)
        if isinstance(self.development, Exception):
            raise self.development
        return self.development

    def choose(self, **changes):
        self.frame.settings = replace(self.frame.settings, **changes)

    def test_only_stable_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.development_updates)
        self.frame.commands.handle("/update")
        self.assertIn("You have the newest version", self.said())
        self.assertEqual(self.asked, [ADDRESS])

    def test_the_setting_looks_for_both(self):
        self.choose(development_updates=True)
        self.frame.commands.handle("/update")
        self.assertIn("Development version 99.2.1 of Simple IRC Client is out", self.said())
        self.assertIn("/releases/tag/v99.2.1.", self.said())
        self.assertEqual(self.asked, [ADDRESS, app_info.DEVELOPMENT_ADDRESS])

    def test_the_command_chooses_for_one_check(self):
        for word in ("development", "dev", " Development "):
            self.frame.commands.handle(f"/update {word}")
            self.assertIn("Development version 99.2.1", self.said())
        self.assertFalse(self.frame.settings.development_updates, "not changed")
        self.choose(development_updates=True)
        self.asked.clear()
        self.frame.commands.handle("/update stable")
        self.assertIn("You have the newest version", self.said())
        self.assertEqual(self.asked, [ADDRESS])

    def test_another_word_asks_nothing(self):
        self.frame.commands.handle("/update banana")
        self.assertIn(update_check.USAGE, self.said())
        self.assertEqual(self.asked, [])

    def test_a_newer_stable_version_wins(self):
        for stable in ("99.3", "99.2.1"):
            self.answer = stable
            self.frame.commands.handle("/update development")
            self.assertTrue(self.said().startswith(f"Version {stable} of Simple IRC Client is out"))

    def test_no_development_version_still_checks_stable(self):
        self.answer = "99.1"
        for problem, words in (
            (releases(), update_check.NO_DEVELOPMENT),
            (OSError("no internet"), "Could not check for a development version: no internet."),
            (b"<html>", "Could not check for a development version: the answer made no sense."),
        ):
            self.development = problem
            self.frame.commands.handle("/update development")
            self.assertIn("Version 99.1 of Simple IRC Client is out", self.said())
            self.assertIn(words, self.speaker.spoken[-2])

    def test_the_daily_check_follows_the_setting(self):
        self.choose(check_updates=True, development_updates=True)
        self.development = OSError("no internet")
        before = len(self.speaker.spoken)
        self.frame.updates.look()
        settle()
        self.assertEqual(self.speaker.spoken[before:], [], "quiet when there is nothing to say")
        self.development = releases("v99.2.1")
        self.time = NOON + timedelta(days=1)
        self.frame.updates.look()
        self.assertIn("Development version 99.2.1", self.said())
        self.choose(development_updates=False)
        self.asked.clear()
        self.time = NOON + timedelta(days=2)
        self.frame.updates.look()
        self.assertEqual(self.asked, [ADDRESS])

    def test_going_back_to_stable_says_yours_is_newer(self):
        self.answer = "1.0"
        self.frame.commands.handle("/update stable")
        self.assertIn("which is newer than the newest one out, 1.0.", self.said())

    def test_it_is_downloaded_from_the_development_release(self):
        self.choose(offer_download=True)
        with (
            mock.patch.object(update_check, "CAN_INSTALL", True),
            mock.patch.object(self.frame.updates, "offer") as offer,
        ):
            self.frame.commands.handle("/update development")
            settle()
        offer.assert_called_once_with(f"{app_info.DEVELOPMENT_FILES}99.2.1/latest-version.txt", "99.2.1")


class DailyCheckTests(WindowTestCase):
    settings_changes = {"check_updates": True}

    def setUp(self):
        super().setUp()
        state_file().unlink(missing_ok=True)
        self.addCleanup(state_file().unlink, missing_ok=True)
        patcher = mock.patch.object(app_info, "UPDATE_ADDRESS", ADDRESS)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.answer = "99.1"
        self.asked = 0
        self.time = NOON
        updates = self.frame.updates
        updates.fetch = self.fetch
        updates.run = lambda work: work()
        updates.now = lambda: self.time

    def fetch(self, address):
        self.asked += 1
        return self.answer

    def lines(self):
        settle()
        return [line for line in self.speaker.spoken if "is out" in line]

    def test_once_a_day_and_once_each_version(self):
        self.frame.updates.look()
        self.assertEqual(self.asked, 1)
        self.assertEqual(len(self.lines()), 1)
        self.time = NOON + timedelta(hours=5)
        self.frame.updates.look()
        self.assertEqual(self.asked, 1, "not again the same day")
        self.time = NOON + timedelta(days=1)
        self.frame.updates.look()
        self.assertEqual(self.asked, 2)
        self.assertEqual(len(self.lines()), 1, "the same new version is said only once")
        self.answer = "99.13"
        self.time = NOON + timedelta(days=2)
        self.frame.updates.look()
        self.assertEqual(len(self.lines()), 2, "a newer one is said")

    def test_quiet_when_it_cannot_ask(self):
        self.answer = "nonsense"
        self.frame.updates.look()
        self.assertEqual(self.lines(), [])
        self.assertFalse(any("Could not" in line for line in self.speaker.spoken))
        self.answer = "99.1"
        self.time = NOON + timedelta(hours=1)
        self.frame.updates.look()
        self.assertEqual(self.lines(), [], "an answer it could not read still counts as asking that day")


class PrivacyTabTests(unittest.TestCase):
    def open(self, settings):
        dialog = SettingsDialog(None, settings)  # pyright: ignore[reportArgumentType]
        self.addCleanup(dialog.Destroy)
        return dialog

    def test_hidden_without_an_address(self):
        with mock.patch.object(app_info, "UPDATE_ADDRESS", ""):
            dialog = self.open(replace(DEFAULT_SETTINGS, check_updates=True))
        self.assertIsNone(dialog.updates_box)
        self.assertTrue(dialog.get_settings().check_updates, "kept, not reset")

    def test_shown_with_an_address(self):
        with mock.patch.object(app_info, "UPDATE_ADDRESS", ADDRESS):
            dialog = self.open(DEFAULT_SETTINGS)
        box = dialog.updates_box
        assert box is not None
        self.assertFalse(box.GetValue(), "off at first")
        self.assertEqual(box.GetLabel(), "Tell me when a &new version is out (asks once a day)")
        check_labels(self, dialog)
        box.SetValue(True)
        self.assertTrue(dialog.get_settings().check_updates)
        development = dialog.development_box
        assert development is not None
        self.assertFalse(development.GetValue(), "off at first")
        development.SetValue(True)
        self.assertTrue(dialog.get_settings().development_updates)


class GitHubAddressTests(unittest.TestCase):
    """Release 3.1: the update check asks the newest GitHub release."""

    def test_the_address_is_the_newest_release(self):
        self.assertTrue(app_info.UPDATE_ADDRESS.startswith("https://github.com/"))
        self.assertTrue(app_info.UPDATE_ADDRESS.endswith("/releases/latest/download/latest-version.txt"))
        self.assertTrue(app_info.UPDATE_PAGE.startswith("https://github.com/"))
        self.assertIn(app_info.UPDATE_PAGE, update_check.describe_new("9.9"))

    def test_the_build_writes_the_version_file(self):
        import build_exe

        folder = Path(tempfile.mkdtemp(dir=support.TEST_APPDATA))
        path = build_exe.write_latest_version(folder)
        self.assertEqual(path.name, "latest-version.txt")
        text = path.read_text(encoding="utf-8")
        self.assertEqual(parse_version(text), parse_version(app_info.VERSION))
        self.assertLessEqual(len(text.encode()), update_check.MAX_ANSWER)


class InstallerScriptTests(unittest.TestCase):
    def setUp(self):
        self.script = (HERE / "installer.iss").read_text(encoding="utf-8")

    def test_every_document_is_installed(self):
        import build_exe

        for name in (*build_exe.DOCUMENTS, "SimpleIRC.exe"):
            self.assertIn(f'Source: "{{#SourceDir}}\\{name}"', self.script, name)
        self.assertIn('Source: "{#SourceDir}\\licenses\\*"', self.script)

    def test_the_publisher_and_the_id_windows_knows_it_by(self):
        lines = self.script.splitlines()
        self.assertIn("AppPublisher=SympleIRC", lines)
        # A different AppId would install beside the old version, not over it (release 9.75).
        self.assertIn("AppId={{6F3C1E52-8B0A-4D7E-9C41-2A5B7E9D0F13}", lines)

    def test_settings_are_kept_unless_you_say(self):
        self.assertIn("MB_YESNO or MB_DEFBUTTON2", self.script, "No is the answer at first")
        self.assertIn("not UninstallSilent", self.script)
        self.assertIn("{userappdata}\\SimpleIRC", self.script)

    def test_desktop_shortcut_only_if_ticked(self):
        self.assertIn(
            'Name: "desktopicon"; Description: "Put a shortcut on the &desktop"; Flags: unchecked',
            self.script,
        )


class PortableInstallerScriptTests(unittest.TestCase):
    """Release 9.77: the portable installer, installer-portable.iss."""

    def setUp(self):
        self.script = (HERE / "installer-portable.iss").read_text(encoding="utf-8")
        self.lines = self.script.splitlines()

    def test_it_puts_in_what_the_usual_installer_does(self):
        def files(script):
            return {line.split(";")[0] for line in script.splitlines() if line.startswith("Source: ")}

        usual = files((HERE / "installer.iss").read_text(encoding="utf-8"))
        self.assertEqual(files(self.script) - usual, {'Source: "tools\\portable\\portable.txt"'})
        self.assertEqual(usual - files(self.script), set())

    def test_the_file_that_makes_it_portable(self):
        from simple_irc.settings.paths import PORTABLE_FILE

        self.assertTrue((HERE / "tools" / "portable" / PORTABLE_FILE).is_file())

    def test_windows_is_told_nothing_about_it(self):
        self.assertIn("Uninstallable=no", self.lines)
        self.assertIn("PrivilegesRequired=lowest", self.lines)
        for part in ("[Icons]", "[Registry]", "6F3C1E52-8B0A-4D7E-9C41-2A5B7E9D0F13"):
            self.assertNotIn(part, self.script)

    def test_both_installers_are_built(self):
        import build_exe

        with tempfile.TemporaryDirectory() as folder:
            release = Path(folder) / "release"
            made = [
                Path(folder) / f"SimpleIRC-{app_info.VERSION}-{end}.exe"
                for end in ("setup", "portable-setup")
            ]
            for path in made:
                path.write_bytes(b"")
            with (
                mock.patch.object(build_exe, "inno_setup", return_value=Path("ISCC.exe")),
                mock.patch.object(build_exe.subprocess, "run") as run,
            ):
                self.assertEqual(build_exe.make_installers(release), made)
            scripts = [Path(call.args[0][-1]).name for call in run.call_args_list]
            self.assertEqual(scripts, ["installer.iss", "installer-portable.iss"])


if __name__ == "__main__":
    unittest.main()


class OfferDownloadTests(PretendAddressCase):
    """Release 9.37: /update offers to download the installer, if you chose it."""

    INSTALLER = b"pretend installer"

    def setUp(self):
        super().setUp()
        self.answer = "99.1"
        self.folder = Path(tempfile.mkdtemp())
        self.files = {
            "SimpleIRC-99.1-checksums.txt": (
                f"{'0' * 64}  SimpleIRC-99.1.zip\n"
                f"{hashlib.sha256(self.INSTALLER).hexdigest().upper()}  SimpleIRC-99.1-setup.exe\n"
            ).encode(),
            "SimpleIRC-99.1-setup.exe": self.INSTALLER,
        }
        self.frame.updates.fetch_bytes = self.fetch_file
        for patcher in (
            mock.patch.object(update_check, "CAN_INSTALL", True),
            mock.patch.object(update_check.sys, "platform", "win32"),
            mock.patch.object(update_check, "installer_folder", return_value=self.folder),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.frame.settings = replace(self.frame.settings, offer_download=True)
        self.started = []
        self.process = mock.Mock()
        self.process.poll.return_value = None  # still running
        self.begun = True

        def start(path):
            self.started.append(path)
            return self.process

        self.frame.updates.start_installer = start
        self.frame.updates.begun = lambda: self.begun
        patcher = mock.patch.object(self.frame.alerts, "quit")
        self.quit = patcher.start()
        self.addCleanup(patcher.stop)

    def fetch_file(self, address, limit):
        self.asked.append(address)
        return self.files[address.rsplit("/", 1)[1]]

    def test_off_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.offer_download)
        self.frame.settings = replace(self.frame.settings, offer_download=False)
        self.frame.commands.handle("/update")
        settle()
        self.assertNotIn("MessageBox: Download the new version", self.shown)

    def test_yes_downloads_and_checks_it(self):
        self.frame.commands.handle("/update")
        settle()
        self.assertIn("MessageBox: Download the new version", self.shown)
        base = ADDRESS.rsplit("/", 1)[0]
        self.assertEqual(
            self.asked[1:], [f"{base}/SimpleIRC-99.1-checksums.txt", f"{base}/SimpleIRC-99.1-setup.exe"]
        )
        self.assertEqual((self.folder / "SimpleIRC-99.1-setup.exe").read_bytes(), self.INSTALLER)
        self.assertIn("MessageBox: Update now", self.shown)
        self.assertEqual(self.started, [self.folder / "SimpleIRC-99.1-setup.exe"])
        self.frame.updates.watch_installer()
        self.quit.assert_called_once_with(asked=True)

    def test_stays_open_until_windows_allows_it(self):
        self.begun = False
        self.frame.commands.handle("/update")
        settle()
        self.frame.updates.watch_installer()
        self.quit.assert_not_called()
        self.frame.commands.handle("/update")
        self.assertIn(update_check.WAITING, self.said())
        self.assertEqual(len(self.started), 1, "never two at once")
        self.begun = True
        self.frame.updates.watch_installer()
        self.quit.assert_called_once_with(asked=True)

    def test_not_allowed_stays_open_and_can_be_tried_again(self):
        self.begun = False
        self.frame.commands.handle("/update")
        settle()
        self.process.poll.return_value = 1
        self.frame.updates.watch_installer()
        self.quit.assert_not_called()
        self.assertIn("Not updated: the update was not allowed", self.said())
        self.assertFalse(self.frame.updates.install_timer.IsRunning())
        self.frame.commands.handle("/update")
        settle()
        self.assertEqual(len(self.started), 2)

    def test_asks_about_words_not_sent_before_starting(self):
        self.frame.settings = replace(self.frame.settings, ask_close=True)
        self.frame.input_box.SetValue("half a message")
        for last, started in ((wx.NO, 0), (wx.YES, 1)):
            captions = []

            def box(message, caption="", *rest, _last=last, _captions=captions, **named):
                _captions.append(caption)
                return _last if caption == "Close Simple IRC" else wx.YES

            with mock.patch("wx.MessageBox", side_effect=box):
                self.frame.updates.download(ADDRESS, "99.1", self.folder)
                settle()
            self.assertEqual(captions, ["Update now", "Close Simple IRC"])
            self.assertEqual(len(self.started), started)
        self.assertEqual(self.frame.input_box.GetValue(), "half a message")

    def test_not_installed_keeps_the_file(self):
        answers = iter([wx.YES, wx.NO])
        with mock.patch("wx.MessageBox", side_effect=lambda *a, **k: next(answers)):
            self.frame.commands.handle("/update")
            settle()
        self.assertEqual(self.started, [])
        self.quit.assert_not_called()
        self.assertTrue(self.said().startswith("Not updated. The installer is"))
        self.assertTrue((self.folder / "SimpleIRC-99.1-setup.exe").is_file())

    def test_a_changed_file_is_never_started(self):
        self.frame.updates.download(ADDRESS, "99.1", self.folder)
        (self.folder / "SimpleIRC-99.1-setup.exe").write_bytes(b"swapped")
        settle()
        self.assertEqual(self.started, [])
        self.quit.assert_not_called()
        self.assertIn("changed since it was downloaded, so it was not run", self.said())

    def test_a_portable_copy_is_only_downloaded(self):
        """Release 9.77: and it is the portable installer, as the usual one makes another copy."""
        name = "SimpleIRC-99.1-portable-setup.exe"
        checksum = hashlib.sha256(self.INSTALLER).hexdigest().upper()
        self.files["SimpleIRC-99.1-checksums.txt"] += f"{checksum}  {name}\n".encode()
        self.files[name] = self.INSTALLER
        with (
            mock.patch.object(update_check, "is_portable", return_value=True),
            mock.patch.object(update_check, "program_folder", return_value=Path("stick")),
        ):
            self.frame.commands.handle("/update")
            settle()
        self.assertTrue((self.folder / name).is_file())
        self.assertFalse((self.folder / "SimpleIRC-99.1-setup.exe").exists())
        self.assertIn("run it, and choose the folder stick.", self.said())
        self.assertNotIn("MessageBox: Update now", self.shown)
        self.assertEqual(self.started, [])

    def test_runs_quietly_and_starts_again(self):
        with mock.patch.object(update_check.subprocess, "Popen") as popen:
            update_check.start_installer(Path("setup.exe"))
        self.assertEqual(popen.call_args.args, (["setup.exe", *update_check.UPDATE_SWITCHES],))
        self.assertEqual(popen.call_args.kwargs["env"]["PYINSTALLER_RESET_ENVIRONMENT"], "1")
        self.assertIn("/VERYSILENT", update_check.UPDATE_SWITCHES)
        self.assertIn("/startagain=1", update_check.UPDATE_SWITCHES)
        script = (Path(__file__).resolve().parent.parent / "installer.iss").read_text(encoding="utf-8")
        self.assertIn("Check: StartAgain", script)
        self.assertIn("{param:startagain|0}", script)
        self.assertIn(f"CreateMutex('{update_check.BEGUN_MUTEX}')", script)

    def test_a_wrong_checksum_is_not_kept(self):
        self.files["SimpleIRC-99.1-setup.exe"] = b"something else"
        self.frame.commands.handle("/update")
        settle()
        self.assertFalse((self.folder / "SimpleIRC-99.1-setup.exe").exists())
        self.assertIn("does not match its checksum", self.said())

    def test_mac_download_uses_its_architecture_and_does_not_run_windows_installer(self):
        with (
            mock.patch.object(update_check.sys, "platform", "darwin"),
            mock.patch.object(update_check.mac_update.platform, "machine", return_value="arm64"),
            mock.patch.object(
                update_check.mac_update, "installed_bundle", return_value=Path("SimpleIRC.app")
            ),
            mock.patch.object(update_check.mac_update, "start_update") as install,
        ):
            name = "SimpleIRC-99.1-macOS-arm64.zip"
            checksum = hashlib.sha256(self.INSTALLER).hexdigest().upper()
            self.files["SimpleIRC-99.1-checksums.txt"] = f"{checksum}  {name}\n".encode()
            self.files[name] = self.INSTALLER
            self.frame.commands.handle("/update")
            settle()
            self.assertEqual((self.folder / name).read_bytes(), self.INSTALLER)
            problem = update_check.data_folder() / "update-problem.txt"
            install.assert_called_once_with(self.folder / name, checksum, "99.1", problem)
            self.assertEqual(self.started, [])
            self.quit.assert_called_once_with(asked=True)
            self.assertFalse(self.frame.updates.install_timer.IsRunning())

    def test_linux_download_uses_its_architecture_and_runs_install_sh(self):
        # Release 9.56.
        with (
            mock.patch.object(update_check.sys, "platform", "linux"),
            mock.patch.object(update_check.linux_update.platform, "machine", return_value="aarch64"),
            mock.patch.object(update_check.linux_update, "installed_place", return_value=Path("simple-irc")),
            mock.patch.object(update_check.linux_update, "start_update") as install,
        ):
            name = "SimpleIRC-99.1-linux-aarch64.tar.gz"
            checksum = hashlib.sha256(self.INSTALLER).hexdigest().upper()
            self.files["SimpleIRC-99.1-checksums.txt"] = f"{checksum}  {name}\n".encode()
            self.files[name] = self.INSTALLER
            self.frame.commands.handle("/update")
            settle()
            self.assertEqual((self.folder / name).read_bytes(), self.INSTALLER)
            self.assertIn("MessageBox: Download the new version", self.shown)
            install.assert_called_once_with(self.folder / name, checksum, "99.1")
            self.assertEqual(self.started, [])
            self.quit.assert_called_once_with(asked=True)

    def test_linux_copy_not_installed_is_only_downloaded(self):
        with (
            mock.patch.object(update_check.sys, "platform", "linux"),
            mock.patch.object(update_check.linux_update.platform, "machine", return_value="x86_64"),
            mock.patch.object(update_check.linux_update, "installed_place", return_value=None),
            mock.patch.object(update_check.linux_update, "start_update") as install,
        ):
            name = "SimpleIRC-99.1-linux-x86_64.tar.gz"
            checksum = hashlib.sha256(self.INSTALLER).hexdigest().upper()
            self.files["SimpleIRC-99.1-checksums.txt"] = f"{checksum}  {name}\n".encode()
            self.files[name] = self.INSTALLER
            self.frame.commands.handle("/update")
            settle()
            self.assertTrue((self.folder / name).is_file())
            self.assertNotIn("MessageBox: Update now", self.shown)
            install.assert_not_called()
            self.quit.assert_not_called()

    def test_only_mac_copies_ask_arfys_page(self):
        for system, owner in (("win32", "liseo21"), ("linux", "liseo21"), ("darwin", "arfy8820")):
            with mock.patch.object(sys, "platform", system):
                info = runpy.run_path(app_info.__file__)
            page = f"https://github.com/{owner}/SympleIrc/releases/latest"
            self.assertEqual(info["UPDATE_PAGE"], page)
            self.assertEqual(info["UPDATE_ADDRESS"], f"{page}/download/latest-version.txt")
            site = f"https://github.com/{owner}/SympleIrc/releases"
            self.assertEqual(info["DEVELOPMENT_PAGE"], f"{site}/tag/v")
            self.assertEqual(info["DEVELOPMENT_FILES"], f"{site}/download/v")
            self.assertEqual(
                info["DEVELOPMENT_ADDRESS"],
                f"https://api.github.com/repos/{owner}/SympleIrc/releases?per_page=10",
            )

    def test_no_says_not_downloaded(self):
        with mock.patch("wx.MessageBox", return_value=wx.NO):
            self.frame.commands.handle("/update")
            settle()
        self.assertEqual(len(self.asked), 1, "only the version number was asked")
        self.assertIn("Not downloaded.", self.said())

    def test_the_daily_check_never_offers(self):
        self.frame.settings = replace(self.frame.settings, check_updates=True)
        self.frame.updates.look()
        settle()
        self.assertNotIn("MessageBox: Download the new version", self.shown)
