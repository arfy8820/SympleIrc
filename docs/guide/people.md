# PEOPLE

    Control+N               who is in the channel
    /whois name             who someone is
    Control+I               who someone is, in a window (/info name)
    /version name           which client they use (Control+Shift+V)
    /ping name              how long their answer takes to come back (Control+Shift+H)
    /time name              the time where they are
    /ctcp name request      ask anything else, such as /ctcp bob clientinfo
Their answers are spoken. In a private conversation, you can leave out the
name. Other people's programs can ask yours the same things; that can be
switched off in settings, on the Privacy tab.

    /ignore name            hide someone's messages; /unignore name to stop
    /ignore name 1h         the same, for an hour
    /hush name              show someone's messages without speaking them; /unhush name to stop
    /notify add name        your friends list: hear when they come online and go offline
    F4                      who on your friends list is online (/notify)
In settings, on the Window tab, you can have the people list beside the
messages all the time (Alt+I there). Then Alt+P goes to it, and the
Applications key on a name gives a menu of what you can do. Double-clicking
a name talks privately with them, as Control+Q does. Enter puts the name in
the typing box, unless you choose on the Window tab (Alt+E there) for Enter
to talk privately with them instead. Talking privately takes you to the
typing box, so what you type next goes to them. "The people list says my note about
someone after their name" (Window tab, Alt+1), off at first, reads "bob,
note: met at the meetup" for people you have a /personnote about.

In a private chat, the People list shows you and the person you are messaging.
Choose their name and press Control+P to start another message to them. The
channel-only operator actions do not appear in that chat's menu.

"Ask before closing when something is not sent yet" (Window tab, Alt+2), off
at first: closing the program while there are words in the typing box, lines
kept with Control+Enter, a message waiting to be sent, a /later message that
would be lost (9.68.5), or a file still being sent or received asks "Close
anyway?" first. No, the first choice, keeps the
program open.

"When the program starts, go back to the channel or private chat I was in
when I closed it" (Window tab, Alt+3), off at first: closing keeps the
server and the channel or private conversation you were in, and the next
start puts that server in front and goes there once it connects, joining
the channel if it is not one of the server's channels. A direct chat (DCC)
is not kept.

"When the program starts, join again every channel I was in when I closed
it" (Window tab, Alt+8), off at first: closing the program, such as to
install an update, keeps every channel you are in on every server, and the
next start joins them all again, along with each server's saved channels. A
server that was not connected when you closed keeps the channels it had last
time. Private conversations are not joined again, and a channel with a
password comes back only if the password is in the server's saved channels.

If you are an operator, the menu can also make someone an operator, give
them voice, kick them, kick them with a reason (it asks the reason), or ban
them (it asks first; /ban name does the same). To have these choices only
in channels where you are an operator, tick "In the people list's menu,
show operator choices only where you are an operator" on the Window tab
of settings (Alt+O there).

Quick operator commands, for the channel you are in (or type the channel
first, such as /op #python bob):

    /op bob alice           make them operators; /deop takes it away
    /voice bob              give voice; /devoice takes it away
    /unban bob              take a ban away (a full mask works too)
    /kickban bob reason     ban them, then kick them, so they cannot come
                            straight back
    /quiet bob              they stay but cannot talk, on servers such as
                            Libera.Chat; /unquiet lets them talk again

Control+I on a name in the people list, or anywhere else and then a
nickname, opens a small window once the server answers: their nickname,
real name, the account they are signed in with, the channels you share,
how long they have been idle, whether they are away and why, and whether
their connection is secure, one to a line. Arrow through them. Buttons:
Talk privately (Alt+T), Ask their client (Alt+C), Add as a friend (Alt+F)
and Ignore (Alt+I). Escape closes it. /whois and Control+Shift+W still
answer in the messages, unless you tick, on the Window tab of settings,
"Answer /whois and Control+Shift+W in the who-is window" (Alt+W there).

A long message is split at a space into as many messages as the server
needs. Tick "Say how many parts a long message of yours was sent in" on
the Speech tab of settings (Alt+P there) to hear "Sent in 3 parts".

Pasting text of several lines into the typing box puts in only the first
line, unless you tick "Ask before sending several pasted lines" on the
Window tab (Alt+K there). Then it asks "Send 12 lines to #python?", with
the lines to arrow through, and Send (Alt+S), Send as one line (Alt+O) and
Cancel. At most 100 lines go at once; if there are more, the window says so
(9.68.5). In a server's status window nothing is sent: the lines are kept for
Enter, as with Control+Enter, until you are in a channel (9.68.6). Pasted lines are always sent as messages, even one starting with a
slash, and at a pace that does not get you thrown off for flooding.

"Send long and pasted messages as one message, on servers that offer it"
(Window tab, Alt+M there), off at first, uses IRCv3 multiline. A long
message, pasted lines you choose to send, and lines kept with Control+Enter
then go out together, and other people's programs that know about it show
one message. Programs that do not still see separate lines. Where the server
does not offer it, or the message is too big for it, they go the old way.
With it on, other people's messages of several lines also come as one, and
each new line in them is shown and spoken as a slash, such as
"bob: first line / second line".
