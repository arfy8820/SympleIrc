# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Start Simple IRC Client from this folder with python main.py.

Load the client from src without installing it as a package."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from simple_irc.__main__ import main  # noqa: E402

if __name__ == "__main__":
    main()
