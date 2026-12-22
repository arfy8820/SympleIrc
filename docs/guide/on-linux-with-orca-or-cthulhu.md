# ON LINUX, WITH ORCA OR CTHULHU

Simple IRC runs on Linux desktops with GTK 3 and AT-SPI. Orca and Cthulhu use
that accessibility interface to read buttons, boxes, lists and messages. Orca 50
was tried on Ubuntu, and the Linux accessibility checklist also passed with
Cthulhu 2026.12.01. Expect a few rough edges still, and say what you find.

Installing (9.51): download SimpleIRC-9.51-linux-x86_64.tar.gz from the
release page on GitHub. It has Python and everything else the program needs,
and runs on most Linuxes from 2023 on, on Intel and AMD processors. For an ARM
computer, such as a Raspberry Pi 4 or 5 with 64-bit Linux, download
SimpleIRC-9.57-linux-aarch64.tar.gz instead (9.57), and use aarch64 in place of
x86_64 below. If you are not sure which you have, type uname -m in a terminal:
it says x86_64 or aarch64. /update picks the right one by itself. It uses
your Linux's own desktop libraries, GTK 3 among them, which any desktop with
Orca already has. In a
terminal, in the folder you downloaded it to, type these three lines, pressing
Enter after each (with the version you downloaded):

    tar xzf SimpleIRC-9.51-linux-x86_64.tar.gz
    cd SimpleIRC-9.51-linux-x86_64
    sh install.sh

It installs for you alone, so it needs no administrator password; don't use
sudo. Simple IRC Client is then in your applications menu, and typing
simple-irc in a terminal starts it too. If that terminal says simple-irc is
not found, sign out and in again, or type ~/.local/bin/simple-irc

- To update, do the same with the newer download. Your settings are kept.
- To remove it, type simple-irc-uninstall. Your settings and logs stay in
  ~/.config/SimpleIRC, in case you come back; delete that folder too if you
  want them gone.
- To try it without installing, run SimpleIRC/SimpleIRC in the unpacked folder.

The program is put in ~/.local/share/simple-irc, the menu entry in
~/.local/share/applications, and the two commands in ~/.local/bin.

/update says when a new version is out. Since 9.56 it can also update the
program for you, as on Windows: tick "When /update finds a new version, offer
to download and install it" on the Privacy tab of settings (Alt+D there, off at
first). /update then asks before downloading, and again before updating. It
checks the download, closes the program, runs the new version's install.sh, and
starts the program again; your settings are kept. This works for a copy
installed with sh install.sh. A copy run from the unpacked folder is only
downloaded, to your downloads folder.

From the source code instead: with Python 3.13 or later, in the program's
folder, type:

    python3 -m venv .venv
    .venv/bin/pip install .
    .venv/bin/python main.py

The second line installs wxPython, which on Linux builds itself and can take
a long time; it needs your Linux's GTK 3 development packages first.

What works on Linux:

- Speech. "Speak with" on the Speech tab offers Automatic (Orca or Cthulhu if
  running, otherwise Speech Dispatcher), Orca (version 49 or later), Cthulhu,
  and Speech Dispatcher, whose voice and speed can be chosen. Select Cthulhu
  when it is running; Simple IRC uses Cthulhu's own D-Bus speech interface.
- If Orca speaks but Prism says it failed after Orca did speak, that false alarm
  is written once in connection.log, not in your messages (9.49.5).
- Sounds, played with paplay or aplay, whichever the computer has.
- The folder commands, such as /soundsfolder, open the folder in your file
  manager with xdg-open.
- Your settings are kept in the SimpleIRC folder inside the .config folder in
  your home folder, which only you can open.
- GTK gives Orca and Cthulhu the name of each list and box through AT-SPI
  (9.50 and 9.61).
- If the screen is too small for Settings, or the window for adding a server,
  the window scrolls to the box you are in, and OK and Cancel stay on show
  (9.58).
- Control+K always shows its actions as one long list, so the sections are
  easy to read with Orca or Cthulhu.
- Saving server passwords (9.52), if you want: tick "Save server passwords,
  locked with a key kept in the desktop's keyring" on the Privacy tab of
  settings (Alt+S). Off at first: then passwords are not saved, and you type
  them again after a restart. Ticking it tries the keyring at once and tells
  you if it cannot be used. It needs GNOME Keyring, KDE Wallet or another
  keyring, which most desktops have. The keyring keeps one key, named "Simple
  IRC Client: key for saved passwords"; the passwords are locked with it in
  your settings file. Untick it and the next save forgets them. Since 9.69
  they are locked with a standard method (AES-GCM). Passwords saved before
  still open, but versions before 9.69 cannot open ones saved by this one.
- Going away by yourself (9.53), on the Away tab of settings, both off at
  first as on Windows. "Mark me away after this many minutes" works on GNOME,
  and on other desktops running X11; KDE on Wayland does not say how long the
  computer has been unused, so there it never marks you away. "Mark me away
  when I lock the computer" works on GNOME, KDE, Xfce and most others: it also
  counts the screen saver coming on.
- Now playing and /media (9.54), with players that tell the desktop what they
  play (MPRIS): see NOW PLAYING. Alt+Shift+N, Alt+comma and the other media
  keys work as on Windows.
- /volume and /wifi (9.55), through PipeWire or PulseAudio, and NetworkManager,
  which most desktops have. /battery, /pc and /pcuptime work too (9.49.2), and
  /morse does when the computer has paplay or aplay, which most do.
- The spelling check (9.49.3), if your Linux has Enchant and a dictionary. Most
  desktops have both. If not, Control+D says what is missing: install the
  enchant package and a hunspell dictionary, such as hunspell-en-us, with your
  Linux's own software installer. Names differ a little between Linuxes.

What does not work on Linux yet:

- The system tray: when the desktop has none (GNOME has none), closing the
  window really closes the program.
