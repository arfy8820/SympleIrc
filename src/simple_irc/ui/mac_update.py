# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Install the verified macOS release bundle after the running copy quits."""

import hashlib
import os
import platform
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BUNDLE_ID = "org.sympleirc.client"

# All paths are passed as arguments. Keep the old bundle until Launch Services
# accepts the replacement, and leave the staged files alone if rollback fails.
# Whatever fails, a copy is opened again, and why is written down for it to say
# when it starts (release 9.74: before, the program could stay closed, silently).
REPLACE_APP = """
pid=$1
stage=$2
app=$3
new=$4
problem=$5
note() { printf '%s\\n' "$*" > "$problem"; }
attempts=0
while kill -0 "$pid" 2>/dev/null; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 60 ]; then
        note "Simple IRC did not close within a minute, so nothing was changed."
        /bin/rm -rf "$stage"
        exit 1
    fi
    /bin/sleep 1
done
if ! why=$(/bin/mv "$app" "$stage/previous.app" 2>&1); then
    note "The app could not be replaced where it is. $why"
    /bin/rm -rf "$stage"
    /usr/bin/open "$app"
    exit 1
fi
if why=$(/bin/mv "$new" "$app" 2>&1); then
    if why=$(/usr/bin/open "$app" 2>&1); then
        /bin/rm -rf "$stage"
        /bin/rm -f "$problem"
        exit 0
    fi
    why="The new version could not be opened. $why"
    /bin/mv "$app" "$new"
fi
if [ ! -e "$app" ] && /bin/mv "$stage/previous.app" "$app"; then
    note "$why"
    /bin/rm -rf "$stage"
    /usr/bin/open "$app"
    exit 1
fi
note "$why The version you had is now $stage/previous.app"
/usr/bin/open "$stage/previous.app"
exit 1
"""


def archive_name(version: str) -> str:
    return f"SimpleIRC-{version}-macOS-{platform.machine()}.zip"


def installed_bundle() -> Path | None:
    if not getattr(sys, "frozen", False):
        return None
    executable = Path(sys.executable).resolve()
    app = executable.parents[2]
    if app.suffix == ".app" and executable.parent == app / "Contents" / "MacOS":
        return app
    return None


def start_update(path: Path, wanted: str, version: str, problem: Path) -> None:
    """Stage a checked copy beside the current app and schedule its replacement.
    If that goes wrong later, why is written to problem."""
    app = installed_bundle()
    if app is None:
        raise ValueError("run the installed macOS app to apply this update")
    stage = Path(tempfile.mkdtemp(prefix=".simpleirc-update-", dir=app.parent))
    try:
        archive = stage / "update.zip"
        shutil.copyfile(path, archive)
        with archive.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest().upper() != wanted:
                raise ValueError("the archive changed since it was downloaded")
        subprocess.run(["/usr/bin/ditto", "-x", "-k", str(archive), str(stage)], check=True, timeout=60)
        new = stage / Path(archive_name(version)).stem / "SimpleIRC.app"
        with (new / "Contents" / "Info.plist").open("rb") as handle:
            info = plistlib.load(handle)
        if info.get("CFBundleIdentifier") != BUNDLE_ID or info.get("CFBundleShortVersionString") != version:
            raise ValueError("the archive does not contain the expected Simple IRC version")
        subprocess.run(
            ["/usr/bin/codesign", "--verify", "--deep", "--strict", str(new)],
            check=True,
            capture_output=True,
            timeout=30,
        )
        subprocess.Popen(
            [
                "/bin/sh",
                "-c",
                REPLACE_APP,
                "simpleirc-update",
                str(os.getpid()),
                str(stage),
                str(app),
                str(new),
                str(problem),
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        shutil.rmtree(stage, ignore_errors=True)
        raise OSError(f"could not prepare the macOS update: {error}") from error
