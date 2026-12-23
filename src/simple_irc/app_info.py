# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The version number and window title. Change the version in one place only."""

import sys

VERSION = "9.77"  # release 1.0 came after the 44 test versions (see CHANGELOG.md)
TITLE = f"Simple IRC Client version {VERSION}"

# The update check (ui/update_check.py). UPDATE_ADDRESS is an https address whose
# whole text is the latest version number, such as 2.1; UPDATE_PAGE, if any, is
# where people get it, and is only said. Until UPDATE_ADDRESS is filled in, the
# update check is not offered. Since release 3.1 it asks GitHub: every release
# there carries latest-version.txt (build_exe.py makes it), and GitHub hands out
# the one from the newest release.
# On macOS it asks arfy8820's page, where the Mac copies are (release 9.39).
UPDATE_REPO = "arfy8820/SympleIrc" if sys.platform == "darwin" else "liseo21/SympleIrc"
UPDATE_PAGE = f"https://github.com/{UPDATE_REPO}/releases/latest"
UPDATE_ADDRESS = f"{UPDATE_PAGE}/download/latest-version.txt"
# Release 9.40: development versions, only asked about if you choose. Each is a GitHub
# pre-release with its own tag, such as v9.41.3, which "latest" above never points to.
# DEVELOPMENT_ADDRESS is GitHub's list of the newest releases (release 9.41.3); the
# version number goes on the end of the other two.
DEVELOPMENT_ADDRESS = f"https://api.github.com/repos/{UPDATE_REPO}/releases?per_page=10"
DEVELOPMENT_PAGE = f"https://github.com/{UPDATE_REPO}/releases/tag/v"
DEVELOPMENT_FILES = f"https://github.com/{UPDATE_REPO}/releases/download/v"
