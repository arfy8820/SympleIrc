# HANDY COMMANDS FOR CHANNELS AND PEOPLE

Favourite channels: /pin makes the channel or conversation you are in a
favourite, /unpin stops, and /pinned lists them. Alt+Shift+P, or
/pinned next, goes to your next favourite that is open, skipping the rest.
Favourites are kept, and follow a channel the server renames.

/lag asks the server for an answer and says how long it took, in
milliseconds, and how long you have been connected.

/calc and a sum, such as /calc 12*7+3, says the answer. You can use + - * /,
x for times, ^ for powers, % and brackets. /calc send 12*7 puts "12*7 = 84"
in the typing box instead.

/roll 2d6 rolls two six-sided dice and says what came up and the total;
/roll on its own rolls one, and /roll d20+3 adds 3. /pick pizza, pasta or
salad picks one at random. Neither sends anything unless you put send after
the command, such as /roll send 2d6, which sends the result to the channel.

/typing says who is typing in the channel or conversation you are in right
now. Only servers that share typing (IRCv3) say so.

On the Speech tab, "When someone starts typing to me or in the channel I am
in, just a click and their name" (Alt+1), off at first: you hear a short click
and "bob", instead of "bob is typing to you". It also tells you about the
channel you are in, which is otherwise only said by /typing. It is not put in
the message list, and quiet mode and quiet hours keep it quiet. A sound pack
can have its own typing.wav, or /sound typing off keeps only the name.
"Say the name with the typing click" (Speech tab, Alt+9) chooses how often the
name is said: every time (as it was), at most once a minute for each person,
or never, only the click. Someone who pauses while typing starts again, so
"every time" can say a busy person's name again and again.
"The typing click for every channel I am in, not only the one in front, with
its name" (Speech tab, Alt+3), off at first, also clicks for your other
channels, saying "bob, #python". It needs the click choice (Alt+1) ticked.

"Say #python wakes up when a channel talks after 10 minutes of quiet"
(Speech tab, Alt+4), off at first: the first message after a quiet spell in
a channel comes with "#python wakes up." Your own messages count as talking,
but never wake it.

"When I move to a channel, say how many new messages it has" (Speech tab,
Alt+5), off at first: after "Now talking in #python" you hear "12 new
messages", and how many mention you. Control+J already says this itself.

/faster (Alt+Shift+F) makes a system voice a step faster, and /slower
(Alt+Shift+S) makes it a step slower. The setting is saved on the Speech tab. A screen reader keeps
its own speed.

/catchup says what was said in the channel you are in while you were last
away from it: how long, how many messages, from whom, and how many mentioned
you.

/snoozeall 30m snoozes every channel, on every server, at once: only
messages that mention you, and private messages, are spoken until the time
is up. /snoozeall says until when, and /snoozeall off wakes them all.

/from bob says bob's last 5 messages in the channel or conversation you are
in, oldest first; /from bob 10 says more, up to 20.

Alt+Shift+C, or /copylast, copies the newest message where you are to the
clipboard; /copylast 3 copies the last three, one to a line.

/letters bob_99 spells a nickname, or any word, letter by letter: "b, o, b,
underscore, 9, 9". It says capitals, and names signs such as underscore,
dash and bar.

/joined says who joined, left or quit the channel you are in during the last
10 minutes, oldest first; /joined 1h looks back an hour.

/busiest says which of your channels have had the most messages in the last
10 minutes, busiest first; /busiest 1h looks back an hour.

/quietest is the opposite: it says which of your channels have been quiet
longest, up to five, each with how long since anyone spoke there. A channel
no one has spoken in since the program started comes first.

/whoami says your nickname, which server you are on, whether you are marked
away, and your channels; and your nickname on each other connected server.

/nicks bob says the nicknames bob has used since the program started, in
order: "bob, then bob_away, then bobby".

Alt+Shift+M, or /mentioned, puts "bob: " in the typing box for the last
person who mentioned you in the channel you are in, so you can answer.
Control+Shift+4, or /namelast, does it for whoever last spoke there, mention
or not: "bob: " in an empty typing box, or just the name where the cursor is.

Control+Shift+5, or /shareclient, puts a message about this program in the
typing box: "This client is the latest version of Simple IRC, version 9.13
by" your nickname, and the GitHub address of the newest release. Change it
if you like, and Enter sends it.

/awaylist says who in the channel you are in is marked away, on servers that
tell you.

/uptime says how long the program has been open, how long each server has
been connected, and how many messages have come in.

Alt+Shift+R, or /readall, marks every channel and conversation read, on
every server, at once: the unread counts are cleared, as going to each one
would.
