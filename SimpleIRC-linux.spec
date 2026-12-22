# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

# PyInstaller uses this file when build_linux.py builds the Linux release (release 9.51).
# It makes a folder, SimpleIRC, with the program and everything it needs, Python included.
from importlib.util import find_spec
from pathlib import Path
import re
import sys

from PyInstaller.utils.hooks import collect_all

root = Path(SPECPATH)
sys.path.insert(0, str(root / "src"))
datas, binaries, hidden = collect_all("prism")
native = Path(find_spec("prism").origin).parent / "_native"
binaries.extend((str(path), "prism/_native") for path in native.glob("*.so"))
datas.append((str(root / "src/simple_irc/ui/simple_irc.ico"), "simple_irc/ui"))  # release 9.68.2
# The release notes go beside the program, where /whatsnew looks; build_linux.py puts them there.
analysis = Analysis(
    [str(root / "main.py")],
    pathex=[str(root / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=[*hidden, "_cffi_backend"],
)
# The desktop's own libraries are left out: GTK and GLib, the display (X and Wayland),
# fonts, sound, and the accessibility bridge Orca listens to. Every Linux desktop has
# them, and copies from the Debian the build runs in clash with a newer Linux's own,
# whose parts load into the program too. The rest is packed: Python and its libraries,
# wxPython, the speech library, and the picture libraries wxPython needs, which differ
# between Linuxes.
DESKTOP = re.compile(
    r"lib(gtk-3|gdk-3|gdk_pixbuf-2\.0|glib-2\.0|gio-2\.0|gobject-2\.0|gmodule-2\.0|gthread-2\.0"
    r"|pango\w*-1\.0|cairo(-gobject)?|pixman-1|atk-1\.0|atk-bridge-2\.0|atspi|harfbuzz|fontconfig"
    r"|freetype|fribidi|thai|datrie|graphite2|epoxy|X\w*|X11-xcb|xcb[-\w]*|xkbcommon|wayland-\w+"
    r"|gbm|drm|decor-0|EGL|GL\w*|ICE|SM|dbus-1|systemd|cap|gcrypt|gpg-error|lz4|pulse\w*(-[\d.]+)?"
    r"|asound|asyncns|sndfile|FLAC|ogg|opus|vorbis\w*|mp3lame|mpg123|samplerate|stdc\+\+|gcc_s"
    r"|mount|blkid|selinux|pcre2-8|z|expat|uuid|bsd|md)\.so[.\d]*"
)
analysis.binaries = [entry for entry in analysis.binaries if not DESKTOP.fullmatch(entry[0])]
exe = EXE(
    PYZ(analysis.pure),
    analysis.scripts,
    exclude_binaries=True,
    name="SimpleIRC",
    console=False,
    strip=False,
    upx=False,
)
COLLECT(exe, analysis.binaries, analysis.datas, name="SimpleIRC")
