# THIRD-PARTY NOTICES FOR SIMPLE IRC CLIENT

Simple IRC Client itself is under the MIT licence (see LICENSE.md). It uses
the following software, each under its own licence. The single-file program
(SimpleIRC.exe) contains all of them; the full licence texts are in the
"licenses" folder that comes with it. When running from the source code, they
are installed with pip and their licences are in each one's dist-info folder.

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

PyInstaller bootloader (only in SimpleIRC.exe)

    Starts the single-file program.
    GPL 2.0 with the PyInstaller bootloader exception, which allows it to be
    used in programs under any licence.
    https://pyinstaller.org/
