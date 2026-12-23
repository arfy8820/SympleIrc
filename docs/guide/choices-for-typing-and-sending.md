# CHOICES FOR TYPING AND SENDING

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
