# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Where the program keeps your files: the SimpleIRC folder inside AppData, or on
Linux (release 9.19) inside the .config folder in your home folder.

Your settings, sounds, scripts and the connection log all live there, not in
the program's own folder, so a new version keeps them.

Portable mode (release 2.10): an empty file called portable.txt beside
SimpleIRC.exe keeps everything in a SimpleIRC-data folder beside it instead,
for running from a USB stick. Only the built program looks for it. The portable
installer puts one there (release 9.77, installer-portable.iss); the usual one never does."""

import ctypes
import os
import shutil
import sys
import time
from pathlib import Path

PORTABLE_FILE = "portable.txt"
DOWNLOADS_ID = "{374DE290-123F-4565-9164-39C4925E467B}"  # Windows' own name for the folder
PORTABLE_FOLDER = "SimpleIRC-data"
READ_WAITS = (0.1, 0.3)  # seconds before trying again to read a file another program is holding

_unread: set[Path] = set()  # files that are there but could not be read: never written over


def system_name() -> str:
    """What to call the system this is running on, in what you hear (release 9.49.2)."""
    return {"darwin": "macOS", "linux": "Linux"}.get(sys.platform, "Windows")


def program_folder() -> Path | None:
    """The folder SimpleIRC.exe is in, or None when run from the source code."""
    if not getattr(sys, "frozen", False):
        return None
    folder = Path(sys.executable).parent
    if sys.platform == "darwin" and folder.parent.name == "Contents":
        return folder.parents[2]  # alongside the .app
    return folder


def portable_folder() -> Path | None:
    """The SimpleIRC-data folder beside SimpleIRC.exe, if portable.txt is there."""
    folder = program_folder()
    if folder is not None and (folder / PORTABLE_FILE).is_file():
        return folder / PORTABLE_FOLDER
    return None


def data_folder() -> Path:
    """The SimpleIRC folder. Worked out each time, so tests can point APPDATA elsewhere."""
    portable = portable_folder()
    if portable is not None:
        return portable
    base = os.environ.get("APPDATA")  # also used by the test suite
    if base:
        return Path(base) / "SimpleIRC"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "SimpleIRC"
    if sys.platform == "linux":
        return linux_config_folder() / "SimpleIRC"
    return Path.home() / "SimpleIRC"


def keep_to_yourself() -> None:
    """On macOS and Linux, let nobody else who uses the computer into the SimpleIRC
    folder: it has your settings, commands and chat logs (release 9.49.2). Windows does
    this already. A portable copy's folder is left as you made it."""
    if sys.platform == "win32" or portable_folder() is not None:
        return
    folder = data_folder()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        folder.chmod(0o700)
    except OSError:
        pass  # the program still works; a problem writing there is told when it matters


def your_downloads() -> Path:
    """Your Downloads folder, where the system says it is (release 9.49.3): it can be moved
    to another drive, and on Linux its name is in your language. The usual one, Downloads
    in your home folder, if the system does not say, or says it is on another computer."""
    home = Path(os.environ.get("USERPROFILE") or Path.home())
    try:
        told = {"win32": windows_downloads, "linux": linux_downloads}[sys.platform]()
    except (KeyError, OSError, ValueError):
        told = ""
    if told and Path(told).is_absolute() and not on_another_computer(told) and Path(told) != home:
        return Path(told)
    return home / "Downloads"


def windows_downloads() -> str:
    """What Windows has for Downloads, such as D:\\Downloads."""
    import winreg

    with winreg.OpenKey(  # pyright: ignore[reportAttributeAccessIssue]
        winreg.HKEY_CURRENT_USER,  # pyright: ignore[reportAttributeAccessIssue]
        "Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\User Shell Folders",
    ) as key:
        told = winreg.QueryValueEx(key, DOWNLOADS_ID)[0]  # pyright: ignore[reportAttributeAccessIssue]
    return os.path.expandvars(told) if isinstance(told, str) else ""


def linux_downloads() -> str:
    """What the desktop has for Downloads, in the file user-dirs.dirs. The line is
    XDG_DOWNLOAD_DIR="$HOME/Downloads", or has a full path."""
    base = linux_config_folder() / "user-dirs.dirs"
    for line in base.read_text(encoding="utf-8").splitlines():
        name, _, value = line.strip().partition("=")
        if name == "XDG_DOWNLOAD_DIR":
            value = value.strip().strip('"')
            return str(Path.home()) + value[5:] if value.startswith("$HOME/") else value
    return ""


# Names Windows keeps for devices, even with an ending or a space before it: CON.txt and
# "CON .txt" are still CON. One list for received files and chat logs (release 9.66).
DEVICE_NAMES = frozenset(
    ["CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"]
    + [f"{name}{n}" for name in ("COM", "LPT") for n in [*range(10), "\u00b9", "\u00b2", "\u00b3"]]
)


def is_device_name(name: str) -> bool:
    """Whether Windows would take a file called name for a device, such as CON or COM1.txt."""
    return name.split(".")[0].rstrip(" ").upper() in DEVICE_NAMES


def cut_to_bytes(name: str, most: int) -> str:
    """The start of name that fits in this many bytes (release 9.49.4). Linux and macOS count
    a file name's length that way, 255 at most: a Chinese letter is 3 bytes, an emoji 4."""
    return name.encode("utf-8", "replace")[:most].decode("utf-8", "ignore")


def linux_config_folder() -> Path:
    """Where Linux programs keep settings (release 9.19): XDG_CONFIG_HOME if it is
    set to a full path, otherwise the .config folder in your home folder."""
    base = os.environ.get("XDG_CONFIG_HOME", "")
    return Path(base) if base and Path(base).is_absolute() else Path.home() / ".config"


def on_another_computer(text: str) -> bool:
    """Whether a path is a folder or file on another computer, such as \\\\pc\\share. Even
    looking at one makes Windows offer that computer your sign-in. Windows takes either
    slash, in any mix, so both count (release 9.43.1)."""
    return text.strip().replace("/", "\\").startswith("\\\\")


def windows_tool(*parts: str) -> str:
    """The whole path of one of Windows' own programs, such as netsh.exe, in its system
    folder (release 9.43.1). By its name alone, Windows would first run a program of that
    name left beside SimpleIRC.exe."""
    folder = "C:\\Windows\\System32"
    if sys.platform == "win32":
        buffer = ctypes.create_unicode_buffer(260)
        if 0 < ctypes.windll.kernel32.GetSystemDirectoryW(buffer, len(buffer)) < len(buffer):
            folder = buffer.value
    return "\\".join((folder, *parts))


def read_patiently(path: Path, encoding: str = "utf-8", errors: str = "strict") -> str:
    """Read a file the program will later write over (release 9.47.1). Another program, such
    as a virus checker, can hold a file for a moment, so it is tried a few times. If it is
    there but cannot be read, write_safely leaves it alone until it has been read, as
    saving would otherwise put nearly nothing in place of everything you had.
    Raises OSError, or UnicodeDecodeError, as reading does."""
    for wait in (*READ_WAITS, None):
        try:
            text = path.read_text(encoding=encoding, errors=errors)
        except FileNotFoundError:
            _unread.discard(path)
            raise
        except OSError:
            if wait is None:
                _unread.add(path)
                raise
            time.sleep(wait)
        except UnicodeDecodeError:
            _unread.discard(path)  # it was read: it is damaged, which is another matter
            raise
        else:
            _unread.discard(path)
            return text
    raise AssertionError  # the last try always returns or raises


def keep_damaged(path: Path) -> Path | None:
    """Copy a damaged file to name.broken.json, so that saving cannot lose what is in it.
    The copy, or None if it could not be made."""
    broken = path.with_name(f"{path.stem}.broken{path.suffix}")
    try:
        shutil.copyfile(path, broken)
    except OSError:
        return None
    return broken


def write_safely(path: Path, text: str) -> None:
    """Write a whole file so that it is either all old or all new: the text goes
    to a temporary file first, which then takes the old file's place. If the
    program or computer stops halfway, the old file is still there, whole.
    Raises OSError if it could not be written, or is there but could not be read."""
    if path in _unread:
        raise PermissionError(f"{path.name} could not be read, so it was not written over")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".saving")
    with temporary.open("w", encoding="utf-8") as file:
        file.write(text)
        file.flush()
        os.fsync(file.fileno())  # on the disk itself before it takes the old one's place, for a power cut
    os.replace(temporary, path)
