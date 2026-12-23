# SEVERAL SERVERS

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
