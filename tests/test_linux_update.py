# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.56: /update puts a Linux download in place (linux_update.py). The checks run
on every system; on Linux the real install.sh is run too, in a throwaway home folder."""

import hashlib
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401 (throwaway settings folder)

from simple_irc.ui import linux_update

HERE = Path(__file__).resolve().parent
INSTALL_SH = HERE.parent / "tools" / "linux-build" / "install.sh"
VERSION = "99.1"


def add(tar: tarfile.TarFile, name: str, text: str, mode: int = 0o644) -> None:
    data = text.encode()
    member = tarfile.TarInfo(name)
    member.size, member.mode = len(data), mode
    tar.addfile(member, io.BytesIO(data))


def make_archive(folder: Path, version: str = VERSION, notes_version: str = VERSION, extra: str = "") -> Path:
    """A pretend Linux download, laid out as build_linux.py packs it. Its program only
    writes a file saying it started."""
    release = linux_update.release_name(version)
    archive = folder / linux_update.archive_name(version)
    with tarfile.open(archive, "w:gz") as tar:
        add(tar, f"{release}/install.sh", INSTALL_SH.read_text(encoding="utf-8"), 0o755)
        program = '#!/bin/sh\necho "$0" > "$HOME/started.txt"\n'
        add(tar, f"{release}/SimpleIRC/SimpleIRC", program, 0o755)
        add(tar, f"{release}/RELEASE-NOTES.md", f"# Notes\n\n## NEW IN {notes_version}\n\n- New.\n")
        if extra:
            add(tar, extra, "sneaky")
    return archive


def checksum(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


class PlaceTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(self.folder, ignore_errors=True))

    def test_only_a_copy_install_sh_put_in_place(self):
        place = self.folder / "simple-irc"
        place.mkdir()
        (place / "SimpleIRC").write_text("")
        self.assertIsNone(
            linux_update.installed_place(str(place / "SimpleIRC"), frozen=True), "no install.sh"
        )
        (place / "install.sh").write_text("")
        self.assertEqual(linux_update.installed_place(str(place / "SimpleIRC"), frozen=True), place.resolve())
        self.assertIsNone(linux_update.installed_place(str(place / "SimpleIRC"), frozen=False), "from source")
        unpacked = self.folder / "SimpleIRC-9.55-linux-x86_64" / "SimpleIRC"
        unpacked.mkdir(parents=True)
        (unpacked / "SimpleIRC").write_text("")
        (unpacked.parent / "install.sh").write_text("")
        self.assertIsNone(linux_update.installed_place(str(unpacked / "SimpleIRC"), frozen=True))

    def test_the_name_matches_the_build(self):
        sys.path.insert(0, str(HERE.parent))
        self.addCleanup(sys.path.remove, str(HERE.parent))
        import build_linux

        with mock.patch.object(build_linux, "VERSION", VERSION):
            self.assertEqual(build_linux.archive_name("aarch64"), "SimpleIRC-99.1-linux-aarch64.tar.gz")
        with mock.patch.object(linux_update.platform, "machine", return_value="aarch64"):
            self.assertEqual(linux_update.archive_name(VERSION), "SimpleIRC-99.1-linux-aarch64.tar.gz")


class PrepareTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(self.folder, ignore_errors=True))
        self.place = self.folder / "data" / "simple-irc"
        self.place.mkdir(parents=True)

    def leftovers(self):
        return [path.name for path in self.place.parent.iterdir() if path.name != "simple-irc"]

    def test_starts_install_sh_after_this_copy_closes(self):
        archive = make_archive(self.folder)
        with mock.patch.object(linux_update.subprocess, "Popen") as popen:
            linux_update.start_update(archive, checksum(archive), VERSION, place=self.place)
        command = popen.call_args.args[0]
        self.assertEqual(command[:3], ["/bin/sh", "-c", linux_update.REPLACE])
        self.assertEqual(command[4:6], [str(os.getpid()), command[5]])
        self.assertEqual(command[6], str(self.place))
        release = Path(command[7])
        self.assertTrue((release / "install.sh").is_file())
        self.assertEqual(release.parent.parent, self.place.parent, "unpacked beside the program")
        self.assertTrue(popen.call_args.kwargs["start_new_session"])

    def test_a_changed_download_is_refused(self):
        archive = make_archive(self.folder)
        with (
            mock.patch.object(linux_update.subprocess, "Popen") as popen,
            self.assertRaises(OSError) as caught,
        ):
            linux_update.start_update(archive, "0" * 64, VERSION, place=self.place)
        popen.assert_not_called()
        self.assertIn("changed since it was checked", str(caught.exception))
        self.assertEqual(self.leftovers(), [], "nothing left behind")

    def test_the_wrong_version_is_refused(self):
        archive = make_archive(self.folder, notes_version="1.0")
        with (
            mock.patch.object(linux_update.subprocess, "Popen") as popen,
            self.assertRaises(OSError) as caught,
        ):
            linux_update.start_update(archive, checksum(archive), VERSION, place=self.place)
        popen.assert_not_called()
        self.assertIn("expected Simple IRC version", str(caught.exception))
        self.assertEqual(self.leftovers(), [])

    def test_nothing_may_be_unpacked_outside(self):
        archive = make_archive(self.folder, extra="../../escaped.txt")
        with mock.patch.object(linux_update.subprocess, "Popen") as popen, self.assertRaises(OSError):
            linux_update.start_update(archive, checksum(archive), VERSION, place=self.place)
        popen.assert_not_called()
        self.assertFalse(any(self.folder.rglob("escaped.txt")))
        self.assertEqual(self.leftovers(), [])

    def test_not_installed(self):
        with (
            mock.patch.object(linux_update, "installed_place", return_value=None),
            self.assertRaises(OSError),
        ):
            linux_update.start_update(self.folder / "x.tar.gz", "0" * 64, VERSION)


@unittest.skipUnless(sys.platform == "linux", "needs Linux, to run install.sh")
class RealInstallTests(unittest.TestCase):
    def test_install_sh_updates_keeps_portable_settings_and_starts_again(self):
        with tempfile.TemporaryDirectory() as home_folder:
            home = Path(home_folder)
            place = home / ".local" / "share" / "simple-irc"
            place.mkdir(parents=True)
            (place / "SimpleIRC").write_text("old")
            (place / "install.sh").write_text("old")
            (place / "portable.txt").write_text("")
            (place / "SimpleIRC-data").mkdir()
            (place / "SimpleIRC-data" / "settings.json").write_text("{}")
            archive = make_archive(home)
            with mock.patch.object(linux_update.subprocess, "Popen") as popen:
                linux_update.start_update(archive, checksum(archive), VERSION, place=place)
            command = popen.call_args.args[0]
            command[4] = "999999999"  # a process that is not running: this copy has closed
            environment = {"HOME": str(home), "PATH": os.environ.get("PATH", "/usr/bin:/bin")}
            subprocess.run(command, env=environment, timeout=60, check=True)
            self.assertEqual((home / "started.txt").read_text().strip(), str(place / "SimpleIRC"))
            self.assertIn("NEW IN 99.1", (place / "RELEASE-NOTES.md").read_text())
            self.assertEqual((place / "SimpleIRC-data" / "settings.json").read_text(), "{}")
            self.assertTrue((place / "portable.txt").is_file())
            self.assertFalse((place / "update-problem.txt").exists())
            self.assertEqual(
                sorted(path.name for path in place.parent.iterdir()), ["applications", "simple-irc"]
            )
            self.assertTrue((home / ".local" / "bin" / "simple-irc").is_symlink())

    def test_a_failed_install_still_starts_the_old_copy(self):
        with tempfile.TemporaryDirectory() as home_folder:
            home = Path(home_folder)
            place = home / ".local" / "share" / "simple-irc"
            place.mkdir(parents=True)
            (place / "SimpleIRC").write_text('#!/bin/sh\necho old > "$HOME/started.txt"\n')
            (place / "SimpleIRC").chmod(0o755)
            (place / "install.sh").write_text("")
            stage = home / ".local" / "share" / ".simple-irc-update-x"
            release = stage / "release"
            release.mkdir(parents=True)
            (release / "install.sh").write_text("echo broken >&2\nexit 1\n")
            environment = {"HOME": str(home), "PATH": os.environ.get("PATH", "/usr/bin:/bin")}
            command = [
                "/bin/sh",
                "-c",
                linux_update.REPLACE,
                "x",
                "999999999",
                str(stage),
                str(place),
                str(release),
            ]
            subprocess.run(command, env=environment, timeout=60, check=True)
            self.assertEqual((home / "started.txt").read_text().strip(), "old")
            self.assertIn("broken", (place / "update-problem.txt").read_text())
            self.assertFalse(stage.exists())


if __name__ == "__main__":
    unittest.main()
