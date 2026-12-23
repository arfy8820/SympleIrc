# SIMPLE IRC CLIENT 9.13: USER GUIDE

Simple IRC Client is an IRC chat program for Windows and macOS. It supports
NVDA and VoiceOver. New messages can be spoken as they arrive, and commands
and shortcuts let you use the client from the keyboard.

This guide is written in Markdown, which reads as plain text in Notepad. Each
section starts with a heading in capitals after one or more # signs, so you
can move between them with NVDA's find (NVDA+Control+F), searching for the #
sign or for the heading. In a web browser or a Markdown viewer they are real
headings, and NVDA's H key moves between them.

It has two parts. Part one is four short lessons, to read in order the first
time: they take you from installing the program to talking in a channel. Part
two, after them, explains everything in detail, to look things up later.


## MACOS KEYBOARD AND SPEECH

Most key examples in this guide use Windows names. On the Mac, use Command
for most Control shortcuts. /keys lists the current bindings and /keyhelp
lets you press a key to hear its action. Use the Go menu or /focus to move between the main controls.

- Command+comma opens Settings, Command+K opens Actions, and Command+Q quits.
- Command+Option+I focuses the typing box, Command+Option+M focuses
  Messages, Command+Option+P focuses People, and Command+Option+N focuses
  Windows. Shift+F10 opens the context menu in Messages or People.
- Command+1 through Command+9 repeat recent messages. Command+Option+S
  switches new message speech off or back on. Command+Option+Shift+Up or
  Down reviews all lines. Command+Option+Left or Right reviews chat.
  Command+Option+Up or Down follows the last speaker.
- Control+Tab and Control+Shift+Tab cycle separate IRC windows or tabs. Command+W
  closes the current IRC window. In People, use Control+Q to open a private
  conversation or Control+P to start typing a private message.
- Option+Delete deletes the previous word. The Keys tab can also announce
  which word you deleted.

The Speech tab offers automatic speech, VoiceOver, or a macOS system voice.
The Notifications tab offers desktop notifications, Dock attention and an
option to keep the app running in the Dock after you close the window.


## PART ONE: LEARNING IT


### YOUR FIRST FIVE MINUTES

1. Start the program. On Windows, run the installer or open SimpleIRC.exe
   from the release zip. On macOS, unzip the archive for your Mac and open
   SimpleIRC.app. For a source checkout on either platform, follow the
   [source setup](README.md#run-from-source) and run `python main.py`.

2. Choose your nickname. The program asks for the name people will see you
   as. Type one, such as your first name and a number, and press Enter. If
   the name is already taken on the network, you are told, and given another.

3. Choose a network. A list of IRC networks comes up, each with a few words
   about it. Arrow down to one and press Enter. Libera.Chat is a good place to
   start. To use a server that is not in the list, press Enter on the first
   line, "Add your own server", and type its name and address.

4. Choose a channel. A channel is a room for one subject, and its name starts
   with #. The program offers the network's own help channel, such as
   #libera. Press Enter to take it. In a few seconds you hear that you are
   connected, then that you have joined.

5. Listen. Everything people say in the channel is spoken as it arrives. If
   it is too much at once, Alt+S stops the speaking, and Alt+S again starts it.

6. Say hello. You are in the typing box. Type  hello  and press Enter. Your
   message goes to everyone in the channel.

7. Hear it again. Control+1 says the newest message again, Control+2 the one
   before it, up to Control+9. To go through everything slowly, press Alt+M
   for the message list and arrow up and down; Alt+T brings you back to the
   typing box.

8. Ask the program. F1 says the most useful keys. /help window shows the same
   help in a window, one sentence a line, to read with the arrow keys and
   search with Alt+S; Copy (Alt+C) copies a line, and Escape closes it. Tick
   "F1 and /help open the help in a window" (Window tab, Alt+4) to have F1 do
   that every time. Control+K finds anything the
   program can do: type a word or two, such as "join", arrow down, and press
   Enter.

To leave, press Alt+F4 on Windows or Command+Q on macOS. Next time it
connects you to the same place on its own.


### TALKING TO SOMEONE PRIVATELY

A private conversation is just you and one other person; nobody else in the
channel sees it.

1. Start it. Press Control+Shift+Q. The typing box now has "/query " in it.
   Type the person's nickname after it, and press Enter. You hear "Now
   talking privately with" and their name.

2. Talk. Everything you type now goes only to them. Their answers start with
   "Private message from" and their name, so you know it is just for you.

3. Go back to the channel. Type  /channel #libera  (or your channel's name)
   and press Enter. Part of the name is enough when only one of yours has
   it, such as /channel lib. Control+Shift+L tells you every channel and
   private conversation you have, and which one your typing goes to.

4. End it. Type  /close  in the private conversation, or press
   Control+Shift+X, then Enter.

When someone else writes to you privately, you hear it, with a sound, even if
you are talking in a channel. To answer, start a private conversation with
them as in step 1. If you missed it, Control+M lists every private message
and every time someone said your name, newest first; arrow to one and press
Enter to go there.

To send someone one quick message without starting a conversation, type
/msg, their nickname and the message, such as:  /msg bob thanks!

To say the same thing in every channel you are in on a server, type /amsg
and the message, such as:  /amsg back in 5 minutes
It goes to each channel, not to private conversations, and you hear "Sent to
3 channels."


### FINDING CHANNELS

Each network has thousands of channels. To find some about what you like:

1. Press F11. After a moment the network's list of channels comes up, and you
   are in a search box.

2. Type a word, such as  python  or  music . Only channels with that word in
   their name or their description stay in the list.

3. Press Down to go to the list. The busiest channels are first. Each says its
   name, how many people are in it, and what it is about.

4. Press Enter on one to join it. You are now talking there.

Some servers list made-up channels to someone who has just connected, such
as "Fake channel for confusing spambots", to stop spam bots, and the real
list only after a minute or two. These are left out, and you hear how many,
with a reminder to press Refresh from the server (Alt+R) a little later.

If you already know a channel's name, press Control+Shift+J, type the name
after "/join ", such as #python, and press Enter. To leave the channel you are
in, press Control+Shift+P and Enter.

To be put back in your channels each time you start the program, open
settings with Control+comma, and on the Servers tab choose your server and
Edit; its channels box lists them, separated by commas.


### MAKING IT QUIETER

A busy channel can speak more than you want to hear. From the smallest step
to the biggest:

- Hide the comings and goings. Control+E in a channel goes through: show
  every join, leave and nickname change; only those of people who talked
  recently; or none.

- Words that matter in one channel. Control+Shift+F6, or /channelwords and
  words separated by commas, adds words that count as mentions only in the
  channel you are in, such as your project's name in #work. They are heard in
  quiet mode and when a channel speaks only mentions. /channelwords says them,
  /channelwords remove and a word takes one away, and /channelwords off takes
  them all away.

- Quieten one channel. Control+Shift+B, in that channel, goes through: speak
  everything, only times someone says your name, or nothing. The messages are
  still there to read with Alt+M. /speak friends, typed, speaks only people
  on your friends list there, and messages that name you; Control+Shift+B
  goes on from it to everything. Control+Shift+9, or /speak toggle, flips the
  channel straight between silent and how it was before, in one key press.

- Quiet mode everywhere. Open settings with Control+comma. On the Speech tab,
  tick "Quiet mode" (Alt+Q there). Then only your name, private messages and
  important notices are spoken.

- Say less of long messages. /speakwords 40 says at most the first 40 words
  of a new message, then "and more". The message list has all of it, and
  Control+1 reads the latest in full. /speakwords off says all of it again.

- Quiet hours. /quiethours 22:00 7:00 makes it quiet by itself every day
  between those times: as quiet mode, and the sounds of ordinary messages and
  joins do not play either. Your name and private messages still get through.
  Times can be like 10pm and 7am too. /quiethours says the hours and whether
  it is quiet now, and /quiethours off takes them away.

- Stop speaking. Alt+S switches all speaking off, and on again.

- Fewer sounds. On the Sounds tab of settings you can switch sounds off, and
  Control+F7 and Control+F8 make them quieter and louder.

If someone is unkind, type /ignore and their nickname, such as /ignore bob.
You no longer hear or see them. /unignore bob undoes it. To ignore them
only for a while, add a time: /ignore bob 1h ignores bob for an hour, then
stops by itself (closing the program stops it too). If you only want
them quiet, /hush bob still shows bob's messages but does not speak them or
play their sound, unless bob mentions you; private messages from bob are
still spoken. That goes for bob's notices in a channel too (9.72). /hush on its own says who is hushed, and /unhush bob undoes it.
To hush them only for a while, add a time: /hush bob 30m hushes bob for 30
minutes, then they are spoken again by themselves (closing the program stops
it too).

To keep out a subject instead of a person, /hidewords spoiler, crypto hides
channel messages with any of those words, matched whole, in any case: they
are not shown or spoken. A message that mentions you, and a private message,
still are. Control+J leaves them out too (9.68.3). /hidewords says the words, and
/hidewords off stops.
"The reading keys skip messages /hidewords hides" (Keys tab, Alt+6), off at
first: without it, the reading keys still read them.

/last bob says what bob last said, where, and how long ago, looking on the
server you are on first. /lastgo bob goes there: to that channel, with your
reading place on bob's message, so the reading keys go on from there;
Alt+Shift+Z goes back. /seen bob says when bob was last around and what
they did: joined, left, quit, spoke, or changed nickname; and which of your
channels they are in now. /stats says how busy the channel you are in has
been since the program started: how many messages, from how many people, and
the three who said the most.

To quieten a channel for a while, /snooze 30m speaks only messages that
mention you in the channel you are in, for 30 minutes (up to a day); then it
speaks as before by itself. /snooze says whether it is snoozed and until
when, and /snooze off wakes it now. Unlike /speak, it is not kept.


### CHECKING AND FIXING WHAT YOU TYPE

Alt+Shift+L, or /length, says how many characters are in the typing box and
how many more fit before the message is sent in two parts.

To fix a typo in what you just sent, /fix teh the sends "*the" to the same
place, the usual way to correct a word on IRC. It checks that your last
message there had "teh" in it; /fix the sends "*the" without checking.

To have a typo you often make fixed before it is sent, /autofix teh = the
changes teh to the in every message you send, matched whole, so "tehran" is
left alone; "Teh" becomes "The". /autofix on its own lists your fixes, and
/autofix remove teh takes one away. Commands are left as you typed them,
but actions, with /me or Shift+Enter, are fixed too. An action never gets
the capital letter the Keys tab can add, as it follows your name.

Alt+Shift+Q, or /cite, puts the message you are on in the message list, or
else the newest one where you are, in the typing box in quotes, so you can
answer it with its words in front.


### WHERE YOU ARE, AND WHO IS TALKING

/active says who has spoken in the channel you are in during the last 10
minutes, and how many messages each, busiest first. /active 1h looks back an
hour.

Alt+Shift+W, or /where, says where you are: the channel or conversation, its
server, how many people are in it, and anything you set for it, such as
snoozed, what is spoken, a note, or a favourite.

/oldtopic says what the topic of the channel you are in was before it last
changed, who changed it, and how long ago.

/topics lists every topic the channel you are in has had since you joined,
newest first, with who set each one and how long ago, such as "bob, 3
minutes ago: Welcome". The one it had when you joined is last. Enter on
one copies it.


### FOLLOWING ONE PERSON, AND YOUR MENTIONS

To follow one person in a busy channel, Alt+Shift+Up goes to the message
before from the same person as the message you are on, and Alt+Shift+Down
to the one after; if you are on none, it starts from the newest. They share
your place with Alt+Shift+Left and Right, so you can step to someone with
those, then follow them. /follow and /follow next do the same.

Alt+Shift+Home jumps to the oldest message from other people that is kept,
and Alt+Shift+End to the newest; Alt+Shift+Left and Right then go on from
there. /oldest and /newest do the same.

Control+Shift+Page Up goes to the message before the one you are on that
names you, or is private, and Control+Shift+Page Down to the one after. Your
place moves there, so Alt+Shift+Left and Right then read what was said
around it. /mentionback and /mentionnext do the same.


### READING BUFFERS

Reading buffers: every message is kept in one of six hidden buffers, so you
can read one sort at a time. Alt+End goes to the next buffer and Alt+Home to
the one before, saying its name and how many are new. Alt+Shift+Left reads
the message before, and Alt+Shift+Right the one after, in the buffer you are
in, and every other reading key works there too. Each buffer keeps your place in it. In order, they are:
- Chat: the channel or conversation you are in now. Each channel keeps its
  own place.
- Mentions: messages in any channel that name you. These are in Chat too.
- Private messages, from everyone.
- Services: NickServ, ChanServ and the like.
- Bots: messages from bots, on servers that mark them; notices; and messages
  from the people and in the channels you name, #idlerpg at first.
- Members: people joining, leaving, quitting and changing their name.

To go straight to one, type /buffer and chat, mentions, private, services,
bots or members. /buffer back, next, earlier and later do what the four keys
do, and /buffer on its own says which you are in and what is in each. Each
kind keeps its newest 1000 messages.

Your own messages are not in the buffers at first. To have them in Chat and
Private messages, in order with what people said to you, tick "Show my own
messages in the Chat and Private messages buffers" on the Buffers tab
(Alt+M), or type /buffer mine on; /buffer mine off takes them out, and
/buffer mine says which. It counts from then on, and leaves out what you send
to services and bots. Every key that reads the buffer reads them, Control+1 to
9 on the number row too.

Control+Up and Down are not one of the buffers: they go through everything
printed, from every channel, your own messages and the server's lines too.
"Everything printed" on the Reading keys tab (Alt+R) turns them off, and only
them.

You can choose which keys read the buffer you are in (9.49.1): "Keys that read
the reading buffer you are in" on the Buffers tab (Alt+K), or /buffer keys and
one of these words:
- usual: Alt+Shift+Left and Right, and Control+1 to 0, with Control+Up and Down
  for everything printed. It starts like this.
- updown: only Control+Up and Down.
- leftright: only Alt+Shift+Left and Right.
- numbers: only Control+1 to 0.
- all: all three.
- none: none of them.
With leftright, numbers and none, Control+Up and Down are off too (9.49.4):
choosing them unticks "Everything printed", and you can tick it again if you
want it. With numbers or none, Alt+Shift and Up, Down, Home and End go off as
well; /follow, /oldest and /newest still work.
/buffer keys on its own says which. With updown or all, Control+Up and Down
read the buffer in place of everything printed; the message list (Alt+M) still
has that. /buffer earlier and later, and /repeat 1, work whatever you choose.

/bots add helperbot puts someone, or a channel, in the Bots buffer, and
/bots remove helperbot takes them out. Settings has the same list, on the
Buffers tab (Alt+N).

Messages from bots and services are in the message list too, at first. To
have them only in their own buffers, type /bots on, or tick it on the Buffers
tab (Alt+V). Then they are not in the message list, the separate
windows or tabs, Control+Up and Down, your mentions (Control+M and Control+0), the
unread messages Control+J goes to, or /peek, even if they mention you. Your
chat logs on disk, if you keep them, still have them, and so do commands that
look someone up, such as /last. /bots off puts new ones back.

They are spoken as they arrive. /bots quiet stops that, and their sounds,
except for messages that mention you and notices sent to you alone; /bots
aloud brings it back. /bots on its own says how everything is set.

The settings for the buffers have their own tab in Settings, Buffers (9.49.1).
/settings buffers opens Settings there, and it is in Control+K too, under
Settings tabs.

Copy and paste with Control+1 to 9 and Control+0: on the Buffers tab,
"Control+1 to 0: twice quickly copies the message, three times puts it in the
typing box" (Alt+B), off at first. Press Control+1 once to hear the newest
message in the buffer you are in, twice quickly to copy it, and three times to
put its words in the typing box. Control+0 does the same for your last
mention. /repeat copy 1 and /repeat paste 1 always work. For the message your
reading place is on, Alt+Shift+E copies it and Control+F9 puts its words in
the typing box, in every buffer.


### JUMPING TO THE MESSAGES YOU WANT

Alt+Shift+F5 and F6, or /questionback and /questionnext, do the same for
messages that end with a question mark, so you can find what people asked.
Alt+F3 and Alt+Shift+F3, or /askedback and /askednext, find only the
questions that name you or came privately, so you can answer them.
Control+F5, or /unanswered, says how many of them you have not answered yet,
and from whom: "2 questions to you not answered yet, from carol and dave."
One counts until you speak where it was asked.

The other way round, /myquestion is about the last question you asked in
the channel you are in: "No one has answered yet", or who answered by
starting a message with your name, which becomes your reading place.

Shift+F1, or /talkers, says who spoke after the message you are on, busiest
first: "Since here: bob 5, carol 3." It helps you choose whether to read on.

Alt+Shift+F1 and F2, or /linkback and /linknext, do the same for messages
with a web address in them. Alt+Shift+U then opens it.

Control+Shift+F1 and F2, or /friendback and /friendnext, do the same for
messages from people on your friends list.

Control+Shift+F4 and F5, or /opback and /opnext, do the same for messages
from the channel's operators, such as rules and announcements.

Shift+F7 and F8, or /firstback and /firstnext, do the same for the first
thing each person has said since the program started, such as a newcomer's
hello.

Shift+F5 and F6, or /tenback and /tennext, move your reading place 10
messages back or on, to skim a long stretch quickly.

Alt+F5 and F6, or /actionback and /actionnext, do the same for actions,
such as "* bob waves". Alt+F7 and F8, or /longback and /longnext, do the
same for messages longer than 200 letters, where the real content often is.

Alt+F1 and F2, or /mineback and /minenext, step through the messages you
sent, to check how you worded something. Your own messages are kept among
all the printed lines, so Control+Up and Down go on from there.

On Linux with GNOME, some keys above belong to the desktop. Use /keys to hear
the current keys, or /keyhelp to try them safely. The Linux defaults are:
Control+Alt+M for the later message you sent; Control+Alt+A for the later
action; Control+Alt+B and Control+Alt+N for earlier and later long messages;
Control+Alt+Q for the later question; Control+Alt+U for /unignore. These
replacements only affect Linux. Windows and Mac keep the keys described above.

Alt+F11 and F12, or /gapback and /gapnext, step through the messages that
came after 10 minutes or more of quiet in their channel or conversation,
where a new conversation often starts.

Control+F1 and Control+F3, or /toback and /tonext, step through the
messages that start with the name of whoever sent the message you are on,
such as "bob: yes", to follow what people said back to them. They keep
following that person as you go.

Control+Shift+F3, or /sincemine, goes to the first message after the last
thing you said in the channel or conversation you are in: "3 since you last
spoke. bob: I agree". Alt+Shift+Right then reads on.

Alt+Shift+F8, or /speakernext, skips the rest of the messages in a row from
the person you are on, to where someone else starts talking. Alt+Shift+F7,
or /speakerback, goes back to where the person before started.

Alt+Shift+H, or /position, says where you are reading: "Message 12 of 40,
from bob, 14:05:32, 3 minutes ago." After Control+Up or Down it counts lines
instead.


### ACTING ON THE MESSAGE YOU ARE READING

These act on the message your reading place is on (the one Alt+Shift+Left
and Right reached), or the newest if you have not stepped back:
- Alt+Shift+X, or /mark, marks it; Alt+Shift+J, or /gomark, goes back to it
  later, and Alt+Shift+Left and Right go on from there.
- Alt+Shift+Y, or /answerthis, puts "bob: " in the typing box for whoever
  sent it, so you can answer. It is sent where you are typing.
- Alt+Shift+E, or /copythis, copies it.
  To copy any line at all, such as a message from the server, go to it in the
  message list (Alt+M) and press Control+C, or use Copy this line in the
  list's Applications key menu. /copyline does the same.
- Control+F9, or /usethis, puts its words in the typing box, without who
  said them, to send on or change. What you had typed is kept: Up brings
  it back.
- Alt+F9, or /jointhis, joins the channel it names, such as "come to
  #python-help". If it names several, you hear them, and the first is joined.
- Shift+F9, or /namethis, puts the name of whoever sent it where the cursor
  is in the typing box, partway through what you are typing.
- Shift+F4, or /answered: on a message starting with a name, such as
  "carol: bob: yes", goes to bob's last message before it, the one it answers.
- Control+Shift+F11, or /answeredby, goes the other way: to the next message
  that starts with the name of whoever sent this one, such as "erin: carol:
  yes" after carol's question.
- Control+Shift+1 and 2, or /betweenback and /betweennext: on a message such
  as "erin: carol: yes", step through only erin's and carol's messages in
  that channel, skipping everyone else, to follow their conversation.
- Alt+Shift+U, or /openthis, opens its link in your browser, with the same
  checks as Control+L. If it has more than one, /openthis 2 opens the second.
- Control+Shift+3, or /linkthis, puts its link in the typing box, where the
  cursor is, to share or talk about; /linkthis 2 puts its second link.
- Alt+Shift+V, or /aboutthis, tells you about whoever sent it: whether they
  are still in the channel, and how many of the kept messages are theirs;
  then your note about them and their own voice, if they have them. It
  starts with "bob is marked away" when the server says they are, and says
  when they joined the channel, if the program saw them join.
- Alt+Shift+F9, or /privatethis, talks privately with whoever sent it, on
  its server.
- Alt+Shift+F11 puts /forwardthis in the typing box: add a name and press
  Enter, and the message goes to them privately, as "carol said in #python:
  are you there?"


### READING ON, AND GOING BACK

Alt+Shift+G, or /readon, reads every message after the one you are on, up
to the newest, one after another; any key stops it. Your place ends on the
newest.

/ago and how long, such as /ago 10m or /ago 1h, moves your reading place to
the first message from that long ago, and Alt+Shift+Left and Right go on
from there. /ago at and a time of day, such as /ago at 14:00 or /ago at
3pm, goes to the first message from then; a time still to come today means
yesterday.

Alt+Shift+Z, or /return, goes back to where you were reading before a jump
(Alt+Shift+Home or End, Alt+Shift+J, Control+Shift+Page Up or Down, or
/ago). Press it again to go back to where the jump took you.

Alt+Shift+Enter, or /gothere, takes you to the channel or conversation the
message you are on came from, so you can type there. On the Keys tab,
"Alt+Shift+Y answers in the message's own channel" (Alt+Y), off at first,
makes Alt+Shift+Y go there too before it puts the name in the typing box.

The reading keys work in the reading buffer you are in, explained above. In
Chat, that is the channel or conversation you are in, and each channel keeps
your place.

More choices for the reading keys, on the Reading keys tab, all off at first:
- "The message list follows the reading keys" (Alt+F): the message you hear
  is selected in the message list (Alt+M), so the keys for the line you are
  on there, such as reacting or saving, act on it.
- "Say how many messages came while I was reading back" (Alt+W): stepping
  past the newest says "End of messages. 3 came while you were reading."
- "Keep bots, services and notices out of the message list, only in their
  reading buffers" (Alt+V), and "Do not speak bots, services and notices as
  they arrive; mentions still are" (Alt+U): as /bots on and /bots quiet, above.
- "The reading keys say how long ago each message came" (Alt+G): you hear
  "bob: hi. 5 minutes ago."
- "The reading keys skip very short messages, such as ok and lol" (Alt+O):
  messages of 3 characters or fewer are passed over.
- "Do not speak new messages while I am reading back; mentions still are"
  (Alt+D): while your reading place is on an older message, new messages
  are shown but not spoken. Messages that name you, and private messages,
  still are. Stepping past the newest says how many came.
- "Control+J goes to the first unread message, to read on at my own pace"
  (Alt+J): Control+J puts your reading place on the first new message where
  it takes you, and says it, instead of reading them all. Alt+Shift+Right
  then reads on.
- "The reading keys say exactly where each message is, such as 12 of 40"
  (Alt+X): you hear "bob: hi. 12 of 40." With "how long ago" ticked too,
  both are said.
- "The reading keys skip people I hushed with /hush" (Alt+Q): their
  messages are passed over, as well as not being spoken when they come.
- "The reading keys say a quiet of 10 minutes or more before a message"
  (Alt+3): you hear "dave: anyone around?. After 39 minutes of quiet."


### HANDY COMMANDS FOR CHANNELS AND PEOPLE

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


### CHOICES FOR TYPING AND SENDING

On the Speech tab, "Say /me actions without the star" (Alt+K) says
"* bob waves" as "bob waves". The star is still shown. It is off at first.

On the Keys tab, "Tab finishes commands as well as names" (Alt+C) finishes
/jo to /join when you press Tab; Tab again gives the next command starting
the same. It is off at first.

Three more Keys tab choices for the typing box, all off at first:
- "Tab finishes channel names too" (Alt+N): #py and Tab gives #python, from
  the channels you are in first, then the ones /list found. Tab again gives
  the next.
- "Tab finishes long words people used in the channel" (Alt+7): kubern and
  Tab gives kubernetes, from words of 5 letters or more said in the channel
  you are in, newest first, once you have typed 3 letters. Names come first.
- "Escape empties the typing box" (Alt+E): what you had typed is not lost:
  Up brings it back.
- "Warn when I address someone who is not in the channel" (Alt+A): after you
  send "bob: hi", you hear "bob is not in #test." if bob has been seen on the
  server but is not in the channel now. The message is still sent.

"Suggest the closest command when I mistype one" (Keys tab, Alt+M), off at
first: /jion says "Unknown command /jion. Did you mean /join?" When two are
close, you hear both. Nothing is run for you; type it again.

"Ask before sending a message that looks like a command without its slash"
(Keys tab, Alt+S), off at first: send "join #python" and you hear "That
looks like the /join command. Press Enter again to send it as a message."
It stays in the typing box, so you can put the slash in front instead. It
asks when the first word is a command on its own or before a channel name,
and for msg, nick, query, whois and notice before anything.

Two more Keys tab choices for sending, both off at first:
- "Put a message a channel refuses back in the typing box" (Alt+U): when a
  channel will not take your message, for example because only people with
  voice may talk, you hear "#python did not take your message: Cannot send
  to channel. It is back in the typing box." If you have typed something
  else since, it is left alone, and Up brings the message back.
- "Ask before sending a message that goes in several parts" (Alt+V): a
  message too long for one line says "That will be sent in 3 parts. Press
  Enter again to send it." It stays in the typing box until you do.

"Ask before sending the same message twice in a row" (Keys tab, Alt+2), off
at first: sending exactly what you just sent in the same place says "You
just sent that. Press Enter again to send it again."

"Control+Backspace deletes the word before the cursor" (Keys tab, Alt+4),
off at first: you hear "Deleted friend." Left off, Windows puts an
invisible character in the box instead, as before. On macOS, the Keys tab
offers "Option+Delete speaks the word it deletes."

"Enter in an empty typing box reads the next message" (Keys tab, Alt+5), off
at first: with nothing typed, Enter reads on as Alt+Shift+Right does, so you
can read on with one key without leaving the typing box.

"Shift+Enter sends what I typed as an action, as /me does" (Keys tab,
Alt+I), off at first: type "waves" and press Shift+Enter, and it goes out
as "* Apple waves". A line starting with / is left alone. Lines you kept with
Control+Enter go first, as messages (9.72).

"Wait before sending a message (3 seconds, or /sendwait), so Escape can take
it back" (Keys tab, Alt+9), off at first: Enter says "Sending. Escape takes
it back.", and the message goes 3 seconds later. /sendwait 5 makes it 5
seconds, from 1 to 10, and /sendwait on its own says how long. Escape, or /takeback, puts it back in the
typing box instead. Pressing Enter on another message sends the waiting one
at once. Commands, starting with /, are never kept waiting. If you move to
another channel before it goes, it is not sent, and comes back to the typing
box.

"Start the messages I send with a capital letter" (Keys tab, Alt+1), off at
first: "hello all" goes out as "Hello all". A message that starts with a web
address is left alone.

"Ask before sending in a channel of more than 500 people" (Keys tab,
Alt+Z), off at first: you hear "#python has 1500 people. Press Enter again
to send it." It stays in the typing box until you do.


### MORE SPEECH CHOICES, COUNTING AND THE CLOCK

Alt+Shift+B, or /back, goes back to the channel or conversation you were in
just before this one. Press it again and you are back where you started, so
it switches between two places.

On the Speech tab, "Say long runs of one letter shorter" (Alt+X) says
"loooool" as "lool" and "!!!!!!" as "!!": four or more of one letter or
mark are said as two. Numbers are left alone, and the message is still
shown as written. It is off at first.

Also on the Speech tab, "Say words written in capitals in ordinary letters,
such as I AM SO HAPPY" (Alt+8), off at first: two or more words in a row in
capitals are said in small letters, so NVDA does not spell short ones out.
A single word, such as USB, is left alone, and the message is still shown
as written.

Also on the Speech tab, "Say a name only once when the same person sends
several messages in a row" (Alt+Z), off at first. With it ticked, you hear
"carol: hi", then just "how are you" and "still me" while carol goes on
in the same place. The name comes back as soon as someone else speaks, or
anything else is shown, such as someone joining. /me actions always say
the name, and the messages are still shown with it.

"Say a channel's name only when it changes" (Speech tab, Alt+6), off at
first, does the same for channels: in several channels, you hear "python,
bob: hi", then just "carol: yes" while messages stay in #python. The name
comes back when a message comes from another channel or something else is
said. The message list still shows it every time.

/topicwho says who set the topic of the channel you are in, and how long
ago, as the server told it when you joined, or as you saw it change.

/count and a word, such as /count apple, says how many times the word came
up in the latest messages in the channel you are in (up to 200, since the
program started), and who said it most. Whole words only: pineapple is not
apple.

/stopwatch starts a stopwatch. /stopwatch again says how long it has run,
and /stopwatch stop says how long and stops it.

Alt+Shift+T, or /clock, says the time and date, such as "3:42 PM, Thursday
10 December".

/until and a time, such as /until 17:00, /until 5pm or /until 5:30 pm, says
how long until then: "2 hours and 15 minutes until 5:00 PM", or "tomorrow"
if that time has passed today. /until on its own says how long until
midnight.


### YOUR TO-DO LIST

/todo and words, such as /todo buy milk, adds them to a to-do list of your
own, kept between runs. /todo on its own reads the list, numbered: "2 things
to do: 1, buy milk; 2, call the bank." /todo done 1 crosses off number 1,
and /todo done all empties the list. It holds up to 50. Alt+Shift+D reads
the list, the same as /todo.


### CONVERTING UNITS

/convert 5 km to miles says "5 kilometres is 3.11 miles", with no internet.
It knows length (mm, cm, m, km, inches, feet, yards, miles), weight (mg, g,
kg, tonnes, ounces, pounds, stone), volume (ml, cl, litres, teaspoons,
tablespoons, fluid ounces, cups, pints, quarts, gallons; the US ones), speed
(m/s, km/h, mph, knots) and temperature (c, f, k). Short or long names both
work, and "in" as well as "to": /convert 70 f in c. For decimals use a full stop or a comma: 1.5, 1,5 and
0,125. But 1,125 means one thousand one hundred and twenty-five.


### BATTERY AND THE COMPUTER'S VOLUME

/battery says your battery level and whether it is charging, such as
"Battery 64 percent, charging", and how long is left when the system reports it. A
computer with no battery says so.

/volume says the whole computer's volume, out of 100, and whether it is
muted. /volume 40 sets it to 40, /volume up and /volume down change it by
10, and /volume mute turns the sound off, or back on. This is the volume of
your speakers or headphones, for everything: the volume of this program's
own sounds is /soundvolume. On Linux (9.55) it asks PipeWire or PulseAudio,
which nearly every desktop has; if neither is there, /volume says so.


### SLAP

/slap bob sends the old IRC joke to the channel you are in, as an action:
"* Apple slaps bob around a bit with a large trout". /slap words and your
own words changes it, such as /slap words gives {nick} a cookie: {nick} is
where the name goes, or else it goes at the end. /slap words on its own
says the words, and /slap words off goes back to the trout.


### THE COMPUTER, A COIN, AND THE WI-FI

/pc says how long the computer has been on since it last started, how much
of its memory is used, and how much space is free on the system drive: "On for 3 days and 4 hours, since it last started. Memory 62 percent
used, of 16 GB. Drive C has 120 GB free, of 476 GB."

/pcuptime says only how long it has been on: "The computer has been on for
3 days and 4 hours."

/flip tosses a coin and says heads or tails, just to you. /flip send sends
it to the channel, as /roll send does: "flipped a coin: heads".

/wifi says which Wi-Fi network you are on and how strong its signal is:
"Connected to HomeNet, signal 84 percent." On a cable, or with no Wi-Fi,
it says you are not on Wi-Fi. Newer Windows only tells programs the network
with location turned on for apps; if it is off, /wifi says where to turn
it on. On macOS, /wifi reports signal in dBm. macOS may withhold the network name.
On Linux (9.55), /wifi asks NetworkManager, which most desktops use, and says
the signal in percent; without NetworkManager it says so. It only asks: it
never searches for networks or changes anything.


### TIME, DATES AND A FOCUS TIMER

With "Say the time every hour" ticked on the Notifications tab of settings
(Alt+T there, off at first), the program says the time on the hour: "It is
3 PM." It stays quiet in your quiet hours and in quiet mode.

/days 25 dec says how many days until then: "15 days until Friday 25
December, or 2 weeks and 1 day." A date already gone this year means next
year's, and 29 feb means the next leap year's. Dec 25, 25/12 (day first) and 25 december 2027 work too, and /days
on its own counts to the end of the year.

/pomodoro start is a focus timer: 25 minutes of work, then a 5-minute
break, again and again, with the notify sound and a word at each change.
/pomodoro 50 10 uses your own minutes. /pomodoro on its own says how long
is left and how many rounds are done, and /pomodoro stop ends it.

/breathe is a calm breathing guide for one minute: it says "Breathe in",
"Hold" and "Breathe out", 4 seconds each, and "Done. Well breathed." at
the end. /breathe 3 goes on for three minutes (up to 10), and /breathe stop
ends it early.


### WHAT TIME IT IS FOR SOMEONE

/theirtime bob London saves where bob is. After that, /theirtime bob says
"For bob in London it is 9:40 PM, Tuesday, 11 hours behind you." Alt+Shift+0,
or /theirtime this, says it for whoever sent the message you are on.

If a place is not known, use the nearest big city, or hours from UTC, such as
/theirtime bob +5:30. Cities follow summer time by themselves; hours from UTC
do not. /theirtime on its own says everyone's on the server you are on, and
/theirtime bob off forgets bob's. /theirtime Paris says the time in a city.

It is worked out on your computer: bob is not asked, and need not be online.
/time is different: it asks the person's own program.


### BIRTHDAYS

/birthday bob 3 march saves bob's birthday; march 3 and 3/3 (day first) work
too. A name can be several words, such as Aunt Mary, and need not be anyone
on IRC. Control+Shift+Enter, or /birthday on its own, says them all, the next
one first. /birthday bob says one, and /birthday bob off forgets it.

On the day, you hear "Today is bob's birthday." each time the program starts,
or just after midnight if it is running. In your quiet hours it waits until
they are over. Nothing is sent to anyone.


### COUNTING VOTES

/poll tea, coffee counts votes in the channel you are in: from 2 to 9
choices, with commas between. Nothing is sent, so ask your question yourself.

A message is a vote when it names just one of the choices, or is only its
number, such as 2 for coffee. "Not tea" names tea, so it counts as a vote for
it. Each person has one vote: if they change their mind, the newest counts.
Your own messages are not counted.

Control+S, or /poll, says the score: "Votes in #test: tea 3, coffee 1. 4
votes." /poll send sends the score to the channel, and /poll stop says it and
ends the poll. There is one poll at a time, and closing the program ends it.


### YOUR CLAUDE USAGE, FOR PEOPLE WHO ASK

If you use Claude Code with the plain-usage mod, people can ask how much of your
Claude allowance you have used. Off at first. To turn it on:

1. In the plain-usage mod's settings, turn on "Save the figures for other
   programs", then let Claude answer once.
2. In Simple IRC, type /claudeusage on, or tick "Tell people who type !usage
   how much of my Claude allowance is used" on the Privacy tab (Alt+U there).

Then anyone who types !usage in a channel you are in, or to you privately, is
told, in a notice only they see: "Claude usage: 38 percent of this week's
allowance used, resets in 1 day and 3 hours." You see quietly who asked. Each
person gets one answer a minute at most, and people you ignore get none.

Alt+Shift+F12, or /claudeusage, says it to you. /claudeusage off stops
answering. /claudeusage send tells the channel you are in: "Claude: apple has used
75 percent of the five-hour allowance, which resets at 3 PM on Wednesday
16 December, UTC+11", and the same for the week. That is your own time, so
people there can tell roughly where you live; answers to !usage do not say it.

You can also type it with a space: /claude usage send is the same as
/claudeusage send, and so on for the others.

Figures more than 10 minutes old are said with their age. Only these percentages and times are ever sent.

You can ask other people too. /claudeusage bob asks bob privately, and
/claudeusage ask, or typing !usage, asks everyone in the channel. Answers are
spoken: "Notice from bob: Claude usage: 12 percent of this week's allowance
used." Only people who use Claude Code with the plain-usage mod, and Simple IRC
9.44.1 or newer with /claudeusage on, can answer. Nobody else's program does, so
no answer may just mean bob has not set it up.

To help people get the plain-usage mod, /claudeusage link says in the channel
where it is and how to install it. To let them ask, type /claudeusage link on,
or tick "Tell people who type !plainusage where to get the plain-usage mod" on
the Privacy tab (Alt+P there). Then anyone who types !plainusage, in a channel
or to you privately, is told in a notice only they see, once a minute at most.
Off at first, and apart from !usage; /claudeusage link off stops it.


### COUNTDOWN, MOON AND MORSE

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


### NOW PLAYING

/nowplaying, or /np, says in the channel you are in what you are playing,
as an action, such as "* Apple is listening to Song by Artist on YouTube".
On Windows it works with players that publish a system media session,
including Spotify, VLC and browsers. On macOS it reads Music, Spotify and
playing VLC tracks through Automation. Both versions can read FastPlay's
track title and playback status from its main window. Keep that window
available and turn on FastPlay's "Show track name in window title" option.
On Linux (9.54) it works with players that tell the desktop what they play
(MPRIS), which most do: Firefox, Chrome, Chromium, Spotify, VLC, Rhythmbox,
Elisa and others. /media controls the same player, and the media keys below
work there too. Nothing has to be installed.

On Windows, enable "Read the FastPlay window for playback reporting" on
Simple IRC's Notifications tab. This is off until you turn it on. It applies
both to /nowplaying and to song change announcements. On macOS, allow
Simple IRC in System Settings, Privacy & Security, Accessibility. For a
source run, macOS may list Terminal or Python there.

On macOS, Simple IRC can also check open media tabs in Safari, Chrome, Edge,
Brave, Vivaldi and Opera. It checks YouTube, YouTube Music, Deezer, Amazon
Music, Spotify, Apple Music, Tidal, SoundCloud, Bandcamp, Twitch, and Vimeo.
Allow the browser under macOS Automation when asked. In Safari, enable
"Allow JavaScript from Apple Events" in the developer settings. In
Chrome and compatible browsers, look under View, Developer for the same
option. Simple IRC checks a tab's playback state and media metadata. A site
that hides its player or provides no usable title may have nothing to report.

Only playing media is shared. FastPlay, VLC on macOS, and the Mac browser
integration provide playback reporting. On macOS, /media commands control
Music and Spotify.

Alt+Shift+N, or /nowplaying me, just tells you what is playing, and where,
and sends nothing. Nothing about what you play ever leaves your computer
unless you type /nowplaying or press Alt+comma.

Alt+comma, or /nowplaying link, does the same as /nowplaying and adds a link,
so others can open what you are playing. /np link is the short way. The link is
to the song or video itself for YouTube, YouTube Music, SoundCloud, Bandcamp,
Twitch and Vimeo in a browser, and on a Mac for the Spotify app too. On Windows
the song's tab must be the one showing in its browser window; the window can be
minimised or behind others.

When the link cannot be found, as with the Spotify app on Windows, you send a
YouTube search for the song instead, and the message says it is a search. Only
the part of an address that names the song is sent, never your playlist or any
other page you have open. An unlisted video's link is sent like any other.

/nowplaying words and your own words changes what it says instead of "is
listening to", such as /nowplaying words is jamming to. Put {song} where
the song goes if it is not at the end: /nowplaying words plays {song} loud.
/nowplaying words on its own says the words; /nowplaying words off goes back.

With "Tell me when the song playing changes" ticked on the Notifications
tab of settings (Alt+P there, off at first), the program looks every 5
seconds and tells you when a new song or video starts: "Now playing: Song
by Artist, on Spotify." It only tells you, and sends nothing. The same song
going on again after a pause is not said.

Control your player without leaving the chat. On macOS, these commands
control Music or Spotify when either is running:

    Alt+Shift+K             play or pause (/media pause)
    Alt+Shift+Page Down     the next song (/media next)
    Alt+Shift+Page Up       the song before (/media back)
After each you hear what is playing now.

/media shuffle turns shuffle on or off, and /media repeat goes from repeat
off, to repeat all, to repeat this song, and back to off. You hear how it is
set now, read back from the player, and it is in the message list too. Not every player lets other programs change these: YouTube in a
browser does not, and some music players may not. When one does not, you
hear so.

/media shuffle on and /media shuffle off set shuffle however it was before, and
/media shuffle status only says how it is set. What you hear about shuffle is
read back from the player, and is in the message list too. Only you see it.

/songs says the last 10 songs heard since the program started, newest
first, each with how long ago, so you can find one after it has finished.
A song is kept when /nowplaying, /media, or "Tell me when the song playing
changes" hears it.

/media where says how far through the song or video you are: "1:23 of
3:45, playing in Spotify." /media forward 30s jumps ahead 30 seconds, and
/media rewind 30s jumps back; on their own they jump 10 seconds, and 1m is
a minute. After a jump you hear where you are now. A player that does not
say how long a song is cannot jump, and you hear so. Alt+Shift+I says where
you are, the same as /media where.

/media sleep 30m pauses your player after 30 minutes, for falling asleep to
music; 1h is an hour. /media sleep on its own says how long is left, and
/media sleep off stops it. When the time is up it only pauses: a player
already paused stays paused.

Up and Down in the typing box bring back what you typed before. On the Keys
tab of Settings, "Up and Down in the typing box bring back only what I typed
in the channel I am in" (Alt+T) keeps a list for each channel instead.
"Remember what I typed after the program closes, for Up and Down" (Keys
tab, Alt+0), off at first, keeps the last 100 lines for next time.
Commands that can carry a password or a private message, such as /msg,
/tell, /reply, /nickserv, /identify, /join, /mode and /quote, are never
kept, nor is any line with the word password in it, nor anything typed in a
private conversation, a direct chat, or a conversation with NickServ or
another service (9.68.6), however it was sent or cleared. Untick it and the kept lines are forgotten
when you close the program.

That is all you need to start. Part two explains each of these in more
detail, and everything else the program can do.


## PART TWO: EVERYTHING IN DETAIL


### STARTING IT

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
follow the [source setup](README.md#run-from-source) and run `python main.py`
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


### ON LINUX, WITH ORCA OR CTHULHU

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


### THE WINDOW

There are two places to be:

    Alt+M      the message list: everything that has happened, newest at the bottom
    Alt+T      the typing box: type a message and press Enter to send it

A line starting with / is a command, such as /join #python. Anything else is a
message to the channel or person you are talking to.

New messages are spoken as they arrive. Alt+S turns that on and off, and it
is remembered next time (it is also in settings, on the Speech tab).
F1, or /help, says the most useful keys. /keys lists every key.

On Linux, /keys and /keyhelp list the GNOME-safe keys for this computer; the
Windows and Mac key examples below keep their usual defaults.

Key help: Control+Shift+6, or /keyhelp, turns it on. Then each key you press
says what it does, such as "Control+Shift+4: Put the name of whoever last
spoke here in the typing box", instead of doing it, like NVDA's own input
help (Insert+1). Escape, or Control+Shift+6 again, turns it off. Alt+F4
still closes the window.

/whatsnew says what is new in the version you have, from the release notes
that come with the program.

The commands for the older keys, to type instead (release 5.1):
- Reading: /speech (Alt+S) and /speakown (Alt+W) turn speaking on or off;
  /repeat 1 to 9 (Control+1 to 9) and /repeat mention (Control+0) repeat
  messages; /when (Control+T) says when the line you are on arrived.
- Finding: /find (Control+F), /findnext (F3) and /findprevious (Shift+F3).
- Moving: /jump (Control+J) goes to the first channel with new messages;
  /unread (Control+U) says which have them; /window next and /window previous
  (Control+Tab and Control+Shift+Tab), /window and a number (Alt+1 to 9) and
  /windows (Alt+0) for separate windows or tabs; /nextserver and /previousserver
  (Control+Page Down and Page Up), and /server and a name, for servers.
  With separate windows or tabs on, switching servers also switches to that server's
  current channel or status window. Control+1 to 9 and Control+0 follow the
  active server and channel too.
- Links: /links (Control+L) lists them, /copylink (Control+Shift+C) copies the
  newest, and /openlink (Control+Shift+O) opens it. Written with a space,
  /open link and /copy link do the same, as do /open and /copy on their own.
- Windows: /people (Control+N) lists who is in the channel, /settings opens
  settings, /logs opens the chat logs folder, and /soundpack (F6) lists the
  sound packs; /soundpack next changes to the next.
- Scripts: /scripts lists them, /load and /unload and a script's name, /reload
  (F5) loads them all again, /timers lists script timers (/timers off stops
  them), and /scriptraw lists the scripts you let send raw lines.

Control+K, or /actions, finds anything the program can do. Type a few words,
such as "sound louder" or "join", and the list below narrows to what matches,
each with its key, such as "Make the sound pack louder, Control+F8". Down
goes to the list; Enter does the one chosen (the first, until you choose
another). One that needs more, such as joining a channel, is put in the
typing box for you to finish. It is also in the File menu.

Since 9.25 the actions come in sections, such as Channels, Talking, People
and nicknames, Speech, Media controls and Sounds, each saying how many actions it has. They
start closed. Right arrow or Enter opens a section and Left closes it; Enter
on an action does it. Reading buffers (9.49) has everything for the six
buffers. Settings tabs (9.49.1) opens Settings on the tab you choose.
Media controls (9.48) has everything for your music
or video: play or pause, next, back, shuffle, repeat, the computer's volume,
the sleep timer and what is playing. Typing in the search box shows only the matches, with
their sections open. To have the old single list instead, tick "Show
Control+K's actions as one long list, not in sections" on the Window tab of
settings (Alt+0).

The settings window's tabs (9.26). The long tabs were split, so some
settings in this guide are now on a smaller tab than the one named:

- Speech details: what else is said, such as a channel waking up, emoji by
  name, /me without the star, links as their site, and formatting.
- Starting and closing: asking before closing, where the program starts,
  joining your channels again, keeping reminders, half-typed and typed text,
  and bouncers.
- Reading keys: what was on the Keys tab about the review and reading keys.
- Buffers (9.49.1): the reading buffers, bots and services, and Control+1 to 0.
- Typing: what was on the Keys tab about the typing box, plus spell checking.
- IRCv3 features: echo, replies, reactions, deleting, profiles, typing to
  you, sign-ins, invites, bots, and the other IRCv3 boxes.

Some pairs of checkboxes are one choice box now: Speak new messages (Speech
tab, Alt+S: all, quiet mode, or none); when someone starts typing (Speech
tab, Alt+1); Separate windows or tabs (Window tab, Alt+B: no, yes, or as tabs); Desktop
notifications (Notifications tab, Alt+D); and telling your channels you are
away (Away tab, Alt+N).

/fonts, or Fonts in the File menu, chooses the font and size of four parts
of the window: the message list, the people list, the typing box and the
windows list (or tabs). Each part says its font, or "usual font". Choose a
part, then "Choose font" (Alt+C) opens the font window, to pick the font,
style and size; Enter there uses it at once. "Default" (Alt+D) gives the
part the usual font back. Until you choose a font, nothing changes. This is
mostly for reading on screen: speech and braille are the same whatever the
font.

Control+Shift+Up and Control+Shift+Down make the text of those four parts
bigger or smaller, 2 points at a time, fonts you chose included; each says
the new size. /textsize bigger, /textsize smaller and /textsize normal do the
same, and /textsize on its own says the size. They are also in the File menu.

"Colours of the text" (Window tab, Alt+9), or /textcolours, gives those parts
strong colours: white on black, yellow on black, green on black, black on
white, or black on yellow. "Usual colours", the first choice, keeps the
system's own. /textcolours next goes to the next choice (also in the File menu),
/textcolours yellow on black chooses one, and /textcolours usual puts them back.
Windows' own contrast themes work too, without this.

On the screen (9.68.2): the message list scrolls down by itself, so the newest
message stays in sight. It never moves the cursor or the line you are on, and
it keeps still while the cursor is in the list or you have scrolled up to read.
Scrolling back down, sending a message or going to another window starts it
again. The words above each part grow with the text size, and the background
around the parts takes the colours you chose. The window opens as big as you
left it. None of this changes what a screen reader says.


### HEARING MESSAGES AGAIN

    Control+1 to 9          repeat the latest messages in the buffer you are in
                            (1 is the newest); if you choose, twice copies
                            and three times puts it in the typing box
    Alt+Home, Alt+End       the reading buffer before, or the next (/buffer back,
                            /buffer next)
    Alt+Shift+A             say the last thing said again (/sayagain)
    Alt+Shift+N             hear what is playing (/nowplaying me)
    Alt+comma               say in the channel what you are playing, with a
                            link (/nowplaying link)
    Alt+Shift+K             play or pause your player (/media pause)
    Alt+Shift+Page Down, Up the next or previous song (/media next, back)
    Alt+Shift+I             how far through the song (/media where)
    Alt+Shift+D             read your to-do list (/todo)
    Control+0               repeat the last time someone mentioned you
    Control+Up and Down     step through everything printed, without moving, or
                            the buffer you are in (/buffer keys updown)
    Alt+Shift+Left, Right   step through messages in the buffer you are in
                            (/buffer earlier, /buffer later)
    Alt+Shift+Up, Down      step through messages from the same person as
                            the one you are on (/follow, /follow next)
    Alt+Shift+Home, End     the oldest or newest message (/oldest, /newest)
    Control+Shift+Page Up, Page Down
                            step through messages that name you
                            (/mentionback, /mentionnext)
    Alt+Shift+F1, F2        step through messages with links (/linkback, /linknext)
    Control+Shift+F1, F2    step through messages from friends (/friendback, /friendnext)
    Control+Shift+F3        the first message since you last spoke here (/sincemine)
    Control+Shift+F4, F5    step through operators' messages (/opback, /opnext)
    Shift+F5, F6            10 messages back or on (/tenback, /tennext)
    Shift+F7, F8            each person's first message (/firstback, /firstnext)
    Alt+F1, F2              your own messages (/mineback, /minenext)
    Alt+F5, F6              actions, such as * bob waves (/actionback, /actionnext)
    Alt+F7, F8              long messages (/longback, /longnext)
    Alt+F11, F12            messages after 10 minutes of quiet (/gapback, /gapnext)
    Control+F1, F3          messages to whoever sent this one (/toback, /tonext)
    Alt+Shift+F5, F6        step through questions (/questionback, /questionnext)
    Alt+F3, Alt+Shift+F3    questions to you (/askedback, /askednext)
    Control+F5              the questions to you not answered yet (/unanswered)
    Shift+F1                who spoke since the message you are on (/talkers)
    Shift+F12               your note for whoever sent it (/notethis)
    Alt+Shift+0             what time it is for them (/theirtime this)
    Alt+Shift+F12           your Claude usage (/claudeusage)
    Alt+Shift+F7, F8        back or on to where someone else starts talking
                            (/speakerback, /speakernext)
    Alt+Shift+H             where you are reading (/position)
    Alt+Shift+X, J          mark the message you are on, go back to it
                            (/mark, /gomark)
    Alt+Shift+Y             answer whoever sent it (/answerthis)
    Alt+Shift+E             copy it (/copythis)
    Control+C               in the message list, copy the line you are on (/copyline)
    Control+F9              put its words in the typing box (/usethis)
    Alt+F9                  join the channel it names (/jointhis)
    Shift+F9                their name where you are typing (/namethis)
    Shift+F4                the message it answers (/answered)
    Control+Shift+F11       the next message answering it (/answeredby)
    Control+Shift+1, 2      back or on through two people's conversation
                            (/betweenback, /betweennext)
    Alt+Shift+U             open its link (/openthis)
    Control+Shift+3         its link to the typing box (/linkthis)
    Control+Shift+4         the last talker's name to the typing box (/namelast)
    Control+Shift+5         a message about this program (/shareclient)
    Control+Shift+6         key help: keys say what they do, Escape stops (/keyhelp)
    Control+Shift+7         the emoji list (/emoji)
    Alt+Shift+V             about whoever sent it (/aboutthis)
    Alt+Shift+F9            talk privately with whoever sent it (/privatethis)
    Alt+Shift+F11           pass it on to someone privately (/forwardthis name)
    Alt+Shift+G             read on from there to the newest (/readon)
    Alt+Shift+Z             back to where you were before a jump (/return)
    Alt+Shift+Enter         go to the channel it came from (/gothere)
                            (Control+Left and Right jump by word, as usual)
    Control+F               find in the messages; F3 and Shift+F3 find again
    Control+T               when the line you are on arrived
    Control+O               read your chat logs, newest first (/readlog); Enter
                            opens one, and Control+F there searches every log;
                            in its lists, Alt+T reads the line in full and Alt+P
                            or Control+C copies it
    Control+D               the misspelt words in what you have typed (/spell),
                            once spell checking is on (Speech tab); Control+D
                            again offers spellings for the word you are on,
                            Enter puts one in, Alt+A adds the word to yours
    Control+U               what is unread, and where
    Control+J               go to where there is something unread, and hear it
    Control+E               in a busy channel, go through: show all joins,
                            leaves and nickname changes; only those of people
                            who talked there in the last 10 minutes; or none
                            (/channelnoise; on its own it says which). Not on
                            "all", a netsplit is one line, "Netsplit: 43 people
                            left". Hidden lines are still there with
                            Control+Up and Down. "Joins, leaves and nickname
                            changes in every channel" (Speech details tab,
                            Alt+9) is what a channel shows until you press
                            Control+E there, and "Always hide these, in every
                            channel" (Alt+3) hides joins, leaves, quits or
                            nickname changes everywhere.
    Control+Enter           keep the line you typed and type the next; Enter
                            sends them all, one message each, and Escape throws
                            the kept lines away (/addline)
    Control+R               the channel's settings: its topic, its modes as
                            tick boxes (invite only, moderated, no messages
                            from outside, only operators change the topic,
                            secret), a key and a limit on people, and its bans,
                            exceptions and invite list with Remove buttons.
                            You can change them if you are an operator there;
                            nothing is sent until OK (/channelsettings)
    Control+B               in the typing box, start or end bold; you hear
                            "Bold on" or "Bold off" (/bold)
    Control+G               choose a colour for what you type next, from a
                            list, or end it (/colour red, /colour off)
    Control+M               what you missed: every mention and private message
                            since the program started, newest first, such as
                            "bob in #python, 3 minutes ago: Apple, are you
                            there?" Enter goes to that place and that line;
                            Alt+C clears the list (/missed; also in the File menu).
                            Alt+T goes to the message you are on in full, to read
                            word by word and copy part of; Alt+P, or Control+C
                            in the list, copies all of it and closes the window


### TALKING

    /join #channel          join a channel (Control+Shift+J starts it for you)
    F11                     find channels: the server's list, to search and join (/list)
    /part                   leave the channel you are in; /part #channel reason
                            leaves that one, and says why
                            (/close ends a private conversation)
    /channel name           talk in another channel you are in
    /msg name text          a private message
    /query name             talk privately with someone
    /me waves               an action: "* yourname waves"
    /nick newname           change your nickname
    /notice name text       a notice, to someone or a channel
    /topic                  say the channel's topic; /topic and words changes it
    /names                  say who is in the channel
    /invite name            invite someone to the channel you are in, or
                            /invite name channel to another one
    /kick name reason       remove someone, if you are an operator, or
                            /kick #channel name reason in another channel
    /channels               the channels you are in (Control+Shift+L)
    /servers                your servers (Control+Shift+S)
    /sharelink              copy a link to this server and channel, for a friend
    /addserver              add a server from a link you copied
    /history                ask the server for messages from before the ones
                            you have where you are talking, if it keeps them
                            (F9); again goes further back (9.68.4)
    /caps                   which IRCv3 abilities the server switched on
    /away reason            say you are away; /away on its own says you are back
                            (settings, Away tab: be marked away by yourself after
                            some minutes without using the computer, and back as
                            soon as you use it again, or while the computer is
                            locked, if you tick that; and, if you tick it there,
                            when you are back it says "While you were away: 3
                            mentions and 2 private messages. Control M to read
                            them.")
    Tab                     finish the nickname you have started typing; with
                            "Tab finishes commands" on the Keys tab, /jo to /join
    Up and Down             what you typed before

Control+Shift and a letter puts the start of a command in the typing box for
you to finish: J join, P part, M msg, E me, Q query, X close, W whois, N nick,
A away, I invite, K kick, G ignore, U unignore, R reconnect, D disconnect,
V version, H ping, F send a file.

The channel list (F11) has a search box first: type words, and only channels
with all of them in the name or topic stay. Down goes to the list, busiest
first, and Enter joins. /list python opens it already searched.


### PEOPLE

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


### REPLYING, REACTING AND DELETING

On servers that give each message an ID (IRCv3, such as irc.ergo.chat), you
can reply to one message, react to one, and delete your own. Each is off at
first, with its own box on the Window tab of settings.

The message you act on is the line you are on in the message list (Alt+M).
From the typing box, it is the newest message where you are typing: someone
else's to reply or react to, or your own to delete. In the message list, the
Applications key gives a menu of the three.

"Show which message a message replies to, and let me reply to one" (Alt+R).
A reply says whose message it answers, such as "bob, replying to carol: yes",
or "replying to you". F2, or /reply, says which message you are replying to;
type your reply and press Enter. Only that next message is a reply.
/reply off stops, and /reply and some text replies at once.

"Show reactions to messages, and let me react to one" (Alt+A). Someone
reacting is said, such as "bob reacted 👍 to your message: hello". Shift+F2,
or /react, offers a list: thumbs up, heart, laughing and more. /react and a
reaction, such as /react 👍, sends it straight away. The list ends with
"Other emoji", which opens the emoji list (Control+Shift+7) for any emoji,
and /react and a name, such as /react fire, sends the best match.

"Let me delete my messages, and say when someone deletes one" (Alt+D).
Control+Shift+Delete, or /deletemessage, deletes your message after asking;
/deletemessage and a reason gives one. When someone deletes a message, it is
replaced in the list by "bob deleted this message", and that is said. Your
own messages only have IDs when "Show your messages as the server sends them
back" (echo) is also ticked, so tick that too. Deleting is not a promise that
nobody saw it: programs that do not know about it still show the message.

Control+F2, or /thread, shows the conversation a message belongs to: it, and
every reply to it or to its replies, oldest first, in a window. Each says
whom it answers when that is not the one just before it. Enter, or Reply
(Alt+R), replies to the one you are on; Escape closes it. Alt+T reads the one
you are on in full, and Alt+P or Control+C copies it. It needs replies
ticked, and shows what the program has seen since it started.

Reacting again with a reaction you already gave takes it back; in the list
Shift+F2 offers, yours say "yours, choose it to take it back". /unreact takes
back your latest reaction to the message, and /unreact and a reaction that
one. When someone takes theirs back, you hear "bob took back 👍".

"Replies and reactions to my messages count as mentions" (Speech tab, Alt+R),
off at first: they are then spoken in quiet mode, play the mention sound,
are listed by Control+M, and are said in notifications. Like everything
about your own messages here, it needs echo ticked.


### SAVED MESSAGES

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


### THE SERVER'S WARNINGS AND NOTES

Some newer servers send short lines of their own when something could not be
done, or with a warning or a note (IRCv3 FAIL, WARN and NOTE). They are not
shown at first. Tick "Say the server's warnings and notes" on the Window tab
(Alt+S there), and they are shown and spoken, such as "The server could not
do NICK: That nickname is reserved." or "Server note: Restarting in ten
minutes." A message that could not be deleted is always said.


### WHEN A SERVER RENAMES A CHANNEL

Some servers can give a channel a new name. Tick "Follow a channel when the
server renames it" on the Window tab (Alt+L there), and you hear "#old is now
called #new", and the channel keeps everything under its new name: you are
still in it, with its people, unread messages, topic and window. Your saved
channels for the server, and your speech, sounds and joins-and-leaves
choices for it, move to the new name too, and you hear that they did.
Unticked, the server makes it look as if you left the old channel and joined
the new one, as before.


### PEOPLE'S PROFILES, REAL NAMES AND ACCOUNTS

Each of these is off at first, and works only on servers that offer it (IRCv3).

Profiles: tick "Show people's profiles" on the Window tab (Alt+P there).
Then Control+F12, or /profile and a name, says someone's profile in one line,
such as "bob: pronouns he/him; status Gone fishing." It has their display
name, pronouns, status and homepage, where they set them. Control+F12 uses the
name you are on in the people list, or the person you are talking to
privately, or asks whose. The people list's menu has it too, "Their profile".
When someone you share a channel with changes theirs, you hear it.
/myprofile says yours. /myprofile pronouns she/her sets your pronouns, and the
same with status, name or homepage sets those. A key with nothing after it,
such as /myprofile status, clears it.

Real names: tick "Let me change my real name" on the Window tab (Alt+N).
Then /setname and words changes your real name while you are connected, and
you hear when someone in your channels changes theirs. Next time you connect
it is your nickname again, as always.

Signing in and invites: on the Speech tab, "Say when people sign in to or out
of their accounts" (Alt+G) says when someone in your channels signs in or out.
"Say when someone invites another person to a channel you are in" (Alt+I) says
"bob invited ann to #channel". Invites to you are said either way.

Bots: on the Speech tab, "Say (bot) after a bot's name" (Alt+O) says "helper
(bot): Hello" for messages and notices from bots, on servers that mark them,
and the people list says "bot" after them.

Which channel a private message is about: on the Speech tab, "Say which
channel a private message is about" (Alt+U). Some programs say which channel
someone was in when they wrote to you privately; you then hear "Private
message from bob, about #python: did you see that?".


### JOINING AND MOVING BETWEEN CHANNELS

A note of your own for a channel: /channelnote ask about the meetup saves a
note for the channel or conversation you are in. It is said when you join
that channel, and when you move to it, until /channelnote off takes it away.
/channelnote on its own says it. It follows a channel the server renames.

A note of your own about a person: /personnote bob met at the meetup saves
one. You hear "Your note for bob" the first time bob talks after the program
starts. Shift+F12, or /notethis, says the note for whoever sent the message
you are on, and /notethis and words saves a note about them, without typing
their name. /personnote bob says it, /personnote bob off takes it away, and
/personnote on its own says every note on the server you are on, and
/personnote here only the notes for the people in the channel you are in.
On the Speech tab, "Say my note about someone when they join a channel I am
in" (Alt+2), off at first, says it when they join, too; still once.

Two choices on the Speech tab of settings, both off at first. "Say how many
people are in a channel when I join it" (Alt+J there): joining says, for
example, "214 people in #python." "Say a channel's topic when I move to it"
(Alt+M there): going back to a channel you are in says its topic once, after
where you moved, or "No topic." Joining a channel says its topic anyway.


### WHAT SPEAKS, AND BRAILLE

At first the program uses automatic speech. It prefers a running screen
reader and can fall back to a system voice. The Speech tab has a "Speak
with" setting. Windows offers NVDA, JAWS, Narrator, ZoomText, System Access,
OneCore and SAPI. macOS offers VoiceOver and a system voice. With a system
voice, choose the voice and its speed from
0 to 100, where 50 is its own speed (Alt+D). "Try this voice" (Alt+E) says a
sentence the way you have chosen. If the one you chose cannot be used, for
example JAWS is not running, the program says so and speaks the automatic way.

Tick "Also show what is said on the braille display" (Alt+B there) and what
the program says also goes to your braille display, through the screen reader.
System voices speak. Braille output goes through the screen reader.

Words and names said another way: some nicknames and short words sound wrong,
or are long to listen to. On the Speech tab, "Words and names said another
way" (Alt+Y) has one to a line, such as  ty = thank you  or
xX_dragon_Xx = dragon. Nothing after the = means it is not said at all. Or type
/sayas ty = thank you, /sayas remove ty to take one away, and /sayas alone to
hear the list. Only what is spoken changes (and the braille display, which
shows what is said): the messages, logs and anything you copy keep the words as
they were written. A word is matched whole, in any case, so "ty" does not
change "type".


### REMINDERS, AND SENDING LATER

/remind and a time, then words, reminds you then: /remind 10m check the oven
says "Reminder: check the oven" in 10 minutes, with the mention sound, and
puts it in Control+M's list. /later and a time, then a message, sends it then,
to the channel or conversation you are in now: /later 5m see you soon. If you
have left that channel or the server by then, it is not sent, and you are
told. A time is minutes, hours or seconds, such as 10m, 1h, 1h30m or 90s, or
just a number for minutes, at most a day. /reminders says what is waiting,
numbered; /reminders cancel 2 cancels the second, and /reminders cancel all
cancels them all.

/remind at 15:30 call mum reminds you at that time of day, today, or
tomorrow if it has passed; 3pm, 3:30pm and 9:05 work too. It is
right on the nights the clocks change as well (9.68.4). /later at 9:00
good morning sends a message at that time. /remind every 1h stretch reminds
you every hour until you cancel it with /reminders cancel; from every minute
to once a day. Only reminders repeat, not messages.

They are kept only while the program runs, unless you tick, on the Window
tab of settings, "Keep reminders, messages for later and /tell messages
saved when the program closes" (Alt+V there). Then a reminder that came due while the
program was closed is said when it starts. A message for later that came due
then is not sent late: you are told instead.

If the computer was asleep, a reminder comes within about 20 seconds of
waking. A message for later that came due more than 5 minutes ago is not
sent, and you are told (9.73).


### KEEPING HALF-TYPED TEXT

At first, what is in the typing box stays there when you move to another
channel, so it would go to the new one. Tick "Keep half-typed text for each
channel" on the Window tab of settings (Alt+X there) to keep it with the
channel you left instead: the box is empty in the new place, or has what you
left there, and your words come back when you return. It is kept only while
the program runs.


### A MESSAGE FOR WHEN SOMEONE IS BACK

Control+Shift+F8 puts "/tell " in the typing box. /tell bob see you at 8
waits until bob is next seen on the server you are on, then sends them "see
you at 8" privately, and you hear that it went. Someone is seen when they
join one of your channels, say something where you can see it, or change
their nickname to the one you gave. /tell on its own says what is waiting,
numbered; /tell cancel 2 cancels the second, and /tell cancel all all of
them. They are kept only while the program runs, unless you ticked "Keep
reminders, messages for later and /tell messages saved when the program
closes" on the Window tab (Alt+V there): then they wait again when it starts.


### ANSWERING YOUR LAST PRIVATE MESSAGE

Control+Shift+F9 puts "/answer " in the typing box. Type your words and
Enter: they go privately to whoever last sent you a private message, on any
server, and you stay where you are. /answer on its own says who that is.


### EMOJI

Control+Shift+7, or /emoji, opens the emoji list. Type in the search box to
narrow it, such as "smile" or "heart"; Down goes to the list. Each emoji is
read by its name, then its short code if it has one, then the emoji, such as
"smiling face with open mouth and smiling eyes, :smile:, 😄". Enter puts the
chosen one in the typing box, where the cursor is. The common ones come
first, after the emoji you used last: up to 10 of those are kept, newest
first, even after you close the program. The names come from the Unicode
list built into the program, so nothing is downloaded.

/emoji and a word, such as /emoji smile or /emoji tada, puts the best match
straight in the typing box, without the list.

"Turn :smile: and other emoji codes into emoji in messages I send" (Keys tab,
Alt+8), off at first: :smile:, :heart:, :+1:, :tada: and the like become the
emoji when you press Enter. So does any emoji's name with _ for spaces, such
as :grinning_face:. A code it does not know is sent as you typed it. With
it ticked, Tab finishes a code: type :thu and press Tab for ":thumbsup:",
said with its emoji, and Tab again for the next code that starts so.

"Say emoji by name, such as grinning face" (Speech tab, Alt+7), off at first:
the program's own speech says "nice party popper" for "nice 🎉". NVDA
already names emoji on its own; this is for when the program speaks some
other way, such as a Windows voice. The message list still shows the emoji.


### SAVED PHRASES

/phrase add Hello everyone, welcome! saves a phrase; /phrase add hi = Hello
everyone saves one with a name, hi. You can have 9. Alt+Shift+1 to Alt+Shift+9
put phrases 1 to 9 in the typing box, and you hear it: change it if you like,
then Enter sends it. /phrase 2 or /phrase hi does the same. /phrase on its own
says them, numbered, and /phrase remove 2 takes one away. They are kept in
your settings.

A phrase can have words that are filled in when it is put in the typing box:
{name} is whoever sent the message you are on, or else whoever last spoke in
the channel you are in; {channel} is the channel you are in; and {me} is your
nickname. /phrase add thanks = thanks {name}! puts "thanks bob!".


### HEARING ANOTHER CHANNEL

Control+Shift+F12 puts "/peek " in the typing box. /peek #python says the
last 3 messages in #python, on the server you are on, without going there;
the # can be left out, and /peek python 5 says the last 5 (at most 10).
/peek and a nickname does the same for your conversation with them. Only
messages from people count, from when the program started.


### A VOICE OF ITS OWN FOR ONE CHANNEL

Control+Shift+F7 puts "/channelvoice " in the typing box. /channelvoice list
says the system voices on your computer, numbered. /channelvoice 2 has the
second one speak the new messages in the channel or conversation you are in,
so you know where they are from; /channelvoice 2 70 makes it faster (0 to
100; 50 is the voice's own speed), and /channelvoice speed 70 changes only
the speed. /channelvoice on its own says which voice it has, and
/channelvoice off goes back to your usual speech. Everything else is still
spoken by your screen reader, and the two can speak at the same time. The
voice is kept for each server and channel, and follows a renamed channel.
Repeating messages with Control and a number uses your usual speech.

A person can have a voice of their own too. /personvoice list says the
system voices. /personvoice bob 2 has the second speak bob's new messages,
wherever bob talks; /personvoice bob 2 70 makes it faster, and /personvoice
bob speed 70 changes only the speed. A person's voice comes before a
channel's. /personvoice bob says bob's voice, /personvoice bob off goes back
to your usual speech, and /personvoice on its own says who has a voice.


### BOLD AND COLOURS

Other people can make words bold, coloured or underlined. At first the
program leaves that out, as it always has. Tick "Say formatting in messages"
on the Speech tab of settings (Alt+F there) to hear it instead, such as
"this is [bold: important]" or "[red on yellow: warning]". Control+B and
Control+G put bold and colours in what you type, and other people see them.


### TAKING YOUR SETTINGS WITH YOU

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

To run the program from a USB stick on Windows, run the portable installer, such
as SimpleIRC-9.77-portable-setup.exe (9.77). It asks for a folder, puts the
program there, and offers to start it. Everything is kept in a SimpleIRC-data
folder beside the program. Windows does not ask for permission, and nothing goes
in the Start menu or the list of installed apps. To update it, close the program
and run a newer portable installer with the same folder: your settings are kept.
To remove it, delete the folder.

A portable copy starts with settings of its own. To bring yours, type /backup in
the copy you have now, and /restore in the portable one.

On macOS or Linux, or from the Windows zip, unpack the program where you want it
and put an empty file called portable.txt beside SimpleIRC.exe or SimpleIRC.app
(on Linux, beside the program). It does the same.

Saved passwords are tied
to the account and computer that saved them, so type them again when moving
to another computer or between Windows and macOS.


### BOUNCERS (ZNC AND SOJU)

A bouncer stays connected for you, and plays back what you missed when you
come back. Tick "Bouncers" on the Window tab of settings (Alt+U there), then
connect again:
- The messages it plays back are shown as history, not spoken one by one,
  and then said as one line: "112 messages played back in #python". F9 and
  the review keys read them.
- ZNC's *status answers are said as server messages, not as a private
  conversation.
- On a soju bouncer, /bouncer lists its networks, and /bouncer add and a
  name adds one as a server of its own, connected through the same bouncer.
  The network is in that server's window, as "Bouncer network" (Alt+U).


### FILES AND DIRECT CHATS (DCC)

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


### WHAT YOU HEAR

    Alt+S                   speech on or off
    Alt+W                   speak your own messages too, or not
    Control+Shift+B         in this channel: speak everything, only mentions, or nothing
    Control+Shift+9         in this channel: speech off, or back on (/speak toggle)
In settings, on the Speech tab: quiet mode (only mentions, private messages
and important notices are spoken), saying when someone is typing to you,
other words that count as mentions, and saying web addresses as just their
site ("link to example.com").


### SOUNDS

There are sounds for messages, mentions, private messages, people joining and
leaving, connecting, and friends coming and going. Turn them on or off in
settings, on the Sounds tab.

"Show each sound as words in a status bar at the bottom of the window"
(Sounds tab, Alt+W), off at first: for when you cannot hear the sounds, each
one is also written in a status bar, such as "Sound: a mention of you,
#python, 14:02". It is written even when sounds are off. Nothing is spoken;
a screen reader reads the status bar on request, NVDA with NVDA+End.
Control+Shift+8, /soundwords, or "Sounds as words on or off" on the File menu,
turns it on or off without opening settings; /soundwords on and /soundwords
off choose.

A sound for one person: /personsound bob join plays the join sound when bob
says something in a channel, so you know who it is before the name. The
sounds to choose are mention, private, join, leave, connect, disconnect and
notify. A message that mentions you, and a private message, keep their own
sounds. /personsound bob off takes it away, and /personsound on its own says
who has one.


### NOTIFICATIONS, THE SYSTEM TRAY AND THE DOCK

On the Notifications tab of settings, each off until you switch it on:

    Windows notification    while another program is in front, a mention or
                            private message shows a notification NVDA reads.
                            It says who and where, not what was said, unless
                            you tick "Show the message in notifications".
                            Choosing it brings this program forward, there.
                            At most one every 5 seconds; more become one.
    Not in front (Alt+N)    choosing a notification goes to its conversation
                            but leaves the program behind, so what you type
                            keeps going to the program you were using.
    Flash the taskbar       the program's taskbar button flashes for the same
    System tray             closing the window keeps the program running, and
                            still talking. On Windows, Windows+B goes to the tray: Enter on
                            its icon brings the window back, and its menu
                            (Applications key) has Show and Quit. /quit, or
                            Exit on the File menu, really closes.
    Song changes            tells you when a new song or video starts playing
                            in Spotify, YouTube and others (see NOW PLAYING).
    The time every hour     says the time on the hour, not in quiet hours.
    Cursor to typing box    (Alt+Y) the cursor goes to the typing box when you
                            come back to the program with Alt+Tab or the
                            taskbar, and when you switch windows by key, such
                            as Control+Tab or Alt+1. Not while you arrow
                            through the Windows list or tabs, where Enter
                            already takes you to the typing box.

On macOS, the same settings offer desktop notifications and Dock attention.
If you turn on "Keep running in the Dock", click the Dock icon to show the
window again. Command+Q or /quit closes the app.

A sound pack is a folder of WAV files inside the sounds folder (/soundsfolder
opens it), named message.wav, mention.wav, private.wav, join.wav, leave.wav,
connect.wav, disconnect.wav and notify.wav, and since 1.11 sent.wav (your own
message), notice.wav, invite.wav, kicked.wav (you are kicked) and dcc.wav (a
file or direct chat offered to you), and since 3.9 reply.wav (someone replies
to your message) and reaction.wav (someone reacts to it). A pack needs only
the files you want to change. The newer ones play what played before (a
notice the message sound, your own message nothing, a reply to you the
message sound, a reaction nothing) until a pack has them or you choose one,
on the Sounds tab or with /sound reply standard. Since version 3.75 there is also
action.wav, for someone doing an action with /me, such as "* bob waves". It
too plays only once you choose it: on the Sounds tab, or /sound me standard;
until then an action plays the message sound, as before. Since version 5.0
there is typing.wav, the click for someone starting to type. A pack
can also be a zip file put in the sounds folder; it is unpacked for you.

A sound you chose on its own, such as Standard for people leaving (one press
of F8 does that), keeps playing whatever pack you change to. /sound leave pack
makes it follow the pack again. "Tell me which sounds keep their own choice
when I change the sound pack" (Sounds tab, Alt+T), off at first, names them
each time you change pack, with F6, /soundpack or settings.

    Alt+Shift+O             sounds off for 30 minutes, or back on (/soundsoff;
                            /soundsoff 10m for 10 minutes); they come back
                            by themselves
    Control+Shift+8         sounds as words in the status bar, on or off
                            (/soundwords)
    F6                      the next sound pack
    F7                      the next sound for people joining (including off)
    F8                      the next sound for people leaving (including off)
    Control+F7, Control+F8  the pack quieter or louder (/soundvolume down, up)
    Control+F6              the sounds in the channel you are in: every sound,
                            quieter, only mentions, or none (/channelsound)


### LINKS

Every web address people post is remembered, newest first.

    Control+L               the list of links: Enter copies, or open it in your browser
    Control+Shift+C         copy the newest link
    Control+Shift+O         open the newest link
A link is only ever opened when you choose to, and only ordinary web pages.


### SEVERAL SERVERS

Control+comma opens settings. The Servers tab lists your servers, with Add,
Add from the list of networks (Alt+W), Edit and Remove. Add from the list
fills in the network's address, a secure port, your nickname and its own
channel, for you to check and press OK. Each server has its address, port,
nickname, the channels to join, whether to connect at the start, and how to
sign in. Removing a server stops any file transfer or direct chat still
going on there; you are told which before you say yes (9.74). If a saved
password could not be unlocked, its box is blank, and OK asks whether to keep
what is saved (9.74). Each server can also have:
- Second-choice nicknames (Alt+I), such as Apple_, Apple2: tried one after
  another if your nickname is in use when connecting.
- Channel passwords: write a channel that needs one as  #secret password  in
  the channels box. /join #secret password joins one now, and asks whether to
  remember it. Channel passwords are kept as written in your settings, not
  locked as your sign-in password is.
  If a command such as /msg is in the channels box, as in #idlerpg/msg, the
  program asks before saving (9.49.4); No goes back with it selected, so
  Delete takes it out.
- Commands to send after connecting (Alt+O), one per line, such as
  /msg ChanServ invite #private. They are sent in order once you are signed
  in, before your channels are joined. Only commands for the server, such as
  /msg, /mode and /join, are sent; nothing a server or another person sends
  is ever run. Some bots, such as IdleRPG's, only take messages from people
  in their channel: put /join and the channel on the line above the login.
  If two commands are on one line, the program asks before saving; No takes
  you to the second one, where Enter puts it on its own line.
- Stay in my usual channel when these commands join another (Alt+J), off at
  first. A /join among those commands puts its channel in front. Ticked, you
  start in the channel you were in before, or the first one in your channels
  box, and the other is joined behind it.
- If someone has your nickname, ask NickServ to give it back (Alt+R), off at
  first: with a password saved, it asks NickServ (REGAIN) for your nickname,
  and says so. It only asks once the server has signed you in, so your
  password never goes to someone pretending to be NickServ.
- Sign in without sending my password (Alt+H), off at first: see SIGNING IN
  TO YOUR ACCOUNT.
- Accept this server's own certificate (Alt+A), off at first. Some small
  servers make their own security certificate, which nobody vouches for, so
  the program refuses to connect. Ticked, it accepts that certificate the
  first time, remembers it, and says the start of its fingerprint. After
  that it refuses if the server ever shows a different one, as someone may be
  pretending to be the server. If the server's owner says they changed it,
  /forgetcertificate forgets the old one. The same command puts it right if
  the program says its file of remembered certificates is damaged. /servercertificate says the whole
  fingerprint, to check with the server's owner. Certificates that an
  authority vouches for are checked as always.
    Control+Page Down and Up  the next and previous server
    /servers                  your servers and whether each is connected
    /connect name             connect one; /disconnect name to stop
    /motd                     the server's message of the day, again
    /raw line                 send a line to the server as it is (/quote too)
With more than one server, each message starts with its server's name.

To share a server with a friend, type /sharelink, or choose Copy a link to
share this server in the File menu. It copies a link to the server and the
channel you are in, such as  ircs://irc.libera.chat:6697/#python  to paste to
your friend. It never has your nickname or a password in it. /sharelink server
leaves the channel out, and /sharelink #channel gives another channel. If your
friend needs to know something else, such as that the server makes its own
certificate, you hear so.

To add a server from a link, copy the link, or the whole message it is in, and
type /addserver, or choose Add a server from a copied link in the File menu.
You can also type the link or the address after it, as in
/addserver irc.libera.chat  . The Add server window opens, filled in, and
reads where the link goes (Alt+G goes back to that). Check your nickname and
press OK to add the server and connect, or Escape to leave it. Nothing is
added before you press OK. The program never ticks "Accept this server's own
certificate" for you: tick it, with Alt+A, only if whoever runs the server
says it makes its own.

If the connection drops, it reconnects by itself and joins your channels again.


### SIGNING IN TO YOUR ACCOUNT

On networks such as Libera.Chat you can register your nickname, so nobody else
can use it. Type /register while connected (or File, Register your nickname):
a window explains it, then asks for your email address and a password, typed
twice. They are sent to NickServ for you, and the password is saved with the
server. If one is saved there already, you are asked before it is replaced
(9.68.3); No keeps it, and still sends the registering. NickServ's answer comes next; usually it sends a code to your email,
and says what to type.

Some servers can register you themselves, without NickServ. Tick "Register
nicknames the server's own way" on the Window tab (Alt+G there), and /register
uses that where the server offers it, and NickServ everywhere else. The
server's answer is said in plain words. If it sends you a code, type /verify
and the code to finish.

If you registered some other way, edit the server in
settings and fill in the password (and the login name, if it is not your
nickname). It signs in as it
connects. Windows Data Protection or the macOS Keychain protects the saved
password. It is never shown, spoken or written to a log. Signing in with a certificate instead is
also possible: see /fingerprint.

Signing in with no password saved at all: connect to the server, signed in
with your password as usual, and type /makecertificate. It makes a certificate
for you, saves it in the certificates folder of your settings folder, and sets
the server to use it from the next time it connects. Then type /reconnect, and
once you are signed in, /msg NickServ CERT ADD. From then on the certificate
signs you in, and you can take the password out of the server's settings.
Nothing needs installing. If the server already has a certificate,
/makecertificate says so; /makecertificate new makes a new one in its place.
The certificate file must be on this computer, not another one on the network.
Keep the certificate file to yourself, as you would a password. Bots such as
IdleRPG's do not know about certificates, so they still need their own login.

"Sign in without sending my password" (Alt+H in the server's window), off at
first, uses SCRAM where the server offers it: the program proves it knows your
password, and the server proves it knows it too, but the password itself is
never sent, not even to the server. It says "Signed in as ..., without sending
your password".

If the server does not offer SCRAM, or it does not work for your account, a
window asks before your password is sent (9.71):

- Send my password signs you in the usual way, over the secure connection. You
  are not asked again for that server until you close the program.
- Do not send it connects you without signing in. Enter and Escape do this too,
  so nothing is sent by accident if the window comes up while you are typing.
  If the connection drops and comes back, it is not sent then either. To be
  asked again, type /reconnect.

The server only waits about 20 seconds. With no answer by then, you are
connected without being signed in, and nothing is sent. The window stays open,
and Send my password then connects again to sign you in. If a server never
offers SCRAM and you are happy to send it your password, untick the box in
that server's settings, and it stops asking.

With "If someone has your nickname, ask NickServ to give it back" (Alt+R)
ticked too, a window like that one asks before NickServ is sent your password.
Do not send it leaves you signed in, with the nickname you were given. If you
already chose to send that server your password, NickServ is sent it without
asking again.

If the server cannot prove it knows your password,
the program stops signing in and sends nothing.


### SEPARATE WINDOWS OR TABS

Normally there is one message list for everything. In settings, on the Window
tab, "Separate windows or tabs" (Alt+B) gives each server, channel and conversation its
own window or tab instead.

    Alt+N                   the list of windows, with how many new messages each has
    Control+Tab             the next window (Control+Shift+Tab the one before)
    Alt+1 to 9              straight to a window
    Control+F4              close the window you are in (/closewindow); a channel is
                            left first, and a private conversation is ended
Since 9.26 "Separate windows or tabs" is a choice box: no, yes, or yes as tabs. As
tabs, the same windows are a row of tabs, which NVDA reads as tabs, such as
"Local, #test, tab, 3 of 4". Alt+N goes to them, Left and Right choose a
window, and Enter goes to the typing box. On Linux, Alt+N and Alt+T directly
focus the visible tabs and typing box, so both keys work when you use tabs.

All messages is the first window: every message from everywhere, the one list
the program has always had. "With separate windows or tabs, leave out All messages"
(Window tab, Alt+A, release 9.27), off at first, takes it out of the Windows
list, the tabs, Control+Tab and Alt+1 to 9, so Alt+1 is your first real
window. Until you are connected, All messages is still what you see.

Moving to a window says its name and how many lines it has, such as "Local,
#blue, 12 lines". "Moving to a window says its name without how many lines it
has" (Window tab, Alt+7), off at first, says only "Local, #blue".

"The title bar also says your channel and server" (Window tab, Alt+6), off at
first, makes the title bar say where you are typing as well as the program and
its version, such as "Simple IRC Client version 9.13, #python, Libera", or
"bob, private" for a private conversation. NVDA reads it with NVDA+T, and when
you Alt+Tab to the program.


### SETTINGS

Control+comma opens settings, in sixteen tabs, each about one thing.
Control+Tab and Control+Shift+Tab move between them. Alt keys only reach the
tab you are on. /settings and a tab's name, such as /settings buffers, opens it
on that tab; the start of the name is enough. All are in Control+K, under
Settings tabs.

    Servers                 your servers
    Speech                  what is spoken: new messages, your own, quiet mode,
                            someone typing to you, short links, spell checking,
                            mention words, words said another way, people
                            signing in to and out of
                            their accounts, invites to other people, bots,
                            and which channel a private message is about
    Window                  what is shown: separate windows or tabs, the people list,
                            channel names, times, history when you join,
                            your messages echoed back, replies, reactions
                            and deleting messages, the server's warnings and
                            notes, following renamed channels, registering
                            the server's own way, /setname, and profiles
    Reading keys            everything printed with Control+Up and Down, and what
                            the reading keys say, skip and follow
    Buffers                 the reading buffers: their keys, your own messages,
                            bots and services, and Control+1 to 0
    Typing                  the typing box, finishing words with Tab, and what to
                            ask before sending
    Sounds                  sounds, the sound pack and its volume, and every
                            sound, each played as you move to it
    Notifications           for mentions and private messages while another
                            program is in front: desktop notifications and
                            attention in the taskbar or Dock. This tab also
                            controls keeping the app running with its window
                            closed, song changes, and the hourly time
    Friends                 your friends list for each server, and whether you hear
                            friends come and go, and who is on when you connect
    Away                    marking you away after some minutes without using
                            the computer (0, never, at first), the away message,
                            and "While I am away, answer each private message
                            once with my away message" (Alt+R), off at first:
                            each person gets "I am away:" and your message, as a
                            notice, once until you are back; and "Tell my
                            channels when I go away or come back with /away"
                            (Alt+N), off at first, with the wordings they see,
                            and saying why and how long you were away (Alt+H)
    Scripts                 scripts, and asking before they send raw lines
    Privacy                 what others learn about you: which client you use,
                            when you are typing, where you have read up to,
                            whether chat logs are kept, and "Tell me when a new
                            version is out" (Alt+N), off at first. It asks the
                            program's GitHub page once a day, and never
                            downloads anything; it says where the new version
                            is, for you to open. /update asks now.
                            "When /update finds a new version, offer to
                            download and install it" (Alt+D), off at first, on
                            Windows: /update then asks "Download the new
                            version?" Yes downloads the installer to your
                            downloads folder (SimpleIRC in your Downloads, or the DCC
                            tab's folder), and keeps it only if it matches the
                            release's checksum. Then it asks "Update now?"
                            Yes checks the file again, and Windows asks you to
                            allow it. Once you have, the program closes,
                            updates the files that changed, with no installer
                            screens, keeping your choices, and starts again by
                            itself. If you do not allow it, the program stays
                            open and says "Not updated". With "Ask before
                            closing when something is not sent yet" on, it asks
                            about that first. No to "Update now?" leaves the
                            installer where it is, and says where.
                            For a portable copy, the portable installer is only
                            downloaded (9.77). Close the program, run it, and
                            choose the folder your copy is in.
                            On macOS it works the same way, with a zip of the
                            app for your Mac from arfy8820's GitHub page, and
                            the app is replaced once it has closed.
                            If an update on macOS or Linux does not finish,
                            you hear why at the next start (9.74).
                            On Linux (9.56) it works the same way too, with the
                            .tar.gz for your computer: its install.sh is run
                            once the program has closed, keeping your settings,
                            and the program starts again. Only a copy installed
                            with install.sh is updated; one run from the
                            unpacked folder is only downloaded.
                            "Look for development versions too" (Alt+V), off at
                            first: stable versions are finished and tested;
                            development versions are newer, but less tested.
                            With it on, the daily check and /update look for
                            both, and tell you about the newer one. /update
                            stable and /update development choose for one check
                            only, whatever the setting says. To go back from a
                            development version, turn this off: you hear about
                            the next stable version once it is newer than yours.
                            On Linux, "Save server passwords, locked with a
                            key kept in the desktop's keyring" (Alt+S), off at
                            first: see ON LINUX, WITH ORCA (9.52)
                            "Lock each server's commands sent after
                            connecting, and channel passwords" (Alt+O), off at
                            first: see PRIVACY. On Linux it needs the keyring
                            box ticked too
                            "Say the title of web pages people link to" (Alt+W),
                            off at first: when someone posts a link in a
                            channel or a private message, the program asks that
                            site for the page and says its title, such as
                            "Link: Python 3.15 released". The site learns your
                            computer's address, which is why it is off at first.
                            On a server reached through a proxy or Tor, titles
                            are never fetched, as that would show your real
                            address. Only public web sites are visited, never
                            your own computer or a device on your home network,
                            at most 2 at a time, and each stops after 8 seconds
    DCC                     file transfers and direct chats: on or off, the folder
                            for received files, ports, and your address
Switches marked IRCv3 only work on servers that offer them, and are off until
you choose them.

Changing a hotkey: /bind key /command, such as  /bind Ctrl+F2 /join #python
/unbind key removes one, and /keys reset puts them all back.


### SCRIPTS

Simple IRC Client can run small mIRC-style scripts (.mrc files) from the
scripts folder (/scriptsfolder opens it). They are off until you switch them on
in settings (since 9.35; if you used them before, your choice is kept). A script must ask you before sending anything straight to the
server. See example.txt in the scripts folder. /load only loads scripts from
the scripts folder, never from another folder or a network path. A script's
conditions can ask isop, ishop, isvoice and ison, as in if ($nick isop $chan), and join
parts with && or || (9.68.1); one this program does not know is an error, never taken as
true. A script's error is cleaned and cut short, and each script's errors are spoken at most
once every 10 seconds. A script can ask people things
with ctcp nick request, and hear the answers with on *:CTCPREPLY.
$rand(1,6) gives a number from 1 to 6, $rand(a,z) a letter, and $rand(6) a number
from 0 to 5. Spaces after the commas do not matter (9.74).


### PRIVACY

- Nothing is sent anywhere except to the IRC servers you set up.
- Chat logs are off until you switch them on.
- Telling people which client you use (CTCP replies) can be switched off.
- File transfers and direct chats (DCC) are off until you switch them on.
- Each server can go through a proxy, such as Tor: edit the server and fill in
  the proxy (tor, socks5://host:port or http://host:port).
- Saved server passwords use Windows Data Protection or the macOS login Keychain,
  and on Linux, only if you tick its box, the desktop's keyring (9.52). With
  "Lock each server's commands sent after connecting, and channel passwords"
  (Privacy tab, Alt+O) ticked, those are locked the same way, as they can hold
  a password too, such as /msg NickServ identify. A backup always leaves them
  out, locked or not: type them again after restoring.


### CHECKING WHAT YOU DOWNLOADED

Each release on GitHub has a checksums file, such as SimpleIRC-9.13-checksums.txt,
with a long code for the installer and the zip. If you got the program from
somewhere else, you can check it is the real one. In PowerShell, in the folder
with the file, type:

    Get-FileHash SimpleIRC-9.13-setup.exe
It says a Hash. If it is the same as the one in the checksums file, the file
is exactly the one released. If not, do not run it.


### CHECKING A SERVER'S CERTIFICATE

/servercertificate says the whole fingerprint of the certificate the server
showed when you connected, and whether an authority vouches for it. With
"Accept this server's own certificate" ticked, check it with the server's
owner after the first connection: if it is not the same, type
/forgetcertificate, untick the setting, and do not connect again until you
know why.


### IF SOMETHING GOES WRONG

- No speech: check that NVDA or VoiceOver is running and check the Speech
  tab. The first message reports whether speech is ready. Use the Messages
  list to read chat.
- Cannot connect: the message list says why. /reconnect tries again.
- Your data folder contains settings.json, connection.log, sounds, scripts
  and chat logs. It is `%APPDATA%\SimpleIRC` on Windows and
  `~/Library/Application Support/SimpleIRC` on macOS.
- If the settings file is ever damaged, the program says so, starts with the
  defaults, and keeps a copy as settings.broken.json. If another program is
  holding the file so it cannot be read, it is not written over.


### LICENCE

Simple IRC Client is free software under the MIT licence; see LICENSE.md. The
software it is built with is listed in THIRD-PARTY-NOTICES.md.
