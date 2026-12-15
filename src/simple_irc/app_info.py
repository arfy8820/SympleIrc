"""The version number and window title. Change the version in one place only."""

import sys

VERSION = "9.41.2"  # release 1.0 came after the 44 test versions (see CHANGELOG.md)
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
# Release 9.40: development versions, only asked about if you choose. They are in one
# GitHub pre-release with the tag "development", which "latest" above never points to.
DEVELOPMENT_PAGE = f"https://github.com/{UPDATE_REPO}/releases/tag/development"
DEVELOPMENT_ADDRESS = f"https://github.com/{UPDATE_REPO}/releases/download/development/latest-version.txt"
