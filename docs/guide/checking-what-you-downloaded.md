# CHECKING WHAT YOU DOWNLOADED

Each release on GitHub has a checksums file, such as SimpleIRC-9.13-checksums.txt,
with a long code for the installer and the zip. If you got the program from
somewhere else, you can check it is the real one. In PowerShell, in the folder
with the file, type:

    Get-FileHash SimpleIRC-9.13-setup.exe
It says a Hash. If it is the same as the one in the checksums file, the file
is exactly the one released. If not, do not run it.
