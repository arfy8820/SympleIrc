# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Telling you when a new version is out (release 2.0). In settings, on the
Privacy tab: "Tell me when a new version is out", off at first.

Once a day it asks one fixed web address, UPDATE_ADDRESS in app_info.py, for
the latest version number: a short text such as 2.1, and nothing else. If that
is newer than this copy, the messages say so, once for each new version. It
never downloads or runs anything by itself; UPDATE_PAGE, if there is one, is
only said, for you to open.

/update asks straight away, and always says what it found.

Release 9.37: with "When /update finds a new version, offer to download its
and install it" on the Privacy tab (off at first), /update on Windows then asks
whether to download it. Only if you say yes, it downloads the installer and
the release's checksums file from beside UPDATE_ADDRESS, checks the installer
matches its SHA-256 checksum, and saves it in your downloads folder. Then it
asks whether to update now: only if you say yes again, it checks the saved file
once more and runs the installer quietly (no screens; it replaces only what
changed, keeping your choices). Windows asks you to allow it, and the program
closes only once it is allowed (release 9.38); the installer starts it again
when it is done. A portable copy is only
downloaded: on Windows, the portable installer (release 9.77), for you to run. The daily
check never offers; only /update, which you typed.

Release 9.39, from arfy8820: the same on macOS, with the zip for this Mac's kind
of processor. mac_update.py puts the new app in place once this copy has closed.

Release 9.56: the same on Linux, with the .tar.gz for this computer's kind of
processor. linux_update.py runs its install.sh once this copy has closed, which
keeps your settings, and starts the program again. Only a copy installed with
install.sh is updated; one run from the unpacked folder is only downloaded.

Release 9.40: stable or development. Stable versions are the finished releases, and
the only ones looked for at first. With "Look for development versions too" on the
Privacy tab, DEVELOPMENT_ADDRESS is asked as well, and the newer of the two is the one
you hear about, so a finished release is never missed. /update stable and /update
development choose for one check only. Release 9.41.3: each development version is its
own GitHub pre-release, as GitHub never lets a published one be replaced, so
DEVELOPMENT_ADDRESS is GitHub's list of releases. Only the numbers in it are used:
where to download from is always worked out here.

Until UPDATE_ADDRESS is filled in, there is nothing to ask: the checkbox is not
shown, and /update says so. Only an https address is ever asked, the answer may
be at most MAX_ANSWER bytes, and nothing about you is sent beyond the program's
name and version, as any web request sends."""

from __future__ import annotations

import ctypes
import hashlib
import http.client
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import threading
import urllib.request
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import wx

from simple_irc import app_info
from simple_irc.network.tls import client_context
from simple_irc.settings.paths import data_folder, program_folder, write_safely
from simple_irc.ui import close_check, linux_update, mac_update

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

log = logging.getLogger(__name__)

STATE_FILE = "update_check.txt"  # when it last asked, and the newest version it told you about
CHECK_EVERY = timedelta(days=1)
FIRST_LOOK = 60  # seconds after the program starts
LOOK_EVERY = 60 * 60  # seconds between looks at whether a day has passed
TIMEOUT = 15  # seconds to wait for the answer
MAX_ANSWER = 200  # bytes
MAX_RELEASES = 2 * 1024 * 1024  # bytes: the list of releases, with their notes
MAX_SUMS = 4096  # bytes: the checksums file
MAX_INSTALLER = 300 * 1024 * 1024  # bytes
CAN_INSTALL = sys.platform in ("win32", "darwin", "linux")  # Linux since release 9.56
# Inno Setup: no screens or questions, close the program if it is still open, and
# start it again after (installer.iss, StartAgain).
UPDATE_SWITCHES = ("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS", "/startagain=1")
# The installer makes a mutex of this name once Windows has let it go on (installer.iss,
# InitializeSetup). Until then the program stays open (release 9.38).
BEGUN_MUTEX = "SimpleIRC-update-begun"
LOOK_FOR_BEGUN = 250  # milliseconds between looks

NO_ADDRESS = "This copy of the program has no address to check for a new version at."
CHECKING = "Checking for a new version."
USAGE = "Type /update, /update stable, or /update development."
NO_DEVELOPMENT = "There is no development version out at the moment."
PROBLEM = "update-problem.txt"  # why an update that ran after this program closed did not finish
PROBLEM_TOLD = "update-problem-told.txt"  # and once you have been told
LONGEST_PROBLEM = 300  # characters said
BUSY = "It is already checking or downloading. Try again in a moment."
WAITING = "The update is waiting for Windows to let it begin."
VERSION_PATTERN = re.compile(r"\d{1,4}(?:\.\d{1,4}){0,3}")


def parse_version(text: str) -> tuple[int, ...] | None:
    """2.1 becomes (2, 1); anything that is not just a version number is None."""
    text = text.strip()
    if not VERSION_PATTERN.fullmatch(text):
        return None
    return tuple(int(part) for part in text.split("."))


def newest_development(data: bytes) -> tuple[int, ...] | None:
    """The newest pre-release in GitHub's list of releases, such as (9, 41, 3) for the tag
    v9.41.3, or None if there is none. Raises ValueError if it is not such a list."""
    releases = json.loads(data.decode("utf-8", errors="replace"))
    if not isinstance(releases, list):
        raise ValueError("the answer is not a list of releases")
    newest = None
    for release in releases:
        if not isinstance(release, dict) or release.get("prerelease") is not True or release.get("draft"):
            continue
        tag = str(release.get("tag_name", ""))
        version = parse_version(tag[1:]) if tag.startswith("v") else None
        if version is not None and (newest is None or is_newer(version, newest)):
            newest = version
    return newest


def is_newer(latest: tuple[int, ...], current: tuple[int, ...]) -> bool:
    """Whether latest comes after current; 2.0 and 2.0.0 are the same."""
    size = max(len(latest), len(current))
    return latest + (0,) * (size - len(latest)) > current + (0,) * (size - len(current))


def fetch_bytes(address: str, limit: int) -> bytes:
    """What is at address, at most limit bytes. Raises ValueError or OSError if it
    cannot be had safely."""
    if not address.lower().startswith("https://"):
        raise ValueError("the address is not https")
    request = urllib.request.Request(address, headers={"User-Agent": f"SimpleIRC/{app_info.VERSION}"})
    try:
        return read_answer(request, limit)
    except http.client.HTTPException as error:  # cut off partway, or no web answer (release 9.47.1)
        raise OSError("the answer was cut off or made no sense") from error


def read_answer(request: urllib.request.Request, limit: int) -> bytes:
    with urllib.request.urlopen(request, timeout=TIMEOUT, context=client_context()) as answer:
        if not answer.geturl().lower().startswith("https://"):
            raise ValueError("the address sent it on to one that is not https")
        parts: list[bytes] = []
        size = 0
        while size <= limit:
            part = answer.read(1024 * 1024)
            if not part:
                break
            parts.append(part)
            size += len(part)
    if size > limit:
        raise ValueError("the answer is too long")
    return b"".join(parts)


def fetch(address: str) -> str:
    """The text at address. Raises ValueError or OSError if it cannot be had safely."""
    try:
        data = fetch_bytes(address, MAX_ANSWER)
    except ValueError as error:
        if str(error) == "the answer is too long":
            raise ValueError("the answer is too long to be a version number") from None
        raise
    return data.decode("utf-8", errors="replace")


def installer_name(version: str) -> str:
    if sys.platform == "darwin":
        return mac_update.archive_name(version)
    if sys.platform == "linux":
        return linux_update.archive_name(version)
    if is_portable():  # the usual installer would make a second copy, not update this one (release 9.77)
        return f"SimpleIRC-{version}-portable-setup.exe"
    return f"SimpleIRC-{version}-setup.exe"


def package_name() -> str:
    """What is downloaded, in words."""
    if sys.platform == "linux":
        return "Linux download"
    return "app archive" if sys.platform == "darwin" else "installer"


def can_update_here() -> bool:
    """Whether this copy can put a download in place itself, not only save it."""
    if is_portable():
        return False
    if sys.platform == "darwin":
        return mac_update.installed_bundle() is not None
    if sys.platform == "linux":
        return linux_update.installed_place() is not None
    return True


def checksum_for(sums: str, name: str) -> str:
    """The SHA-256 checksum the checksums file gives for name, in capitals, or ""."""
    for line in sums.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == name and re.fullmatch(r"[0-9A-Fa-f]{64}", parts[0]):
            return parts[0].upper()
    return ""


def start_installer(path: Path) -> subprocess.Popen[bytes]:
    """Run the installer quietly. It asks Windows itself to be allowed to change the
    computer, and ends if you say no. Raises OSError."""
    # The installer starts the new copy with what it was given here. This tells the new
    # copy to unpack its own files, not look for this one's, which are gone by then.
    environment = {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"}
    return subprocess.Popen([str(path), *UPDATE_SWITCHES], env=environment)


def update_begun() -> bool:
    """Whether the installer has been allowed, and has begun (release 9.38)."""
    if sys.platform != "win32":
        return False
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenMutexW.argtypes = (ctypes.c_uint32, ctypes.c_int, ctypes.c_wchar_p)
    kernel32.OpenMutexW.restype = ctypes.c_void_p
    kernel32.CloseHandle.argtypes = (ctypes.c_void_p,)
    handle = kernel32.OpenMutexW(0x00100000, False, BEGUN_MUTEX)  # SYNCHRONIZE
    if handle:
        kernel32.CloseHandle(handle)
        return True
    return ctypes.get_last_error() == 5  # it is there, but belongs to an administrator


def is_portable() -> bool:
    from simple_irc.settings.paths import portable_folder

    return portable_folder() is not None


def what_next() -> str:
    """What to do with the download, once it is saved."""
    if sys.platform == "win32" and is_portable():
        return f"To update, close Simple IRC Client, run it, and choose the folder {program_folder()}."
    return "You can update now, or run it later."


def installer_folder(chosen: str = "") -> Path:
    from simple_irc.network.dcc import downloads_folder

    return downloads_folder(chosen)


def take_problem() -> str:
    """Why the last update on Linux or a Mac did not finish, or "" (release 9.74). Said once:
    the file is renamed, so all of it can still be read."""
    folder = data_folder() if sys.platform == "darwin" else linux_update.installed_place()
    if folder is None or sys.platform == "win32":
        return ""
    try:
        text = (folder / PROBLEM).read_text(encoding="utf-8", errors="replace")
        told = (folder / PROBLEM).replace(folder / PROBLEM_TOLD)
    except OSError:
        return ""
    lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
    why = f" The reason: {lines[-1][:LONGEST_PROBLEM].rstrip('.')}." if lines else ""
    return (
        f"The last update did not finish. This is version {app_info.VERSION}.{why} "
        f"All of what it said is in {told}. /update tries again."
    )


def state_file() -> Path:
    return data_folder() / STATE_FILE


def load_state(path: Path | None = None) -> tuple[datetime | None, str]:
    """(when it last asked, the newest version it told you about)."""
    try:
        lines = (path or state_file()).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None, ""
    try:
        asked = datetime.fromisoformat(lines[0].strip()) if lines else None
    except ValueError:
        asked = None
    told = lines[1].strip() if len(lines) > 1 and parse_version(lines[1]) else ""
    return asked, told


def save_state(asked: datetime | None, told: str, path: Path | None = None) -> None:
    try:
        write_safely(path or state_file(), f"{asked.isoformat() if asked else ''}\n{told}\n")
    except OSError as error:
        log.warning("Could not save when the update check last asked: %s", error)


def describe_new(latest: str, development: bool = False) -> str:
    if development:
        return (
            f"Development version {latest} of Simple IRC Client is out; you have {app_info.VERSION}. "
            f"It is less tested than a stable version. It is at {app_info.DEVELOPMENT_PAGE}{latest}."
        )
    page = f" It is at {app_info.UPDATE_PAGE}." if app_info.UPDATE_PAGE else ""
    return f"Version {latest} of Simple IRC Client is out; you have {app_info.VERSION}.{page}"


class UpdateCheck:
    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame
        self.busy = False
        self.downloading = False  # after you said yes, until it is saved (release 9.73)
        self.lock = threading.Lock()
        self.fetch: Callable[[str], str] = fetch  # tests put in a pretend one
        self.fetch_bytes: Callable[[str, int], bytes] = fetch_bytes  # and here
        self.start_installer: Callable[[Path], subprocess.Popen[bytes]] = start_installer  # and here
        self.begun: Callable[[], bool] = update_begun  # and here
        self.installing: tuple[subprocess.Popen[bytes], Path, str] | None = None
        self.install_timer = wx.Timer(frame)
        frame.Bind(wx.EVT_TIMER, lambda event: self.watch_installer(), self.install_timer)
        self.run: Callable[[Callable[[], None]], None] = self.in_background  # tests run it straight away
        self.now: Callable[[], datetime] = datetime.now
        self.timer = wx.Timer(frame)
        frame.Bind(wx.EVT_TIMER, lambda event: self.look(), self.timer)
        self.timer.StartOnce(FIRST_LOOK * 1000)

    @staticmethod
    def in_background(work: Callable[[], None]) -> None:
        threading.Thread(target=work, name="simple-irc update check", daemon=True).start()

    def say_problem(self) -> None:
        """When the program starts: say why the last update did not finish."""
        problem = take_problem()
        if problem:
            self.frame.add_message(problem, speak=True)

    def look(self) -> None:
        """Now and then: ask, if it is switched on and a day has passed since it last asked."""
        self.timer.Start(LOOK_EVERY * 1000)
        if not self.frame.settings.check_updates or not app_info.UPDATE_ADDRESS:
            return
        asked, _ = load_state()
        now = self.now()
        if asked is None or asked > now or now - asked >= CHECK_EVERY:
            self.ask(by_hand=False, development=self.frame.settings.development_updates)

    def command(self, argument: str = "") -> None:
        """/update: ask now, even with the checkbox off, as you asked. With stable or
        development (or dev), that kind this once, whatever the Privacy tab says."""
        kind = argument.strip().lower()
        if kind not in ("", "stable", "development", "dev"):
            self.frame.add_message(USAGE, speak=True)
            return
        if not app_info.UPDATE_ADDRESS:
            self.frame.add_message(NO_ADDRESS, speak=True)
            return
        if self.installing is not None:
            self.frame.add_message(WAITING, speak=True)
            return
        if (
            self.busy or self.downloading
        ):  # release 9.47.1: such as the daily check, which says nothing itself
            self.frame.add_message(BUSY, speak=True)
            return
        self.frame.add_message(CHECKING, speak=True)
        development = self.frame.settings.development_updates if not kind else kind != "stable"
        self.ask(by_hand=True, development=development)

    def ask(self, by_hand: bool, development: bool) -> None:
        with self.lock:
            if self.busy:
                return
            self.busy = True
        address = app_info.UPDATE_ADDRESS
        newer = app_info.DEVELOPMENT_ADDRESS if development else ""
        self.run(lambda: self.answer(address, by_hand, newer))

    def find_development(self, address: str, by_hand: bool) -> tuple[int, ...] | None:
        """The development version out now, if any. Not finding one never stops the
        stable check."""
        problem = NO_DEVELOPMENT
        try:
            found = newest_development(self.fetch_bytes(address, MAX_RELEASES))
            if found is not None:
                return found
        except json.JSONDecodeError:
            problem = "Could not check for a development version: the answer made no sense."
        except (OSError, ValueError) as error:
            problem = f"Could not check for a development version: {error}."
        log.info("%s", problem)
        if by_hand:
            self.frame.add_message(problem, speak=True)
        return None

    def answer(self, address: str, by_hand: bool, development_address: str = "") -> None:
        """Runs in the background: asks, and says what it found. With development_address,
        the newer of the stable and the development version counts."""
        try:
            try:
                text = self.fetch(address)
            except (OSError, ValueError) as error:
                log.warning("Could not check for a new version: %s", error)
                if by_hand:
                    self.frame.add_message(f"Could not check for a new version: {error}.", speak=True)
                return
            _, told = load_state()
            save_state(self.now(), told)
            latest = parse_version(text)
            if latest is None:
                log.warning("The update address did not answer with a version number")
                if by_hand:
                    self.frame.add_message(
                        "Could not check for a new version: no version number.", speak=True
                    )
                return
            development = False
            if development_address:
                found = self.find_development(development_address, by_hand)
                if found is not None and is_newer(found, latest):
                    latest, development = found, True
            number = ".".join(str(part) for part in latest)
            if development:
                address = f"{app_info.DEVELOPMENT_FILES}{number}/latest-version.txt"
            current = parse_version(app_info.VERSION) or ()
            if is_newer(latest, current):
                if by_hand or number != told:
                    self.frame.add_message(describe_new(number, development), speak=True)
                    save_state(self.now(), number)
                if by_hand and CAN_INSTALL and self.frame.settings.offer_download:
                    wx.CallAfter(self.offer, address, number)
            elif by_hand and is_newer(current, latest):
                self.frame.add_message(
                    f"You have version {app_info.VERSION}, which is newer than the newest one out, {number}.",
                    speak=True,
                )
            elif by_hand:
                self.frame.add_message(f"You have the newest version, {app_info.VERSION}.", speak=True)
        finally:
            with self.lock:
                self.busy = False

    def offer(self, address: str, number: str) -> None:
        """After /update found a new version: ask whether to download it (release 9.37)."""
        if self.downloading or self.installing is not None:
            return  # yes was said to an earlier one
        answer = wx.MessageBox(
            f"Version {number} is out. Download its {package_name()} to your downloads folder now? "
            "You are asked again before it is installed.",
            "Download the new version",
            wx.YES_NO | wx.ICON_QUESTION,
            self.frame,
        )
        if answer != wx.YES:
            self.frame.add_message("Not downloaded.", speak=True)
            return
        if self.downloading:
            return
        self.downloading = True
        self.frame.add_message(f"Downloading version {number}.", speak=True)
        folder = installer_folder(self.frame.settings.dcc_folder)
        self.run(lambda: self.download(address, number, folder))

    def download(self, address: str, number: str, folder: Path) -> None:
        """Runs in the background: the installer, checked against its checksum, saved
        in folder. Never run."""
        try:
            self.download_now(address, number, folder)
        finally:
            self.downloading = False

    def download_now(self, address: str, number: str, folder: Path) -> None:
        base = address.rsplit("/", 1)[0] + "/"
        name = installer_name(number)
        try:
            sums = self.fetch_bytes(f"{base}SimpleIRC-{number}-checksums.txt", MAX_SUMS)
            wanted = checksum_for(sums.decode("ascii", errors="replace"), name)
            if not wanted:
                raise ValueError("the checksums file does not list the update for this platform")
            data = self.fetch_bytes(base + name, MAX_INSTALLER)
            if hashlib.sha256(data).hexdigest().upper() != wanted:
                raise ValueError("it does not match its checksum, so it was not kept")
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / name
            if not (target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest().upper() == wanted):
                partial = None
                try:
                    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as handle:
                        partial = Path(handle.name)
                        handle.write(data)
                    partial.replace(target)
                finally:
                    if partial is not None:
                        partial.unlink(missing_ok=True)
        except (OSError, ValueError) as error:
            log.warning("Could not download the new version: %s", error)
            self.frame.add_message(f"Could not download version {number}: {error}.", speak=True)
            return
        self.frame.add_message(
            f"Downloaded {name} to {folder}, and it matches its checksum. {what_next()}",
            speak=True,
        )
        if can_update_here():
            wx.CallAfter(self.offer_install, folder / name, wanted, number)

    def offer_install(self, path: Path, wanted: str, number: str) -> None:
        """After the download: ask whether to install it now (release 9.37)."""
        permission = " Windows asks you to allow it." if sys.platform == "win32" else ""
        answer = wx.MessageBox(
            f"Version {number} is downloaded and matches its checksum. Update now? "
            "Simple IRC Client closes, updates the files that changed, and starts again." + permission,
            "Update now",
            wx.YES_NO | wx.ICON_QUESTION,
            self.frame,
        )
        # Anything not sent yet is asked about first, before the installer starts (release 9.38).
        if answer != wx.YES or not close_check.ask(self.frame):
            self.frame.add_message(f"Not updated. The {package_name()} is {path}.", speak=True)
            return
        try:
            if hashlib.sha256(path.read_bytes()).hexdigest().upper() != wanted:
                raise ValueError("it changed since it was downloaded, so it was not run")
            if sys.platform == "darwin":
                mac_update.start_update(path, wanted, number, data_folder() / PROBLEM)
            elif sys.platform == "linux":  # release 9.56
                linux_update.start_update(path, wanted, number)
            else:
                self.installing = (self.start_installer(path), path, number)
        except (OSError, ValueError) as error:
            self.frame.add_message(f"Could not update: {error}.", speak=True)
            return
        if self.installing is None:  # macOS and Linux: the replacement waits for this copy to close
            self.say_updating(number)
            return
        self.install_timer.Start(LOOK_FOR_BEGUN)

    def say_updating(self, number: str) -> None:
        self.frame.add_message(
            f"Updating to version {number}. Simple IRC Client starts again when it is done."
        )
        self.frame.alerts.quit(asked=True)

    def watch_installer(self) -> None:
        """Close only once the installer has begun. If it ends first, such as when you
        say no to Windows, stay open and say so (release 9.38)."""
        if self.installing is None:
            self.install_timer.Stop()
            return
        process, path, number = self.installing
        if self.begun():
            self.install_timer.Stop()
            self.say_updating(number)
        elif process.poll() is not None:
            self.install_timer.Stop()
            self.installing = None
            self.frame.add_message(
                f"Not updated: the update was not allowed, or could not begin. The installer is {path}.",
                speak=True,
            )

    def stop(self) -> None:
        self.timer.Stop()
        self.install_timer.Stop()
