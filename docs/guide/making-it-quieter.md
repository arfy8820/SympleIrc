# MAKING IT QUIETER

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
