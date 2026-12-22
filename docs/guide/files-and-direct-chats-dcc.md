# FILES AND DIRECT CHATS (DCC)

Off until you switch it on, in settings on the DCC tab (Alt+A there), because
the other person learns your computer's address. It is never used on a server
you reach through a proxy such as Tor.

    /dcc send name          offer someone a file; a window asks which (Control+Shift+F)
    /dcc chat name          offer to talk directly, in a conversation called =name
    Control+Shift+Y         take what you were offered (/dcc accept)
    /dcc close              turn an offer down, or stop a transfer or chat
    F12                     what is going on, and how far each file has got (/dcc)
    /downloads              open the folder received files go in: SimpleIRC, in your Downloads
Nothing is taken without you. Files that can run programs, such as .exe, are
named as such when offered, and so are archives such as .zip, which may have
programs inside. Windows records the file's Internet zone and macOS applies
its quarantine attribute. If the drive cannot store that information, such as some
USB sticks, you are told. A file is never replaced: a second report.pdf is
saved as report (2).pdf.

An offer that points at a computer on your own home network is turned down,
unless the IRC server itself is on that network, as it may be a trick to
reach your router or printer. When you offer a file or a chat to someone
whose address the server shows, only a connection from that address can take
it. A computer on your own network is let in only when the person seems to be
on it too, such as when the server sees them at the same address as you, so
on café or school Wi-Fi a stranger cannot take it first. A flood of lines in a direct chat is shown, but only 2 a second are
spoken, and then you hear how many more came.

A file that stops part way is kept, as report.pdf.part, and /dcc says how far
it got. If the same person offers the same file again, you hear "bob offers
report.pdf again. You have 60 percent of it", and Control+Shift+Y carries on
from there. If they offer it more than once before you answer, only the newest
offer waits (9.73). /dcc close on a stopped one deletes what you had. Parts older than
7 days are deleted when the program starts, and you are told. Files you send
can be carried on the same way.

Sending needs the other person to be able to connect to you, which a home
router may block. On the DCC tab, choose ports such as 5000-5010 (Alt+P) and
set your router to let people in on them. The tab also has the folder for
received files (Alt+F) and your internet address (Alt+I), for when the program
cannot work it out. Leave them blank and the program chooses.
