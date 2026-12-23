# SAVED MESSAGES

Control+F11, or /savemessage, saves the line you are on in the message list
(Alt+M) to keep; from the typing box, it saves the newest line. You hear
"Saved" and the start of it. It works on any line, on any server. It is
also in the message list's Applications key menu, "Save this message".

Shift+F11, or /saved, lists your saved messages, newest first, each with
where it was and when you saved it. Copy (Alt+C, or Enter) puts the one you
are on on the clipboard; Remove (Alt+R, or Delete) takes it off the list;
Escape closes it. They are kept between visits, in saved_messages.json, and
go into a backup with your settings. If that file is ever damaged, a copy is
kept as saved_messages.broken.json.

Note (Alt+N) gives the message you are on a note of your own, such as "ask
bob about this". The note is read with it in the list. Leave the note empty
to take it away. Find (Alt+F), after the list, shows only the messages that
have every word you type, in the message, its note or where it was. Clear
the box to see them all again.

Export (Alt+X) writes the messages the list shows, newest first, with their
notes, where they were and when, to a text file you choose; Documents is
offered first. With Find, only the ones it shows. /exportsaved does the same
for all of them, and /exportsaved and a file name writes them there without
asking; a name without a folder is in Documents.
