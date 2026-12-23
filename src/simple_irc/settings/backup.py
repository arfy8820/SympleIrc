# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Backing up and restoring your settings (release 2.10).

A backup is one zip file of your settings, sounds, scripts, script variables,
spelling words and saved messages (release 3.14), and your chat logs if you want them too. Saved passwords
are locked to your Windows account, so they would not work anywhere else:
they are left out, and the backup's about.txt says so. So are commands sent
after connecting, and channel passwords, when they are locked too (release 3.3).

Restoring puts every file of a backup back in your SimpleIRC folder, over
the ones there. Files the backup does not have are left alone. A server that
is in both, with the same address, port, proxy, certificate choice and account,
keeps the password saved now.
Which scripts may send raw lines is never restored: each asks again. Nor is whether
scripts run at all, or whether they must ask first (release 9.68.1): this computer's own
choices are kept, so nobody else's backup can switch scripts on. Only
the files a backup can hold are taken from it, and never outside the folder,
so a zip made to harm cannot write anywhere else."""

from __future__ import annotations

import contextlib
import json
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

from simple_irc.protocol.irc_protocol import channels_text, irc_lower, parse_channel_keys
from simple_irc.settings import secret
from simple_irc.settings.chat_logs import LOGS
from simple_irc.settings.damaged_zip import DAMAGED_ZIP
from simple_irc.settings.paths import data_folder, is_device_name, read_patiently, write_safely

SETTINGS = "settings.json"
FILES = (SETTINGS, "script_vars.json", "spelling_words.txt", "saved_messages.json")  # kept as they are
FOLDERS = ("sounds", "scripts")
ABOUT = "about.txt"
ABOUT_TEXT = (
    "A backup of Simple IRC Client's settings.\n\n"
    "Restore it from the Servers tab of settings, or with /restore.\n"
    "Saved passwords are not in it, nor the commands sent after connecting\n"
    "(they can hold a NickServ password), nor channel passwords: type them\n"
    "again in each server's window after restoring.\n"
)
# Taken out of each server (release 9.1: the commands and channel keys even when not locked).
LOCKED = ("password", "password_locked", "connect_commands", "connect_commands_locked", "channels_locked")
# Whether scripts run, and whether they ask before a raw line: how each starts out.
SCRIPT_CHOICES = {"scripts": False, "scripts_ask_raw": True}
USUAL_PORT = "6697"  # for a server saved without one
MAX_FILES = 200000  # chat logs are a file for each channel and day (20000 before release 9.68.1)
MAX_BYTES = 1024 * 1024 * 1024  # 1 GB, unpacked
UNREADABLE = DAMAGED_ZIP


def without_passwords(text: str) -> str:
    """settings.json with every saved password taken out."""
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("not settings")
    servers = data.get("servers")
    for server in servers if isinstance(servers, list) else []:
        if isinstance(server, dict):
            for key in LOCKED:
                server.pop(key, None)
            if isinstance(server.get("channels"), str):  # the channels kept, their passwords not
                server["channels"] = channels_text(
                    [(name, "") for name, _key in parse_channel_keys(server["channels"])]
                )
    return json.dumps(data, indent=2)


def backup_files(include_logs: bool) -> list[tuple[Path, str]]:
    """Each file to back up, and its name in the zip."""
    folder = data_folder()
    found = [(folder / name, name) for name in FILES if (folder / name).is_file()]
    for name in (*FOLDERS, *((LOGS,) if include_logs else ())):
        top = folder / name
        if top.is_dir():
            found += [
                (path, path.relative_to(folder).as_posix())
                for path in sorted(top.rglob("*"))
                if path.is_file()
            ]
    return found


def left_out(include_logs: bool) -> int:
    """How many files a backup leaves out, as their names could not be restored: names with
    : or a backslash, or that Windows keeps for devices (release 9.68.1)."""
    return sum(1 for _, name in backup_files(include_logs) if not allowed(name))


def cannot_restore(files: list[tuple[Path, str]]) -> str:
    """Why a backup of these files could not be restored, or "" if it could: the same limits
    as check_backup, looked at before the backup is made (release 9.68.1)."""
    if len(files) <= MAX_FILES and sum(path.stat().st_size for path, _ in files) <= MAX_BYTES:
        return ""
    if any(name.startswith(LOGS + "/") for _, name in files):
        return "there are too many chat logs, or they are too big. Make it without the chat logs"
    return "there are too many sounds and scripts, or they are too big"


def has_logs() -> bool:
    logs = data_folder() / LOGS
    return logs.is_dir() and any(path.is_file() for path in logs.rglob("*"))


def make_backup(target: Path, include_logs: bool) -> int:
    """Write the backup. Returns how many files are in it. Raises OSError if it
    could not be written."""
    files = [(path, name) for path, name in backup_files(include_logs) if allowed(name)]
    if not any(name == SETTINGS for _, name in files):
        raise OSError("There are no saved settings to back up yet.")
    if problem := cannot_restore(files):
        raise OSError(problem)
    temporary = target.with_name(target.name + ".saving")
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(ABOUT, ABOUT_TEXT)
            for path, name in files:
                if name == SETTINGS:
                    archive.writestr(name, without_passwords(path.read_text(encoding="utf-8-sig")))
                else:
                    archive.write(path, name)
        temporary.replace(target)
    except BaseException:
        with contextlib.suppress(OSError):
            temporary.unlink(missing_ok=True)  # nothing half made is left (release 9.47.1)
        raise
    return len(files)


def allowed(name: str) -> bool:
    """Whether a backup may hold a file of this name."""
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name or name.endswith("/"):
        return False
    if any(is_device_name(part) for part in path.parts):
        return False  # logs/CON.txt would stop a restore partway on Windows (release 9.67)
    if name in FILES:
        return True
    return len(path.parts) > 1 and path.parts[0] in (*FOLDERS, LOGS)


def check_backup(source: Path) -> tuple[list[zipfile.ZipInfo], str | None]:
    """The files to restore from a backup, or what is wrong with it."""
    try:
        with zipfile.ZipFile(source) as archive:
            infos = [info for info in archive.infolist() if not info.is_dir() and info.filename != ABOUT]
    except UNREADABLE:
        return [], "That is not a backup this program can read."
    names = [info.filename for info in infos]
    if SETTINGS not in names:
        return [], "That zip file is not a backup of Simple IRC Client's settings."
    if len(infos) > MAX_FILES or sum(info.file_size for info in infos) > MAX_BYTES:
        return [], "That backup is too big to be one of this program's."
    if not all(allowed(name) for name in names):
        return [], "That backup holds files a backup never has, so nothing was restored."
    return infos, None


def same_server(one: dict[str, object], other: dict[str, object]) -> bool:
    """Whether two saved servers are the same one: the same id, and still the same
    address and account, so a password is never handed to a different server. Reached the
    same way too (release 9.43.1): a changed backup could name someone else's proxy and
    accept any certificate, and they would be sent the password."""

    def text(server: dict[str, object], key: str) -> str:
        return str(server.get(key) or "").strip().lower()

    def account(server: dict[str, object]) -> str:
        return text(server, "account") or text(server, "nick")

    return (
        bool(text(one, "id"))
        and text(one, "id") == text(other, "id")
        and text(one, "server") == text(other, "server")
        and account(one) == account(other)
        and (text(one, "port") or USUAL_PORT) == (text(other, "port") or USUAL_PORT)
        and text(one, "proxy") == text(other, "proxy")
        and bool(one.get("trust_own_certificate")) == bool(other.get("trust_own_certificate"))
    )


def script_count(infos: list[zipfile.ZipInfo]) -> int:
    """How many scripts a backup holds."""
    return sum(
        1 for info in infos if info.filename.startswith("scripts/") and info.filename.lower().endswith(".mrc")
    )


def restored_channels(server: dict[str, Any], saved: str, keyring: bool) -> None:
    """Channels locked with their passwords, and in the backup too: put back every channel of
    the backup, with the passwords saved now, and keep any other channel that has one
    (release 9.68.3; before, the backup's channels were left out without a word). If they
    cannot be unlocked, they are kept as they are, and the backup's names are used."""
    text = secret.unlock(saved)
    if text is None or "\0" in text:
        server["channels_locked"] = saved
        return
    names = server.get("channels")
    listed = parse_channel_keys(names) if isinstance(names, str) else []
    now = {irc_lower(name): (name, key) for name, key in parse_channel_keys(text) if key}
    channels = [(name, now.pop(irc_lower(name), ("", ""))[1]) for name, _key in listed]
    channels += now.values()
    server["channels"] = ", ".join(name for name, _key in channels)
    if any(key for _name, key in channels):
        locked = secret.lock(channels_text(channels), keyring)
        # If it cannot be locked again, the names are kept: a password is never saved in the open.
        if locked is not None:
            server["channels_locked"] = locked


def merged_settings(text: str, current: Path) -> str:
    """The backup's settings, each server keeping the password saved now, if it is
    in both with the same address and account. Which scripts may send raw lines
    is left out, and whether scripts run, and ask first, stays as it is here. Raises
    ValueError if the backup's settings cannot be read, and OSError if yours are there
    but cannot be: your passwords would be lost."""
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("not settings")
    try:
        now = json.loads(read_patiently(current, "utf-8-sig"))
    except (FileNotFoundError, ValueError):
        now = {}
    data.pop("scripts_raw_allowed", None)  # each script asks again
    for key, usual in SCRIPT_CHOICES.items():  # this computer's own, never the backup's
        own = now.get(key) if isinstance(now, dict) else None
        data[key] = own if isinstance(own, bool) else usual
    saved = [
        server
        for server in (now.get("servers", []) if isinstance(now, dict) else [])
        if isinstance(server, dict)
    ]
    servers = data.get("servers", [])
    for server in servers if isinstance(servers, list) else []:
        if not isinstance(server, dict):
            continue
        for key in LOCKED:
            server.pop(key, None)  # a backup never has them; one that does is not ours
        match = next((old for old in saved if same_server(server, old)), None)
        if match is not None:
            for key in LOCKED:
                if key in match:
                    server[key] = match[key]
            locked = server.pop("channels_locked", None)
            if isinstance(locked, str) and locked:
                restored_channels(server, locked, now.get("linux_keyring") is True)
    return json.dumps(data, indent=2)


def more_here(log: Path, data: bytes) -> bool:
    """Whether a chat log here has lines the backup's copy, data, does not. It is then left
    as it is, so a restore never loses messages (release 9.68.6)."""
    try:
        return not data.startswith(log.read_bytes())
    except FileNotFoundError:
        return False


def restore_backup(source: Path) -> tuple[int, str | None]:
    """Put a backup's files back. Returns how many, and what went wrong, if anything."""
    infos, problem = check_backup(source)
    if problem is not None:
        return 0, problem
    folder = data_folder()
    try:
        with zipfile.ZipFile(source) as archive:
            settings_text = archive.read(SETTINGS).decode("utf-8")
            settings = merged_settings(settings_text, folder / SETTINGS)
            if archive.testzip() is not None:  # read it all before writing any (release 9.47.1)
                return 0, "That backup is damaged, so nothing was restored."
            left = 0
            for info in infos:
                if info.filename == SETTINGS:
                    continue
                target = folder / info.filename
                target.parent.mkdir(parents=True, exist_ok=True)
                data = archive.read(info)
                if info.filename.startswith(LOGS + "/") and more_here(target, data):
                    left += 1
                    continue
                target.write_bytes(data)
        write_safely(folder / SETTINGS, settings)  # last, so a half restore keeps your settings
    except UNREADABLE:
        return 0, "The backup could not be restored completely."
    return len(infos) - left, None
