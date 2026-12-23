# THIRD-PARTY NOTICES FOR SIMPLE IRC CLIENT

Simple IRC Client itself is under the MIT licence (see LICENSE.md). It uses
the following software, each under its own licence. The downloads contain
them; the full licence texts are in the "licenses" folder that comes with
each. When running from the source code, they are installed with pip and their
licences are in each one's dist-info folder.

Python 3

    The language the program is written in.
    Python Software Foundation License Version 2.
    https://www.python.org/

wxPython 4.3.2, and the wxWidgets library it contains

    The window and its controls, which NVDA reads.
    wxWindows Library Licence 3.1 (the LGPL 2.0 or later, with an exception
    that allows it to be used in programs under other licences).
    https://wxpython.org/

prismatoid 0.18.4 (the Prism speech library)

    Speaking through NVDA and other screen readers.
    Mozilla Public License 2.0. It contains other software under its own
    licences, among them the NVDA Controller Client (LGPL 2.1), simdutf
    (Apache 2.0), and fmt, highway and others under permissive licences;
    see its NOTICE file and LICENSES folder.
    https://pypi.org/project/prismatoid/

cryptography 51.0.1

    Making your own certificate (/makecertificate), since release 9.68, and
    locking saved passwords on Linux, since release 9.69.
    Apache License 2.0 or BSD 3-Clause licence, whichever you choose.
    https://cryptography.io/

python-socks 3.2.2

    Connecting through a proxy, such as Tor, since release 9.70.
    Apache License 2.0.
    https://github.com/romis2012/python-socks

cffi

    Used by prismatoid to reach the Prism library, and by cryptography.
    MIT No Attribution (MIT-0).

pycparser

    Used by cffi.
    BSD 3-Clause licence.

typing_extensions (only in some downloads, such as SimpleIRC.exe)

    Used by other packages in the program.
    Python Software Foundation License Version 2.
    https://github.com/python/typing_extensions

Libraries from Debian (only in the Linux downloads)

    Libraries wxPython and Python need, such as GnuTLS, libcurl, libsecret and
    OpenSSL. Each has a folder of its own in licenses/Debian, with its copyright
    notice. The full licences those name are in licenses/Debian/common-licenses.
    Their source code is at https://sources.debian.org/

Software inside Python, wxPython and cryptography

    Some of it is only in some of the downloads.
    OpenSSL (Apache License 2.0), for secure connections: licenses/OpenSSL.
    libffi, bzip2, Zstandard and the Microsoft runtime files (only in
    SimpleIRC.exe): in Python's licence, licenses/Python/LICENSE.txt.
    expat, libmpdec and others: licenses/Python/INCORPORATED-SOFTWARE.txt.
    XZ Utils and zlib-ng: licenses/XZ-Utils and licenses/zlib-ng.
    The picture and text libraries in wxWidgets, such as libpng, libtiff,
    lunasvg and PCRE2, and SIP: licenses/wxWidgets. This software is based in
    part on the work of the Independent JPEG Group. Portions of this software
    are copyright The FreeType Project (www.freetype.org). All rights reserved.
    The Rust packages in cryptography: licenses/cryptography-Rust.

PyInstaller bootloader (only in the downloads)

    Starts the program.
    GPL 2.0 with the PyInstaller bootloader exception, which allows it to be
    used in programs under any licence.
    https://pyinstaller.org/
