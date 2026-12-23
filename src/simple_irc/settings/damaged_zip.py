# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""What reading a damaged zip file can raise, for backups (backup.py) and sound packs
(sounds.py), so one never stops the program (release 9.47.1)."""

import lzma
import sys
import zipfile
import zlib

# RuntimeError is one locked with a password, and NotImplementedError, a kind of RuntimeError,
# one packed in a way Python does not know.
DAMAGED_ZIP: tuple[type[Exception], ...] = (
    OSError,
    ValueError,
    EOFError,
    RuntimeError,
    zipfile.BadZipFile,
    zlib.error,
    lzma.LZMAError,
)
if sys.version_info >= (3, 14):  # zip files packed with Zstandard can be read since then
    from compression import zstd

    DAMAGED_ZIP += (zstd.ZstdError,)
