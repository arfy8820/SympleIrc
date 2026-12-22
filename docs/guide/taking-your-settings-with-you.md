# TAKING YOUR SETTINGS WITH YOU

On the Servers tab of settings, "Back up my settings..." (Alt+B), or
/backup, makes one zip file of your settings, sounds, scripts, spelling
words and saved messages. If you have chat logs, it asks whether to put them in too. Saved
passwords are left out, as they are tied to your account on this computer, and so are
each server's commands sent after connecting (they can hold a NickServ
password) and channel passwords, locked or not. Type them again after
restoring.

"Restore settings from a backup..." (Alt+R there), or /restore, asks which
backup, then asks before putting it back. Your settings, sounds, scripts,
spelling words and saved messages become the backup's, at once. A server that is in both keeps
the password saved now, if its address, port, proxy, certificate choice and
account are the same in the backup. For any other, type the password again.
If channel passwords are locked, such a server gets the backup's channels, with
the channel passwords saved now (9.68.3).
If the backup has chat logs, they are put back too, but a log that has
messages here that the backup does not have is left as it is (9.68.6).
A damaged backup is checked first, and puts nothing back.
Whether scripts run, and whether they must ask before sending anything straight to the
server, stay as they are on this computer (9.68.1): if you use scripts, switch them on in
settings after restoring on a new one.
/backup and /restore can be given a file; one
without a folder is in your Documents folder.

To run the program from a USB stick, unpack the zip there and put an empty
file called portable.txt beside SimpleIRC.exe or SimpleIRC.app. Everything
is then kept in a SimpleIRC-data folder beside it. Saved passwords are tied
to the account and computer that saved them, so type them again when moving
to another computer or between Windows and macOS.
