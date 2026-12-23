# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Every action the program can do, said in words (release 2.1), for the actions
window (actions_dialog.py, Control+K).

ACTIONS is (command, what it does). The command is what a key or the window
runs: one ending in " ..." is put in the typing box for you to finish, as with
the keys (key_bindings.py). Each command the program knows by name has at least
one action here, and so does each key it comes with; test_actions.py checks.

An action's key, if it has one, is found in the key table, so your own /bind
choices show too, and a key you bind to something not listed here is shown as
"Your key"."""

from __future__ import annotations

from dataclasses import dataclass

from simple_irc.settings.key_bindings import FINISH, key_table, spoken_key

ORDINALS = ("", "", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th")

ACTIONS: tuple[tuple[str, str], ...] = (
    # Talking
    ("/join ...", "Join a channel"),
    ("/part ...", "Leave a channel"),
    ("/msg ...", "Send a private message to someone"),
    ("/query ...", "Talk privately with someone, in a conversation of its own"),
    ("/close ...", "Close a conversation, or leave a channel"),
    ("/me ...", "Describe an action, such as /me waves"),
    ("/amsg ...", "Send a message to every channel you are in on this server"),
    ("/notice ...", "Send a notice to someone or a channel"),
    ("/nick ...", "Change your nickname"),
    ("/away ...", "Mark yourself away, or back with nothing after it"),
    ("/topic", "Say the topic of the channel you are in"),
    ("/topic ...", "Change the topic of the channel you are in"),
    ("/invite ...", "Invite someone to a channel"),
    ("/kick ...", "Remove someone from the channel, if you are an operator"),
    ("/mode ...", "Say or change channel modes, such as /mode +o name"),
    ("/channel ...", "Switch to one of your channels to type in"),
    ("/channels", "List the channels you are in"),
    ("/list", "Open the server's channel list, to find channels to join"),
    ("/history", "Ask the server for earlier messages where you are talking"),
    ("/reply", "Reply to the message you are on, or the newest one here"),
    ("/reply off", "Stop replying to a message"),
    ("/react", "React to the message you are on, or the newest one here"),
    ("/deletemessage", "Delete your message, the one you are on or your newest here"),
    ("/thread", "Show the conversation a message belongs to, with every reply"),
    ("/unreact", "Take back your reaction to a message"),
    ("/savemessage", "Save the message you are on, or the newest, to keep"),
    ("/saved", "List your saved messages, to copy or remove"),
    ("/profile", "Say someone's profile, such as their pronouns and status"),
    ("/myprofile", "Say your own profile"),
    ("/myprofile ...", "Set or clear your pronouns, status, name or homepage"),
    ("/setname ...", "Change your real name while connected"),
    ("/sayas", "List the words and names said another way"),
    ("/sayas ...", "Change how a word or name is spoken, such as ty = thank you"),
    ("/autofix", "List the words fixed in what you send"),
    ("/autofix ...", "Fix a word in every message you send, such as teh = the"),
    (
        "/remind ...",
        "Remind me of something later, such as 10m check the oven, at 15:30 call mum, or every 1h stretch",
    ),
    ("/later ...", "Send a message here later, such as 5m see you soon, or at 9:00 good morning"),
    ("/reminders", "Say the reminders and messages waiting, to cancel"),
    ("/channelwords", "Say this channel's own mention words"),
    ("/channelwords ...", "Add words that count as mentions in this channel only"),
    ("/tell ...", "Send someone a message when they are next seen, such as bob see you at 8"),
    ("/tell", "Say the messages waiting for people, to cancel"),
    ("/channelvoice ...", "Give this channel a system voice of its own: list, a number, speed, or off"),
    ("/exportsaved", "Export your saved messages to a text file"),
    ("/answer ...", "Answer whoever last sent you a private message, from anywhere"),
    ("/answer", "Say who last sent you a private message"),
    ("/peek ...", "Hear another channel's last messages without going there"),
    ("/phrase", "Say your saved phrases"),
    ("/phrase add ...", "Save a phrase, such as hi = Hello everyone"),
    *((f"/phrase {n}", f"Put saved phrase {n} in the typing box") for n in range(1, 10)),
    ("/quiethours", "Say your quiet hours"),
    ("/quiethours ...", "Set quiet hours, such as 22:00 7:00, or off"),
    ("/hush", "Say who is hushed"),
    ("/hush ...", "Hush someone: their messages are shown but not spoken; add a time, such as 30m"),
    ("/unhush ...", "Have someone's messages spoken again"),
    ("/speakwords", "Say how much of a long new message is said"),
    ("/speakwords ...", "Say at most this many words of a new message, such as 40, or off"),
    ("/personsound", "Say who has a sound of their own"),
    ("/personsound ...", "Give someone a sound of their own, such as bob join, or bob off"),
    ("/last ...", "Say what someone last said, and where"),
    ("/lastgo ...", "Go to where someone last spoke, with your reading place on it"),
    ("/seen ...", "Say when someone was last around, and what they did"),
    ("/stats", "Say how busy this channel has been, and who said the most"),
    ("/snooze", "Say whether this channel is snoozed"),
    ("/snooze ...", "Speak only mentions here for a while, such as 30m, or off"),
    ("/length", "Say how long the message you are typing is"),
    ("/fix ...", "Correct a word in what you just sent, such as teh the"),
    ("/active", "Say who has spoken in this channel in the last 10 minutes"),
    ("/cite", "Put the message you are on in the typing box, in quotes"),
    ("/where", "Say where you are: channel, server, people, and your choices for it"),
    ("/oldtopic", "Say this channel's topic before it last changed"),
    ("/pin", "Make this channel or conversation a favourite"),
    ("/unpin", "Stop this channel or conversation being a favourite"),
    ("/pinned", "List your favourite channels"),
    ("/pinned next", "Go to your next favourite channel"),
    ("/lag", "Say how long the server takes to answer"),
    ("/calc ...", "Work out a sum, such as 12*7+3"),
    ("/roll", "Roll a six-sided die, or dice such as 2d6"),
    ("/pick ...", "Pick one of some choices at random"),
    ("/typing", "Say who is typing here right now"),
    ("/faster", "Make the program's own voice faster"),
    ("/slower", "Make the program's own voice slower"),
    ("/catchup", "Say what was said in this channel while you were away"),
    ("/snoozeall", "Say whether every channel is snoozed"),
    ("/snoozeall ...", "Speak only mentions in every channel for a while, such as 30m, or off"),
    ("/from ...", "Say someone's last messages here, such as bob"),
    ("/copylast", "Copy the newest message here"),
    ("/copylast ...", "Copy the last few messages here, such as 3"),
    ("/letters ...", "Spell a nickname or word letter by letter"),
    ("/joined", "Say who joined or left this channel in the last 10 minutes"),
    ("/busiest", "Say which of your channels are busiest"),
    ("/whoami", "Say your nickname, server, away and channels"),
    ("/nicks ...", "Say the nicknames someone has used, such as bob"),
    ("/mentioned", "Start an answer to whoever last mentioned you here"),
    ("/namelast", "Put the name of whoever last spoke here in the typing box, Control+Shift+4"),
    (
        "/shareclient",
        "Put a message about this program and where to get it in the typing box, Control+Shift+5",
    ),
    ("/speak friends", "Speak only your friends, and mentions, in this channel"),
    ("/awaylist", "Say who in this channel is away"),
    ("/uptime", "Say how long the program and each server have been running"),
    ("/readall", "Mark every channel and conversation read"),
    ("/back", "Go back to the channel you were in before"),
    ("/topicwho", "Say who set this channel's topic, and when"),
    ("/count apple", "Say how often a word came up in this channel"),
    ("/stopwatch", "Start the stopwatch, or say how long it has run"),
    ("/stopwatch stop", "Stop the stopwatch"),
    ("/clock", "Say the time and date"),
    ("/rejoin", "Leave this channel and join it again"),
    ("/ops", "Say who the operators are in this channel"),
    ("/random", "Pick someone in this channel by chance"),
    ("/soundsoff", "Sounds off for 30 minutes, or back on"),
    ("/soundsoff 10m", "Sounds off for 10 minutes"),
    ("/soundwords", "Sounds as words in the status bar, on or off"),
    ("/closeall", "Close every private conversation"),
    ("/closewindow", "Close the window or tab you are in"),
    ("/topwords", "Say the words used most in this channel"),
    ("/clear", "Empty the message list here (chat logs are kept)"),
    ("/waitfor bob", "Tell me when someone next speaks"),
    ("/waitfor stop", "Stop waiting for anyone"),
    ("/created", "Say when this channel was made"),
    ("/whosaid apple", "Say who last said a word here"),
    ("/sayagain", "Say the last thing said again"),
    ("/awayfor 30m lunch", "Away for a while, then back by yourself"),
    ("/lastprivate", "Say your last private message"),
    ("/quietest", "Say which of your channels have been quiet longest"),
    ("/until 17:00", "Say how long until a time"),
    ("/todo", "Read your to-do list"),
    ("/todo ...", "Add to your to-do list"),
    ("/todo done 1", "Cross an item off your to-do list"),
    ("/convert 5 km to miles", "Convert units"),
    ("/battery", "Say the battery level"),
    ("/slap ...", "Slap someone with a large trout"),
    ("/slap words ...", "Your own words for /slap, or off"),
    ("/pc", "Say how long the computer has been on, its memory and free space"),
    ("/pcuptime", "Say only how long the computer has been on"),
    ("/focus ...", "Focus the input, messages, people or windows"),
    ("/flip", "Toss a coin"),
    ("/flip send", "Toss a coin, and send it to the channel"),
    ("/wifi", "Say your Wi-Fi network and its signal"),
    ("/days 25 dec", "Say how many days until a date"),
    ("/pomodoro start", "Start a focus timer: 25 minutes of work, 5 of break"),
    ("/pomodoro", "Say where the focus timer is"),
    ("/pomodoro stop", "Stop the focus timer"),
    ("/breathe", "A calm breathing guide for one minute"),
    ("/breathe stop", "Stop the breathing guide"),
    ("/countdown 10", "Count down out loud from 10"),
    ("/countdown stop", "Stop the countdown"),
    ("/moon", "Say the moon's phase tonight"),
    ("/morse hello", "Play words as Morse code beeps"),
    ("/morse stop", "Stop the Morse code"),
    ("/follow", "The earlier message from the same person, Alt+Shift+Up"),
    ("/follow next", "The later message from the same person, Alt+Shift+Down"),
    ("/topics", "List this channel's topics since you joined"),
    ("/oldest", "Jump to the oldest message, Alt+Shift+Home"),
    ("/newest", "Jump to the newest message, Alt+Shift+End"),
    ("/mentionback", "The earlier message that names you, Control+Shift+Page Up"),
    ("/mentionnext", "The later message that names you, Control+Shift+Page Down"),
    ("/buffer next", "Go to the next reading buffer"),
    ("/buffer back", "Go to the reading buffer before this one"),
    ("/buffer earlier", "The earlier message in the reading buffer you are in, Alt+Shift+Left"),
    ("/buffer later", "The later message in the reading buffer you are in, Alt+Shift+Right"),
    ("/buffer chat", "Reading buffer: chat, the channel or conversation you are in"),
    ("/buffer mentions", "Reading buffer: mentions, messages in any channel that name you"),
    ("/buffer private", "Reading buffer: private messages"),
    ("/buffer services", "Reading buffer: services, such as NickServ"),
    ("/buffer bots", "Reading buffer: bots and notices"),
    ("/buffer members", "Reading buffer: members joining, leaving and changing their name"),
    ("/buffer", "Say which reading buffer you are in, and what is in each"),
    ("/buffer keys", "Say which keys read the reading buffer you are in"),
    ("/buffer keys usual", "Buffer keys: the usual way, left and right arrows and the number row"),
    ("/buffer keys updown", "Buffer keys: only up and down arrows read the buffer"),
    ("/buffer keys leftright", "Buffer keys: only left and right arrows read the buffer"),
    ("/buffer keys numbers", "Buffer keys: only the number row reads the buffer"),
    ("/buffer keys all", "Buffer keys: up and down, left and right, and the number row"),
    ("/buffer keys none", "Buffer keys: none of them read the buffer"),
    ("/buffer mine on", "Show my own messages in the chat and private reading buffers"),
    ("/buffer mine off", "Keep my own messages out of the reading buffers"),
    ("/buffer mine", "Say whether my own messages are in the reading buffers"),
    ("/bots on", "Keep bots and services out of the message list, only in their own reading buffers"),
    ("/bots off", "Put new messages from bots and services in the message list too"),
    ("/bots quiet", "Do not speak messages from bots and services as they arrive"),
    ("/bots aloud", "Speak messages from bots and services as they arrive"),
    ("/bots add ...", "Put a person or channel in the bots buffer, such as #idlerpg"),
    ("/bots remove ...", "Take a person or channel out of the bots buffer"),
    ("/bots", "Say what is done with bots and services"),
    ("/friendback", "The earlier message from someone on your friends list, Control+Shift+F1"),
    ("/friendnext", "The later message from someone on your friends list, Control+Shift+F2"),
    ("/sincemine", "The first message here since you last spoke, Control+Shift+F3"),
    ("/tenback", "Go 10 messages back from where you are reading, Shift+F5"),
    ("/tennext", "Go 10 messages on from where you are reading, Shift+F6"),
    ("/firstback", "The earlier first message from someone, such as a newcomer, Shift+F7"),
    ("/firstnext", "The later first message from someone, such as a newcomer, Shift+F8"),
    ("/mineback", "The earlier message you sent, Alt+F1"),
    ("/minenext", "The later message you sent"),
    ("/actionback", "The earlier action, such as * bob waves, Alt+F5"),
    ("/actionnext", "The later action, such as * bob waves"),
    ("/longback", "The earlier long message, over 200 letters"),
    ("/longnext", "The later long message, over 200 letters"),
    ("/gapback", "The earlier message after 10 minutes of quiet, Alt+F11"),
    ("/gapnext", "The later message after 10 minutes of quiet, Alt+F12"),
    ("/toback", "The earlier message to whoever sent the one you are on, Control+F1"),
    ("/tonext", "The later message to whoever sent the one you are on, Control+F3"),
    ("/jointhis", "Join the channel named in the message you are on, Alt+F9"),
    ("/usethis", "Put the words of the message you are on in the typing box, Control+F9"),
    ("/namethis", "Put the name of whoever sent the message you are on where you are typing, Shift+F9"),
    ("/answered", "Go to the message the one you are on answers, Shift+F4"),
    ("/answeredby", "Go to the next message answering the one you are on, Control+Shift+F11"),
    ("/askedback", "The earlier question to you, Alt+F3"),
    ("/askednext", "The later question to you, Alt+Shift+F3"),
    ("/unanswered", "Say the questions to you not answered yet, Control+F5"),
    ("/talkers", "Say who spoke since the message you are on, Shift+F1"),
    ("/opback", "The earlier message from a channel operator, Control+Shift+F4"),
    ("/opnext", "The later message from a channel operator, Control+Shift+F5"),
    ("/linkback", "The earlier message that has a link, Alt+Shift+F1"),
    ("/linknext", "The later message that has a link, Alt+Shift+F2"),
    ("/questionback", "The earlier message that asks a question, Alt+Shift+F5"),
    ("/questionnext", "The later message that asks a question"),
    ("/speakerback", "Back to where the person before started talking, Alt+Shift+F7"),
    ("/speakernext", "On to where someone else starts talking, Alt+Shift+F8"),
    ("/position", "Say where you are reading: message number, who and when, Alt+Shift+H"),
    ("/mark", "Mark the message you are on, Alt+Shift+X"),
    ("/gomark", "Go back to the message you marked, Alt+Shift+J"),
    ("/answerthis", "Answer whoever sent the message you are on, Alt+Shift+Y"),
    ("/copythis", "Copy the message you are on, Alt+Shift+E"),
    ("/copyline", "Copy the line you are on in the message list, Control+C there"),
    ("/openthis", "Open the link in the message you are on, Alt+Shift+U"),
    ("/linkthis", "Put the link in the message you are on in the typing box, Control+Shift+3"),
    ("/myquestion", "Say whether anyone answered the last question you asked here, and go to it"),
    ("/betweenback", "Go back through two people's conversation, Control+Shift+1"),
    ("/betweennext", "Go on through two people's conversation, Control+Shift+2"),
    ("/aboutthis", "About whoever sent the message you are on, Alt+Shift+V"),
    ("/privatethis", "Talk privately with whoever sent the message you are on, Alt+Shift+F9"),
    ("/forwardthis ...", "Send the message you are on to someone, privately, Alt+Shift+F11"),
    ("/readon", "Read every message from the one you are on to the newest, Alt+Shift+G"),
    ("/ago ...", "Go to the first message from a while ago, such as /ago 10m, or /ago at 14:00"),
    ("/return", "Go back to where you were reading before a jump, Alt+Shift+Z"),
    ("/gothere", "Go to the channel the message you are on came from, Alt+Shift+Enter"),
    ("/hidewords", "Say the words that hide messages"),
    ("/hidewords ...", "Hide channel messages with these words, or off"),
    ("/channelnote", "Say your note for this channel"),
    ("/channelnote ...", "Save a note for this channel, said when you go there, or off"),
    ("/personnote", "Say your notes about people on this server"),
    ("/personnote ...", "Save a note about someone, such as bob, said when they first talk, or off"),
    ("/theirtime", "Say what time it is for everyone you saved a city for"),
    ("/theirtime this", "Say what time it is for whoever sent the message you are on"),
    ("/theirtime ...", "Save someone's city, such as bob London, to hear their time, or off"),
    ("/birthday", "Say the birthdays you saved, the next one first"),
    ("/birthday ...", "Save a birthday, such as bob 3 march, or off"),
    ("/poll", "Say the score of the poll you are counting"),
    ("/poll ...", "Count votes in this channel, such as tea, coffee"),
    ("/poll send", "Send the poll's score to its channel"),
    ("/poll stop", "End the poll, and say its score"),
    ("/claudeusage", "Say your Claude usage, and whether people can ask for it"),
    ("/claudeusage on", "Tell people who type !usage your Claude usage"),
    ("/claudeusage off", "Stop telling people your Claude usage"),
    ("/claudeusage send", "Say your Claude usage in this channel"),
    ("/claudeusage ask", "Ask everyone in this channel for their Claude usage"),
    ("/claudeusage link", "Say in this channel where to get the plain-usage mod"),
    ("/claudeusage link on", "Tell people who type !plainusage where to get the plain-usage mod"),
    ("/claudeusage link off", "Stop telling people where to get the plain-usage mod"),
    ("/claudeusage ...", "Ask someone for their Claude usage, such as bob"),
    ("/notethis", "Say your note for whoever sent the message you are on, Shift+F12"),
    ("/notethis ...", "Save a note about whoever sent the message you are on"),
    ("/personvoice", "Say who has a system voice of their own"),
    (
        "/personvoice ...",
        "Give someone a system voice of their own: a name, then list, a number, speed, or off",
    ),
    # Reading
    ("/repeat 1", "Repeat the latest message"),
    *((f"/repeat {n}", f"Repeat the {ORDINALS[n]} latest message") for n in range(2, 10)),
    ("/repeat mention", "Repeat the last message that mentions you"),
    ("/repeat copy 1", "Copy the latest message"),
    ("/repeat copy ...", "Copy one of the latest messages: a number from 1 to 9, or mention"),
    ("/repeat paste 1", "Put the latest message in the typing box"),
    ("/repeat paste ...", "Put one of the latest messages in the typing box: 1 to 9, or mention"),
    ("/unread", "Say which channels and conversations have new messages"),
    ("/jump", "Go to the first channel with new messages, and read them"),
    ("/when", "Say when the line you are on arrived"),
    ("/find", "Find text in the messages"),
    ("/findnext", "Find the next older match"),
    ("/findprevious", "Find the next newer match"),
    ("/readlog", "Read your chat logs in the program"),
    ("/logs", "Open the chat logs folder"),
    ("/spell", "Say the misspelt words in the typing box, and again for spellings"),
    # People
    ("/people", "List who is in the channel, in a window"),
    ("/names", "Say who is in the channel"),
    ("/whois ...", "Find out about someone"),
    ("/info", "Show who someone is in a window"),
    ("/missed", "List the mentions and private messages you missed"),
    ("/bold", "Start or end bold in what you type"),
    ("/colour", "Choose a colour for what you type next"),
    ("/backup", "Back up your settings, sounds and scripts to one zip file"),
    ("/restore", "Restore your settings from a backup"),
    ("/bouncer", "The networks on a soju bouncer; /bouncer add name adds one"),
    ("/channelsettings", "The channel's settings: topic, modes and bans"),
    ("/ban ...", "Ban someone from the channel, if you are an operator"),
    ("/op ...", "Make someone an operator in this channel"),
    ("/deop ...", "Take someone's operator rank away"),
    ("/voice ...", "Give someone voice in this channel"),
    ("/devoice ...", "Take someone's voice away"),
    ("/unban ...", "Take a ban away"),
    ("/kickban ...", "Ban someone and kick them, with a reason if you like"),
    ("/quiet ...", "Stop someone talking in this channel, without kicking them"),
    ("/unquiet ...", "Let someone you quieted talk again"),
    ("/addline", "Keep this line, to send with the next ones"),
    ("/channelnoise next", "Show all, some or none of the joins and leaves in this channel"),
    ("/channelnoise", "Say which joins and leaves this channel shows"),
    ("/notify", "Say which of your friends are online"),
    ("/notify add ...", "Add someone to your friends list"),
    ("/notify remove ...", "Take someone off your friends list"),
    ("/notify list", "Say everyone on your friends list"),
    ("/ignore ...", "Ignore someone: hide everything they send you"),
    ("/ignore", "Say who you ignore"),
    ("/unignore ...", "Stop ignoring someone"),
    ("/version ...", "Ask which client someone uses"),
    ("/ping ...", "Say how long someone takes to answer"),
    ("/time ...", "Ask someone their time"),
    ("/ctcp ...", "Ask someone anything else by CTCP, such as /ctcp bob clientinfo"),
    # Links
    ("/links", "List the links people have posted"),
    ("/copylink", "Copy the newest link"),
    ("/openlink", "Open the newest link in your web browser"),
    ("/open link", "Open the newest link, written with a space"),
    ("/copy link", "Copy the newest link, written with a space"),
    # Files and direct chats
    ("/dcc send ...", "Offer someone a file"),
    ("/dcc chat ...", "Offer someone a direct chat"),
    ("/dcc accept", "Take what someone offered you"),
    ("/dcc close ...", "Turn down or stop a file transfer or direct chat"),
    ("/dcc", "List file transfers and direct chats"),
    ("/downloads", "Open the folder received files go in"),
    # Speech
    ("/speech", "Speak new messages, on or off"),
    ("/speakown", "Speak your own messages, on or off"),
    ("/speak next", "Change how much is spoken in this channel: all, mentions, or nothing"),
    ("/speak toggle", "Turn speech in this channel off, or back on"),
    # Sounds
    ("/soundpack next", "Change to the next sound pack"),
    ("/soundpack", "List the sound packs"),
    ("/sound join next", "Change the sound for people joining"),
    ("/sound leave next", "Change the sound for people leaving"),
    ("/sound", "Say every sound"),
    ("/soundvolume down", "Make the sound pack quieter"),
    ("/soundvolume up", "Make the sound pack louder"),
    ("/channelsound next", "Change the sounds in this channel: all, quieter, mentions, or none"),
    ("/soundsfolder", "Open the sounds folder"),
    # Servers
    ("/servers", "List your servers"),
    ("/server ...", "Switch to one of your servers"),
    ("/nextserver", "Go to the next server"),
    ("/previousserver", "Go to the previous server"),
    ("/connect ...", "Connect to a server"),
    ("/disconnect ...", "Disconnect from a server"),
    ("/reconnect ...", "Connect to this server again"),
    ("/caps", "Say which IRCv3 abilities the server has switched on"),
    ("/sharelink", "Copy a link to this server and channel, to send to a friend"),
    ("/sharelink server", "Copy a link to this server alone, without the channel"),
    ("/addserver", "Add a server from a link you copied"),
    ("/fingerprint", "Say your certificate's fingerprints, and copy one"),
    ("/makecertificate", "Make a certificate, to sign in without a password"),
    ("/forgetcertificate", "Forget the server's own certificate remembered for it"),
    ("/servercertificate", "Say the fingerprint of the server's certificate"),
    ("/raw ...", "Send a line to the server as it is"),
    ("/motd", "Ask the server for its message of the day again"),
    ("/quote ...", "Send a line to the server as it is (the same as /raw)"),
    # Separate windows
    ("/window next", "Go to the next window"),
    ("/window previous", "Go to the previous window"),
    ("/windows", "List the windows"),
    *((f"/window {n}", f"Go to window {n}") for n in range(1, 10)),
    # Scripts
    ("/scripts", "List your scripts"),
    ("/reload", "Load your scripts again"),
    ("/load ...", "Load a script"),
    ("/unload ...", "Unload a script"),
    # Media controls, the most used first (release 9.47.2)
    ("/media pause", "Play or pause your music or video"),
    ("/media next", "Skip to the next song"),
    ("/media back", "Go back to the previous song"),
    ("/media where", "Say how far through the song or video"),
    ("/media forward 30s", "Jump ahead in the song or video"),
    ("/media rewind 30s", "Jump back in the song or video"),
    ("/media shuffle", "Switch shuffle the other way in your player"),
    ("/media shuffle on", "Turn shuffle on in your player"),
    ("/media shuffle off", "Turn shuffle off in your player"),
    ("/media shuffle status", "Say whether shuffle is on, without changing it"),
    ("/media repeat", "Repeat off, all, or this song, in turn"),
    ("/volume up", "Make the computer louder"),
    ("/volume down", "Make the computer quieter"),
    ("/volume mute", "Turn the computer's sound off or on"),
    ("/volume", "Say the computer's volume"),
    ("/media sleep 30m", "Pause your player after a while"),
    ("/media sleep off", "Stop the sleep timer"),
    ("/nowplaying me", "Hear what is playing, without sending it"),
    ("/nowplaying", "Say in this channel what is playing in Spotify, YouTube and others"),
    ("/nowplaying link", "Say in this channel what is playing, with a link to it for others"),
    ("/np", "Say in this channel what is playing, the short way"),
    ("/nowplaying words ...", "Your own words for /nowplaying, or off"),
    ("/songs", "Say the last songs heard"),
    # Scripts
    ("/timers", "List script timers"),
    ("/timers off", "Stop every script timer"),
    ("/scriptraw", "List the scripts you allowed to send raw lines"),
    ("/scriptsfolder", "Open the scripts folder"),
    # The program
    ("/actions", "Find an action by name (this window)"),
    ("/settings", "Open the settings window"),
    # Its tabs, in their order: a section of their own (release 9.49.1)
    ("/settings servers", "Open Settings on the Servers tab"),
    ("/settings speech", "Open Settings on the Speech tab"),
    ("/settings speech details", "Open Settings on the Speech details tab"),
    ("/settings window", "Open Settings on the Window tab"),
    ("/settings starting and closing", "Open Settings on the Starting and closing tab"),
    ("/settings reading keys", "Open Settings on the Reading keys tab"),
    ("/settings buffers", "Open Settings on the Buffers tab"),
    ("/settings typing", "Open Settings on the Typing tab"),
    ("/settings ircv3 features", "Open Settings on the IRCv3 features tab"),
    ("/settings sounds", "Open Settings on the Sounds tab"),
    ("/settings notifications", "Open Settings on the Notifications tab"),
    ("/settings friends", "Open Settings on the Friends tab"),
    ("/settings away", "Open Settings on the Away tab"),
    ("/settings scripts", "Open Settings on the Scripts tab"),
    ("/settings privacy", "Open Settings on the Privacy tab"),
    ("/settings dcc", "Open Settings on the DCC tab"),
    ("/keys", "Say your shortcut keys"),
    ("/bind ...", "Give a key a command, such as /bind F2 /join #python"),
    ("/unbind ...", "Put a key back as it came"),
    ("/help", "Say the help"),
    ("/help window", "Show the help in a window, to read line by line and search"),
    ("/keyhelp", "Key help: each key says what it does instead of doing it, Escape stops"),
    ("/whatsnew", "Say what is new in this version"),
    ("/takeback", "Put a message that is still waiting to be sent back in the typing box"),
    ("/sendwait", "Say how long a message waits before it is sent"),
    ("/sendwait ...", "Choose how many seconds a message waits before it is sent, 1 to 10"),
    ("/fonts", "Choose fonts for the message list, people list, typing box and windows list"),
    ("/textsize bigger", "Make the text bigger"),
    ("/textsize smaller", "Make the text smaller"),
    ("/textsize normal", "Put the text back to its normal size"),
    ("/textsize", "Say how big the text is"),
    ("/textcolours next", "Give the text the next colours, such as yellow on black"),
    ("/textcolours usual", "Put the text back in the usual colours"),
    ("/textcolours", "Say the colours of the text, and the choices"),
    ("/emoji", "Find an emoji by name and put it in the typing box"),
    ("/emoji ...", "Put the emoji that best matches a word in the typing box, such as /emoji smile"),
    ("/update", "Check whether a new version is out"),
    ("/update stable", "Check for a new stable version only"),
    ("/update development", "Check for a new development version too, newer but less tested"),
    ("/register", "Register your nickname with NickServ, or the server itself"),
    ("/verify ...", "Finish registering, with the code the server sent"),
    ("/quit", "Quit the program"),
)


# Release 9.25: the sections of the actions window, in order, each with the command
# words in it. Every action's command word is in exactly one; test_actions.py checks.
SETTINGS_TABS = "Settings tabs"
SECTIONS: tuple[tuple[str, str], ...] = (
    (
        "Channels",
        "join part close channel channels list rejoin topic topicwho oldtopic topics invite kick ban mode "
        "op deop voice devoice unban kickban quiet unquiet "
        "ops channelsettings channelnoise channelsound channelwords channelvoice channelnote history "
        "follow joined busiest quietest active created closeall",
    ),
    (
        "Talking",
        "msg query me amsg notice reply react unreact deletemessage thread answer phrase remind later "
        "reminders tell sayas autofix fix length letters cite slap flip emoji takeback sendwait addline "
        "bold colour shareclient typing waitfor poll "
        "claudeusage",
    ),
    (
        "People and nicknames",
        "nick away awayfor back profile myprofile setname whois info seen last lastgo from whoami nicks "
        "namelast awaylist names people mentioned whosaid talkers stats notify ignore unignore hush "
        "unhush personnote theirtime birthday personsound personvoice lastprivate register verify",
    ),
    (
        "Reading messages",
        "readall readon repeat unread missed peek sayagain catchup snooze snoozeall hidewords count "
        "topwords copylast where pin unpin pinned saved savemessage exportsaved find findnext "
        "findprevious readlog",
    ),
    ("Reading buffers", "buffer bots"),  # release 9.49
    (
        "Moving through messages",
        "jump when ago return gothere oldest newest mark gomark position mentionback mentionnext "
        "friendback friendnext sincemine tenback tennext firstback firstnext "
        "mineback minenext actionback "
        "actionnext longback longnext gapback gapnext toback tonext opback opnext linkback linknext "
        "questionback questionnext speakerback speakernext betweenback betweennext askedback askednext",
    ),
    (
        "The message you are on",
        "jointhis usethis namethis answerthis copythis copyline openthis linkthis aboutthis "
        "privatethis forwardthis notethis answered answeredby unanswered myquestion",
    ),
    ("Speech", "speech speak speakown speakwords faster slower quiethours spell"),
    ("Media controls", "media volume nowplaying np songs"),  # release 9.47.2
    ("Sounds", "sound soundpack soundvolume soundsoff soundwords soundsfolder"),
    ("Links", "links copylink openlink open copy"),
    ("Files and direct chats", "dcc downloads"),
    (
        "Servers",
        "servers server nextserver previousserver connect disconnect reconnect caps fingerprint "
        "sharelink addserver "
        "makecertificate forgetcertificate servercertificate raw motd quote lag ping version"
        " time ctcp bouncer uptime",
    ),
    ("Windows", "window windows closewindow focus clear"),
    (SETTINGS_TABS, ""),  # release 9.49.1: /settings and a tab's name, see section_of
    ("Scripts", "scripts reload load unload timers scriptraw scriptsfolder"),
    (
        "Tools and fun",
        "calc convert roll pick random clock stopwatch until days pomodoro breathe countdown moon morse "
        "todo battery pc pcuptime wifi",
    ),
    (
        "The program",
        "actions settings keys bind unbind help keyhelp whatsnew fonts textsize textcolours logs backup "
        "restore update quit",
    ),
)
SECTION_OF = {word: name for name, words in SECTIONS for word in words.split()}
OTHER = "Your own keys"


def section_of(command: str) -> str:
    """The section an action is in, by its command word, such as "Channels" for /join."""
    word = command.split()[0].lstrip("/") if command.strip() else ""
    if word == "settings" and len(command.split()) > 1:
        return SETTINGS_TABS
    return SECTION_OF.get(word, OTHER)


def in_sections(actions: list[Action]) -> list[tuple[str, list[Action]]]:
    """The actions in their sections, in the order of SECTIONS; empty sections left out."""
    grouped: dict[str, list[Action]] = {name: [] for name, _ in SECTIONS}
    grouped[OTHER] = []
    for action in actions:
        mine = action.description == "Your key"
        grouped[OTHER if mine else section_of(action.command)].append(action)
    return [(name, found) for name, found in grouped.items() if found]


@dataclass(frozen=True)
class Action:
    command: str  # what is run, or put in the typing box if it ends in " ..."
    description: str
    key: str = ""  # such as "Ctrl+K", or "" for none

    def describe(self) -> str:
        """How it is read in the list: "Join a channel, Control+Shift+J (/join)"."""
        typed = self.command.removesuffix(FINISH)
        key = f", {spoken_key(self.key)}" if self.key else ""
        return f"{self.description}{key} ({typed})"


def all_actions(
    bindings: tuple[tuple[str, str], ...], repeat_keys: bool = True, window_keys: bool = True
) -> list[Action]:
    """Every action, each with its key. bindings: your own key choices. The repeat
    keys and the keys for separate windows only count when they are on."""
    off = {name for name, on in (("repeat", repeat_keys), ("window", window_keys)) if not on}
    keys: dict[str, str] = {}
    for key, command, group in key_table(bindings):
        if group in off:
            continue
        keys.setdefault(command, key)
    found = [Action(command, description, keys.get(command, "")) for command, description in ACTIONS]
    listed = {command for command, _ in ACTIONS}
    found += [Action(command, "Your key", keys[command]) for command in keys if command not in listed]
    return found


def search(actions: list[Action], text: str) -> list[Action]:
    """The actions with every word of text somewhere in how they are read."""
    words = text.casefold().split()
    return [action for action in actions if all(word in action.describe().casefold() for word in words)]
