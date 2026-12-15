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
REPLACE_APP = """
pid=$1
stage=$2
app=$3
new=$4
attempts=0
while kill -0 "$pid" 2>/dev/null; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 60 ]; then
        /bin/rm -rf "$stage"
        exit 1
    fi
    /bin/sleep 1
done
if ! /bin/mv "$app" "$stage/previous.app"; then
    /bin/rm -rf "$stage"
    exit 1
fi
if /bin/mv "$new" "$app"; then
    if /usr/bin/open "$app"; then
        /bin/rm -rf "$stage"
        exit 0
    fi
    /bin/mv "$app" "$new" || exit 1
fi
/bin/mv "$stage/previous.app" "$app" || exit 1
/bin/rm -rf "$stage"
/usr/bin/open "$app"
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


def start_update(path: Path, wanted: str, version: str) -> None:
    """Stage a checked copy beside the current app and schedule its replacement."""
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
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        shutil.rmtree(stage, ignore_errors=True)
        raise OSError(f"could not prepare the macOS update: {error}") from error
