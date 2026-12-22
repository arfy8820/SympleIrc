# READING BUFFERS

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
