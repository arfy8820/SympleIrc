# COUNTDOWN, MOON AND MORSE

/countdown 10 counts down out loud, a number a second, then plays the notify
sound and says "Go!" From 1 to 60; /countdown alone counts from 10, and
/countdown stop ends it early.

/moon says tonight's moon: its phase, how much of it is lit, and when the
next full or new moon is: "Waxing gibbous, 78 percent lit. Full moon in 4
days." It is worked out on your computer; nothing is asked of the internet.

/morse hello plays the words as Morse code beeps, in the background, so you
can carry on. Letters, numbers and some punctuation have codes; anything
else is left out. /morse stop ends it early.

/rejoin leaves the channel you are in and joins it again straight away,
such as when a channel seems stuck.

/ops says who the operators are in the channel you are in (half-operators,
admins and owners count too), and which of them are away.

/random picks one person in the channel you are in by chance, such as for a
game or a giveaway. It never picks you.

/closeall closes every private conversation at once, on every server. Your
channels, and any direct chats, stay open.

/topwords says the five words used most in the latest messages in the
channel you are in (up to 200, since the program started), leaving out
little words such as "the" and "and", names, and web addresses.

/clear empties the message list of the window you are in, when it has got
long. Your chat logs are kept, and new messages show as usual.

/waitfor bob tells you, with the friends sound, the next time bob says
anything on that server, in a channel or privately. It tells you once.
/waitfor on its own says who you are waiting for, and /waitfor stop stops.

/created says when the channel you are in was made, such as "#python was
made 12 years ago, on 3 March 2014". The first time, it asks the server.

/whosaid and a word, such as /whosaid apple, says the latest message in the
channel you are in with that word in it: who, how long ago, and what they
said. It looks at the latest 200 messages since the program started.

Alt+Shift+A, or /sayagain, says the last thing the program said again,
whatever it was: an answer to a command, a message or a notice.

/awayfor 30m lunch marks you away with the reason "lunch", and marks you
back by yourself after 30 minutes. Without a reason it says "Away". /away
on its own brings you back sooner.

"Mark me away when I lock the computer, and back when I unlock it" (Away tab
of settings, Alt+L there), off at first: Windows+L marks you away on every
server within 5 seconds, with your away message, and unlocking marks you
back. A server you marked away yourself with /away is left alone. On Linux,
see ON LINUX, WITH ORCA.

"Mark me back when I talk in a channel after /away" (Away tab of settings,
Alt+T there), off at first: once you send a message in a channel or
conversation, you are marked back, as /away on its own does.

"Tell my channels when I go away or come back with /away" (Away tab, Alt+N
there), off at first: /away sleeping shows "* Apple is now away: sleeping"
in every channel you are in on that server, and /away on its own shows
"* Apple is back". /awayfor does it too. Being marked away by yourself after
some minutes without using the computer never does, so your channels are
not filled when you step away. Below the box, you can change both wordings,
what comes after your name; {reason} is replaced by your reason.

"Never announce it in these channels" (Away tab, Alt+C there), empty at
first: channels named here, separated by spaces, such as #idlerpg, never get
the away or back message, where talking costs you or the channel does not
want it. Every other channel still gets it.

"Announce it only in the channel I am in and the channels below, not in
every channel" (Away tab, Alt+O there), off at first: the away and back
messages go only to the channel you are typing in, and to the channels you
name in "Also announce it in these channels" (Alt+E there), separated by
spaces, if you are in them. In a private conversation, only the named
channels get them. "Never announce it in these channels" still wins. Some
servers, such as blufudge, disconnect you for sending the same line to every
channel at once, as if it were /amsg; this choice avoids that, as long as
you leave at least one of your channels out.

"When I come back, also say why and how long I was away" (Away tab, Alt+H
there), off at first: /away on its own shows "* Apple is back, has been
sleeping for 2 hours and 15 minutes". Your own back wording can use {reason}
and {time} too, such as "is back after {time}".

/lastprivate says the last private message you got: who sent it, how long
ago, and what it said. Control+Shift+F9 then answers it.
