# THE WINDOW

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
