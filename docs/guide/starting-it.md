# STARTING IT

Run SimpleIRC-9.13-setup.exe to install it. It asks whether to install for
everyone on the computer (Windows asks you to allow that) or only for you,
and whether to put a shortcut on the desktop. Afterwards Simple IRC Client is
in the Start menu, with its user guide. To uninstall it, use Installed apps in
Windows settings; it asks whether to remove your settings too, and the answer
at first is No.

Or run SimpleIRC-9.77-portable-setup.exe to make a portable copy, such as on a
USB stick: the program and its settings stay together in the folder you choose.
"Taking your settings with you" in this guide says more.

Or run SimpleIRC.exe from the zip, without installing. Each way it needs
nothing else installed; NVDA is used if it is running, and the program still
works without it.

On macOS 11 or later, unzip the release for Apple silicon (arm64) or Intel
(x86_64) and open SimpleIRC.app. For a source checkout on either platform,
follow the [source setup](../../README.md#run-from-source) and run `python main.py`
from the project folder.

The first time, it asks for your nickname: the name people see you as. Type
one and press Enter. A nickname can use letters, digits and _ - [ ] \ ` ^ { } |
and cannot start with a digit or a dash. If you press Escape, you are given a
guest name such as Guest4821, and you can change it later.

Then it offers a list. The first line is "Add your own server": press Enter on
it, and a window opens where you type the server's name and address. Your
nickname is filled in, and Escape goes back to the list. Below it are networks,
each with a few words about it: Libera.Chat, OFTC, Rizon, DALnet, EsperNet and
hackint. Arrow to one and press Enter. Next it offers that network's own
channel, such as #libera, to start in: Enter takes it, or clear the box for
none. Escape on the list starts the program without a server; press
Control+comma to add one when you like. To join a channel later, type /join and
its name, such as:  /join #python

Your settings are kept in `%APPDATA%\SimpleIRC` on Windows and
`~/Library/Application Support/SimpleIRC` on macOS, so a new version keeps them.
