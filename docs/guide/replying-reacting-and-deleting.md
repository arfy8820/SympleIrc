# REPLYING, REACTING AND DELETING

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
