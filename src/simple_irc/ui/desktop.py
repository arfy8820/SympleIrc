"""Desktop operations shared by the commands that open application folders."""

import os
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
    else:
        raise OSError("Opening folders is unavailable on this platform.")
