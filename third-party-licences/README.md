# Licences of software inside other packages

build_exe.py, build_linux.py and build_macos.py copy these folders into the licenses folder of
each download. They are the licences of software that is inside Python, wxPython and
cryptography, whose own licence files leave them out. The other licences are not here: the
builds take them from the installed packages.

They were taken from the source code of these versions:

- Python 3.15.2, and the OpenSSL, XZ Utils and zlib-ng it is built with
- wxPython 4.3.2
- cryptography 51.0.1, with OpenSSL 4.1.1

After updating one of them, look at its licences again, then change its number here.
tests/test_packaging.py checks the numbers of wxPython and cryptography.
