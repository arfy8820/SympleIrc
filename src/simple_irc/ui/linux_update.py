# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Install a checked Linux download after the running copy quits (release 9.56).

Like mac_update.py for macOS. /update has already downloaded the .tar.gz and checked
it against the release's checksums; here it is checked again, unpacked beside the
installed program, and its own install.sh is run once this copy has closed. That is
the same install.sh you ran the first time (release 9.51): it puts the new copy in
beside the old one first and only then swaps them, keeps portable settings, and never
touches your settings in ~/.config/SimpleIRC. Then the program starts again, whether
the update worked or not, so you are never left without it.

Only a copy installed with install.sh is updated: one in ~/.local/share/simple-irc
(or wherever XDG_DATA_HOME says), with install.sh beside it. A copy run straight from
the unpacked folder is only downloaded, like a portable copy on Windows."""

from __future__ import annotations

import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

PLACE_NAME = "simple-irc"  # install.sh's folder, in XDG_DATA_HOME or ~/.local/share
WAIT_SECONDS = 60  # for this copy to close

# All paths come as arguments. install.sh is atomic: if it fails, the old copy is still
# there, and it is started again either way. Its output is kept beside the program if it
# fails, as update-problem.txt, and update_check.py says why at the next start (release 9.74).
REPLACE = """
pid=$1
stage=$2
place=$3
release=$4
attempts=0
while kill -0 "$pid" 2>/dev/null; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 60 ]; then
        echo "Simple IRC did not close within a minute, so nothing was changed." > "$place/update-problem.txt"
        rm -rf "$stage"
        exit 1
    fi
    sleep 1
done
if XDG_DATA_HOME="$(dirname "$place")" sh "$release/install.sh" > "$stage/install.txt" 2>&1; then
    rm -f "$place/update-problem.txt"
else
    cp "$stage/install.txt" "$place/update-problem.txt" 2>/dev/null
fi
rm -rf "$stage"
PYINSTALLER_RESET_ENVIRONMENT=1 exec "$place/SimpleIRC"
"""


def archive_name(version: str) -> str:
    """Such as SimpleIRC-9.56-linux-x86_64.tar.gz, as build_linux.py names it."""
    return f"{release_name(version)}.tar.gz"


def release_name(version: str) -> str:
    return f"SimpleIRC-{version}-linux-{platform.machine()}"


def installed_place(executable: str | None = None, frozen: bool | None = None) -> Path | None:
    """The folder install.sh put this copy in, or None if it was not installed that way."""
    if not (getattr(sys, "frozen", False) if frozen is None else frozen):
        return None
    program = Path(executable or sys.executable).resolve()
    place = program.parent
    if program.name == "SimpleIRC" and place.name == PLACE_NAME and (place / "install.sh").is_file():
        return place
    return None


def first_version(notes: Path) -> str:
    """The newest version in RELEASE-NOTES.md, as install.sh reads it."""
    try:
        for line in notes.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("## NEW IN "):
                return line.removeprefix("## NEW IN ").strip()
    except OSError:
        pass
    return ""


def unpack(archive: Path, stage: Path, version: str) -> Path:
    """The unpacked release folder, checked to be the version wanted. Raises ValueError."""
    with tarfile.open(archive, "r:gz") as tar:
        tar.extractall(stage, filter="data")  # nothing may land outside stage
    release = stage / release_name(version)
    if not (release / "install.sh").is_file() or not (release / "SimpleIRC" / "SimpleIRC").is_file():
        raise ValueError("the download does not hold the program and install.sh")
    if first_version(release / "RELEASE-NOTES.md") != version:
        raise ValueError("the download does not contain the expected Simple IRC version")
    (release / "SimpleIRC" / "SimpleIRC").chmod(0o755)
    return release


def start_update(path: Path, wanted: str, version: str, place: Path | None = None) -> None:
    """Unpack a checked copy beside the installed program, and run its install.sh once
    this copy has closed. Raises OSError."""
    place = place or installed_place()
    if place is None:
        raise OSError("this copy was not installed with install.sh, so it can only be downloaded")
    stage = Path(tempfile.mkdtemp(prefix=".simple-irc-update-", dir=place.parent))
    try:
        archive = stage / "update.tar.gz"
        shutil.copyfile(path, archive)
        with archive.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest().upper() != wanted:
                raise ValueError("the download changed since it was checked")
        release = unpack(archive, stage, version)
        archive.unlink()
        subprocess.Popen(
            [
                "/bin/sh",
                "-c",
                REPLACE,
                "simple-irc-update",
                str(os.getpid()),
                str(stage),
                str(place),
                str(release),
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError, tarfile.TarError) as error:
        shutil.rmtree(stage, ignore_errors=True)
        raise OSError(f"could not prepare the Linux update: {error}") from error
