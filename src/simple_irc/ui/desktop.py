# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Opening one of the program's folders (sounds, scripts, logs, downloads) in the
computer's own file manager: File Explorer on Windows, and on Linux (release 9.19)
whatever xdg-open chooses. The same shape as the Mac pull request's helper, so the
two can meet. Raises OSError where it cannot, and the caller then says where the
folder is instead."""

import os
import shutil
import subprocess
import sys
from pathlib import Path


def open_folder(folder: Path) -> None:
    """Open a local directory in Finder or File Explorer."""
    if sys.platform == "darwin":
        try:
            subprocess.run(["/usr/bin/open", str(folder.resolve())], check=True, timeout=10)
        except subprocess.SubprocessError as error:
            raise OSError(str(error)) from error
    elif sys.platform == "win32":
        os.startfile(folder)
    elif sys.platform == "linux":
        opener = shutil.which("xdg-open")
        if opener is None:
            raise OSError("xdg-open was not found")
        try:
            subprocess.Popen(
                [opener, str(folder.resolve())],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except subprocess.SubprocessError as error:
            raise OSError(str(error)) from error
    else:
        raise OSError("opening folders is not available on this system")
