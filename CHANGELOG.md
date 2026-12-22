# Simple IRC Client: change log

Written 2 December 2026, covering everything from version 1 up to version 19. Version 20 added 5 December 2026, versions 21 to 44, release 1.0 and version 1.1 the same day.

Each version has its own section, such as "Added in 1.0", and the newest is first. The first 44 were test versions, before release 1.0. Each version says what changed, and whether you have confirmed it working on your own computer. Where it says "not yet confirmed", it passed my tests, but I could not run it on your machine, so only you can say if it really works.

Simple IRC Client is an accessible IRC client for Windows, built for NVDA users. It is written in Python, using wxPython so that NVDA can read its controls. It was built in small steps, and each version is a complete file you can run.

The keys, commands and files of the newest version are in the [quick reference](docs/quick-reference.md).

## Where things stand

- **Confirmed by you:** versions 1, 2, 4, 9, and 20 to 44, and releases 1.0 to 9.50 and 9.52 to 9.60 and 9.63 to 9.77, braille included. Version 20's checklist also covered parts of earlier versions: signing in on a real server (version 18), the Control+L and Control+Shift+C link keys (version 19), quiet mode (version 12), the repeat keys (version 7), and everything you rely on from version 19.
- **Reported broken:** version 11's reconnecting, which version 13 was written to fix. Your release 1.0 check confirmed it now reconnects after a real Wi-Fi drop.
- **Updating on a Mac, version 9.39:** not tried on a Mac yet since it was joined with 9.38.
- **Linux, version 9.19:** since 9.49.2 all the tests, windows included, have been run on a real Linux with a pretend screen. jextern heard 9.49.1 with Orca, and five of the six things on the 9.19 checklist worked fully. For 9.50 Orca 50.3 itself was run here on Ubuntu: messages, the main lists, Control+K, settings, the friends list and the sounds window are all read with their names. Not tried with Orca yet: windows shown as tabs, and braille.
- **Everything else** passed my own tests but is not yet confirmed on your machine. Version 16 behaves identically to version 15 in every test I could run, and with a single server version 17 does too.
- **Real servers:** my own network testing used a fake IRC server I built. Your version 20 check was the first on a real server, and connecting, signing in and joining worked there. Your release 1.0 check added reconnecting after a real Wi-Fi drop, and IRCv3 history and typing on irc.ergo.chat.
- **Sounds, speech, and keyboard shortcuts** can only be checked by you, since I cannot hear them or press the keys. For versions 20 to 44 and releases 1.0 to 9.50 and 9.52 to 9.60 and 9.63 to 9.77 you have, braille included.

## Added in 9.77: a portable installer

- **A second installer for Windows, SimpleIRC-9.77-portable-setup.exe**, as you asked. It asks for a
  folder, such as one on a USB stick, and puts the program there. Your settings, sounds, scripts and
  chat logs stay in that folder too, in SimpleIRC-data. It uses the portable mode from release 2.10,
  so you no longer have to unpack the zip and make portable.txt yourself.
- **Windows does not ask for permission, and nothing is added to it:** no Start menu entry, and no
  entry in the installed apps. To remove a portable copy, delete its folder. The copy you have
  installed, and its settings, are not touched.
- **To update a portable copy,** run a newer portable installer with the same folder. It asks first,
  and your settings are kept.
- **It checks the folder.** It does not go in the folder of an installed program, or in one
  Windows does not let you write to, and it asks before using a folder that has other files in it.
- **/update in a portable copy on Windows now downloads the portable installer,** and says which
  folder to choose. It used to download the usual one, which would have made a second copy.
- **Saved passwords open only in the Windows account that saved them,** as before. On another
  computer, type them again. The last page of the installer says so.
- It is a separate file because the usual installer asks Windows for permission before its first
  page, and a portable copy does not need it. The usual installer has not changed.

**Your checklist**

- [x] Run SimpleIRC-9.77-portable-setup.exe. NVDA reads the folder page, and Windows does not ask for permission.
- [x] Choose a folder and finish. The program starts, asks for your nickname as if new, and the folder has a SimpleIRC-data folder in it.
- [x] Your installed copy still opens with its own settings.
- [x] Run the portable installer again with the same folder. It asks whether to update the copy there, and after Yes your portable settings are still there.

- Status: confirmed by you, 23 December 2026.

## Added in 9.76: tidier Python packaging, and licence headers

Nothing in the program itself changes. The numbers are from the packaging audit of 23 December 2026.

- **A Python source package holds only the program (63).** It used to take everything in the folder
  that .gitignore does not name, private notes included. No release step makes one.
- **The Python package has the right version (64).** It said 1.1. It now reads the number from
  app_info.py, the one place to change it.
- **Every code file starts with a licence header**, as you asked: two comment lines that name
  Simple IRC Client, SympleIRC and the MIT licence. The documents do not have it, so NVDA does not
  read it out there. Nor does requirements-build.txt, which is made by a tool.

**Your checklist**

- [x] The program starts and connects as before, and the title bar says 9.76.
- [x] Open any code file, such as main.py. Its first two lines are the licence header.

- Status: confirmed by you, 23 December 2026.

## Added in 9.75: the publisher name, and the missing licences

- **The Windows installer's publisher is now SympleIRC**, as you asked. Windows shows it in its list
  of installed apps. Nothing in the program itself changes.
- **Updating from an older version is not affected.** Windows knows the program by its AppId, which
  has not changed, so the new version replaces the old one and there is still one entry in the list.
  A test now checks both the publisher and the AppId.
- **The licence of Simple IRC says SympleIRC** as the copyright holder, as you asked.
- **The missing licences are now in the downloads** (number 62 of the packaging audit). The licenses
  folder had none for Python, OpenSSL, or the libraries inside wxPython and cryptography. The
  build stops if it cannot find Python's. On Linux, the libraries from Debian have theirs too, in
  licenses/Debian.

**Your checklist**

- [x] Run the new installer over the version you have. In Windows Settings, Apps, Installed apps, there is one Simple IRC Client, its publisher is SympleIRC, and your settings are still there.
- [x] In dist, open the SimpleIRC-9.75 folder. LICENSE.md says SympleIRC, and the licenses folder has a Python folder with LICENSE.txt in it.

- Status: confirmed by you, 23 December 2026.

## Added in 9.74: the last small faults from the audits

The third and last batch of the small faults from the audits of 22 December 2026. The numbers are
the ones in the audits.

**Scripts**

- **$rand(1,6) (29)** always gave 0. Now it gives 1 to 6, and $rand(a,z) gives a letter. $rand(6)
  still gives 0 to 5.
- **A space after a comma (30)** changed what a function got, so $istok(bob mallory, $nick, 32)
  failed. Now spaces around each value are left out, as in mIRC. What $iif chooses keeps its
  spaces, as before, and a value that is only a space still counts.
- **A script saved in Notepad as "UTF-8 with BOM" (31)** did not load properly. Now it does.

**Servers and settings**

- **Removing a server during a file transfer or direct chat.** It went on, with no way to see or
  stop it. Now the question before removing names what it will stop, and it is stopped.
- **A saved password that could not be unlocked (48)**, such as when the keyring on Linux was
  closed, could not be cleared. Now, when you press OK in that server's window with the box blank,
  you are asked whether to keep what is saved. The same goes for the commands to send after connecting.

**Linux and Mac**

- **An update that fails (27 and 46).** On Linux nothing was said, and on a Mac the program could
  stay closed. Now a copy is always opened again where the system allows it, and when it starts you
  hear why the update did not finish.
- **A Linux update stopped part way (47)**, such as by a power cut, could lose portable settings
  at the next one. Now the next one finds them, and a failed one is undone.
- **VLC on Linux (15)** was called "Media Player". Now it is called VLC.
- **Sound packs on Linux and Mac (28)** with capitals in the file names, such as Join.WAV, were ignored.
  Now they play.

**Your checklist**

- [ ] If you use scripts: in Notepad, make a file called dice.mrc in the scripts folder (/scriptsfolder opens it) with the line: alias dice { echo -a You rolled $rand(1, 6) }. In Save as, choose UTF-8 with BOM. Type /load dice.mrc, then /dice a few times. You hear numbers from 1 to 6.
- [x] In settings, edit one of your servers, change nothing, and press OK twice. Nothing new is asked, and you can still connect.
- The rest needs Linux, a Mac or a file transfer that is still going, so it is only tested here. The Mac part was tested with stand-ins, not on a real Mac.

- Status: confirmed by you, 23 December 2026. The line about scripts is left unticked, as you have not said whether you use them.

## Added in 9.73: eight more small faults from the audits

The second batch of the small faults from the audits of 22 December 2026. The numbers are the
ones in the audits.

**What you type**

- **/convert and commas (20).** /convert 0,125 kg to g answered 125,000 grams. Now it is 125
  grams. A comma as in 1,125 still means a thousand.
- **/days 29 feb (44)** gave the usage message in most years. Now it counts to the next 29
  February there is.
- **/update during a download (26)** could start a second download. Now it says that it is
  already checking or downloading.

**Reminders**

- **After the computer sleeps (40).** On some systems the timers stand still during sleep, so a
  reminder could come hours late. Now it comes within about 20 seconds of waking. A repeating one
  comes once, not once for each time it was missed.
- **A /later message** that came due more than 5 minutes ago, during sleep, is not sent. You are
  told, with its words, as already happens when it came due while the program was closed.

**Links and files**

- **Slow https links (23).** Saying the title of a link is meant to give up after 8 seconds. For
  https it did not, and two slow links held up the titles of others. Now it does.
- **Missing or garbled titles (24).** A link with letters such as ö in it got no title, and a page
  that names its encoding only inside itself was garbled. Both are now read properly.
- **A file offer you missed (25).** If you had part of the file, and it was offered twice before
  you answered, the second offer started from the beginning. Now it carries on, and takes the
  place of the first.
- **More kinds of file are warned about (45)** when someone offers them, as they can run programs:
  .jnlp, .rdp, .iqy, .oqy, .rqy, .slk, .dotm, .xltm, .xlsb, .potm, .ppsm, .ppam, .msu, .pyz, .pyzw,
  .website and .webloc.

**Your checklist**

- [x] Type /convert 0,125 kg to g. It says 125 grams. /convert 1,125 kg to g still says 1,125,000 grams.
- [x] Type /days 29 feb. It counts the days until Tuesday 29 February 2028.
- [x] Type /remind 2m wake up, and put the computer to sleep for about 5 minutes. Wake it. Within about 20 seconds you hear the reminder.
- [x] If you have link titles on (Privacy tab, Alt+W): from another program, or a friend, post https://de.wikipedia.org/wiki/Köln in a channel you are in. You hear its title.
- Numbers 23, 25, 26 and 45 are only tested here, as they need a slow site, a friend or a new version.

- Status: confirmed by you, 23 December 2026.

## Added in 9.72: eight small faults from the audits

The first batch of the small faults still open from the audits of 22 December 2026: the ones you
are most likely to meet. The numbers are the ones in the audits.

**What you hear**

- **Long times (11).** A topic set three years ago was "26280 hours ago". Now it is "3 years ago",
  and shorter times are said as "3 days and 4 hours" or "5 months". This is everywhere the
  program says how long, such as /seen, /last, /topicwho and /uptime.
- **Replies (12).** When someone replied to you, "bob, replying to you: yes", the notification and
  Control+M said "Mention in #python" or "Someone" in place of bob. Now they name bob. /answered,
  /usethis and /mineback work on replies too, and on messages from someone marked as a bot.
- **/hush and notices (13).** Hushing someone did not quieten their notices in a channel, which
  many bots use. Now it does. A notice that names you, and a private one, are still spoken.
- **Messages for a channel's operators (14).** These did not say which channel they were for. Now
  you hear "test, bob, to operators: hello", and they go in that channel's window. So does one you
  send, with /msg @#test hello. They follow what you chose with /speak for that channel. F2 cannot
  reply to one, as the reply would go to everyone in the channel.

**What you type**

- **The same message twice (17).** "Ask before sending the same message twice in a row" did not
  ask if the program had changed what you typed, such as by adding a capital. Now it does.
- **Shift+Enter after Control+Enter (22).** With lines kept, "waves" went out as the words
  "/me waves". Now the kept lines go first, as messages, and then the action.
- **/part in a private conversation (42)** asked the server to leave a channel called bob. Now
  nothing is sent, and it tells you that /close ends the conversation.

**The list of conversations**

- **Someone listed twice (43).** If bob became bobby while you had conversations with both, bobby
  was in the list twice. Now they become one, with the unread messages of both.

**Your checklist**

- [x] Type /topicwho in a channel whose topic is old. It says days, months or years, not hundreds of hours.
- [x] Open a private conversation, such as /query and your own nickname, and type /part. It says you are talking privately, and that /close ends it. Then type /close.
- [x] In settings, on the Keys tab, tick Alt+1 (start with a capital letter) and Alt+2 (ask before sending the same message twice). In a test channel, send hello, then send hello again. You are asked before the second one goes.
- [x] Tick Alt+I on the Keys tab (Shift+Enter sends an action). Type one, press Control+Enter, type waves, and press Shift+Enter. "one" goes as a message, then your name and "waves" as an action.
- [ ] If a bot sends notices in one of your channels, /hush its name. Its notices are shown but not spoken. /unhush undoes it.
- [ ] If someone replies to you with a program that marks replies, and you have replies shown, Control+M names them.
- Numbers 14 and 43 need other people, so they are only tested here unless you happen to meet them.

- Status: confirmed by you with NVDA on Windows, 23 December 2026. The two unticked lines need other people.

## Added in 9.71: asking before your password is sent

Number 4 of the security review. A server can have "Sign in without sending my password" ticked,
Alt+H in its window. If the server did not offer that, or it did not work, the program sent your
password anyway and only told you. Now it asks first.

- **A window asks** whether to send your password to that server, and says why. The buttons are
  Send my password, and Do not send it.
- **It starts on Do not send it.** Enter and Escape mean that too, and no letter presses a button,
  so typing when it comes up cannot send your password.
- **If you send it,** you are signed in, and not asked again for that server until you close the
  program. If you change the server's address, login name or password, you are asked again.
- **If you do not,** you are connected without being signed in. It is not sent if the connection
  drops and comes back either. /reconnect asks again.
- **If you take longer than about 20 seconds,** the server cannot wait, so you are connected
  without being signed in, and it says so. The question stays. Send my password then connects
  again and signs you in.
- **NickServ asks first too.** With "If someone has your nickname, ask NickServ to give it back"
  ticked as well, Alt+R, your password was sent to NickServ to get your nickname back. Now a window
  asks before that, with the same two buttons. If you do not send it, you stay signed in, with the
  nickname you were given. If you already let that server have your password this time, NickServ is
  sent it without another question.
- **Several servers** ask one at a time, and never on top of another window such as settings.
- The box in the server's window now reads "Sign in without sending my password (SCRAM); ask me
  first if it has to be sent". Servers without it ticked sign in as before, with no question.

**Your checklist**

You can try this without your real password. Libera.Chat offers the safer way, so a made-up name
makes it fail.

- [x] In settings, add a server: irc.libera.chat, a made-up login name, any made-up word as the password, and Alt+H ticked. Connect. NVDA reads a question about sending your password, and you are on Do not send it.
- [x] Press Enter. You hear that your password was not sent, and you are connected without being signed in.
- [x] Type /reconnect. You are asked again. Press Escape. It is the same as Do not send it.
- [x] Type /reconnect, and this time choose Send my password. You hear that it could not sign you in, as the name is made up, and it connects.
- [x] Type /disconnect, then close the program and start it again. Connect to that server and leave the question for half a minute. You hear that the server cannot wait, and it connects. Then choose Send my password: it connects again.
- [x] Connect to your own server as usual. Without Alt+H ticked nothing is asked. With it ticked, on a server that offers it, you are signed in without sending your password, and nothing is asked.
- [x] The NickServ question, with your own account on Libera.Chat. In that server's settings tick Alt+H and Alt+R. Add a second server, irc.libera.chat again, with the same nickname and no password, and connect that one first, so it has your nickname. Then connect your own. You hear that someone has your nickname, and a question about NickServ. Press Enter: your password is not sent to NickServ, and you are still signed in.
- [x] Type /reconnect in your own server, and this time choose Send my password. NickServ gives you your nickname back.

If your own server asks about signing in instead, the safer way does not work for your account
there. If you say yes to that, NickServ is not asked about.

- Status: confirmed by you with NVDA on Windows, 23 December 2026.

## Added in 9.70: proxies, including Tor, by the python-socks package

The last approved part of the private proposal on well-known packages. If a server has a proxy
in its settings, such as Tor, our own code used to do the talking to that proxy. Now a package
called python-socks does it, which other people look after and many programs use.

- **You type the proxy the same way:** tor, socks5://host:port, http://host:port or host:port.
  Servers without a proxy connect as before.
- **Tor still does not leak.** The server's name is still looked up by the proxy, never on your
  computer. The tests now check this with a stand-in proxy that fails if it is looked up here.
- **The messages when a proxy fails** are the same plain words as before.
- **One small difference:** a web proxy (http://) is now also told "Python" and "python-socks" with
  their version numbers. Tor and other SOCKS proxies are not, and nor is the IRC server.
- A server address the proxy cannot use, such as one with a part that is too long, is now said in
  plain words.
- One new package, python-socks 3.2.2, which you approved. It needs no other packages.

**Your checklist**

- [x] Start this version and connect to a server without a proxy. It connects and signs in as before.
- [x] Edit a server, put socks5://127.0.0.1:1 in its proxy box, Alt+X, and press OK. You hear that the proxy did not answer, and to check the proxy in this server's settings.
- [x] Empty the proxy box again. The server connects as usual.
- [ ] If you have Tor: with Tor running, put tor in the proxy box. It says it is connecting through Tor, and connects. Some networks refuse people who come through Tor, and then the refusal comes from the network.

- Status: confirmed by you with NVDA on Windows, 22 December 2026. Here it also connected through a
  real SOCKS5 proxy and a real web proxy. A real Tor answered it, but could not reach its own network
  from here, so connecting all the way through Tor has not been tried.

## Added in 9.69: saved passwords on Linux locked by the cryptography package

The next part of the private proposal on well-known packages, which you approved with no
setting. On Linux, with the keyring box ticked, saved passwords were locked with encryption we
had put together ourselves. Now cryptography does it, with a standard method called AES-GCM.
Experts check that package, so if a problem is found a new version fixes it.

- **Only Linux changes.** On Windows and a Mac the system itself locks your passwords, as before.
- **Passwords saved before still open.** They are locked the new way the next time your
  settings are saved. Nobody has to type them again.
- **The key** is still the one in the desktop's keyring. No new one is made.
- Commands sent after connecting, and channel passwords, are locked the new way too, if you
  chose to lock them.
- **Going back to an older version on Linux:** 9.68.6 and older cannot open passwords locked the
  new way. They say so, and the password has to be typed again there.
- The built program's own check, when a release is made, now also locks and opens a test
  password, so a broken package stops the build.
- No new packages: cryptography has been part of the program since 9.68.

**Your checklist**

- [x] On Windows, start this version and connect to a server where your password is saved. You are signed in as before, without typing it.
- [x] Open settings with Control+comma, press OK, then close the program and start it again. You are still signed in without typing your password.

- Status: confirmed by you with NVDA on Windows, 22 December 2026. On Linux I tried it with a real GNOME Keyring: passwords saved by 9.68.6 opened, were locked the new way at the next save, and opened again.

## Added in 9.68.6: the fresh eyes audit

Numbers 49 to 61 of the fresh eyes audit of 22 December 2026. You said "fix them all" the same
day. Each is fixed with tests. No new packages and no new settings.

- **/motd while disconnected.** The next connection read out the whole welcome message, and never
  started your friends list. Now /motd says "Not connected right now."
- **Restoring a backup with chat logs.** An older copy of a day's log went over newer messages.
  Now a log here with messages the backup does not have is left as it is.
- **Several lines sent from a server's status window.** Only the last was kept. Now all of them
  are, and Enter sends them once you are in a channel.
- **"Remember what I typed".** It saved /tell, /answer, /later, /reply and a few more, and what you
  typed in private conversations. Now none of that is saved. Lines saved before this version stay
  until you untick the box, close the program, and tick it again.
- **Saving passwords on Linux.** If the keyring could not lock a new password, you still heard
  "Settings saved", and commands and channel passwords could be saved in the open. Now nothing is
  saved in the open, the ones saved before are kept, and you are told which server it was.
- **The typing click** spoke and played its sound from the network's thread. Now the window's does it.
- **Your own messages while history arrives** could be taken for old ones: not spoken, not logged, or
  with an old time. Now they never are.
- **Commands in a busy channel,** such as /topwords, /whosaid, /from and /active, could stop without a
  word if a message arrived at that instant. Now they read a copy.
- **Received files.** If a file with the same name appeared during a transfer, it was replaced. Now the
  new one gets a number, such as photo (2).jpg.
- **A nickname the network gives you,** such as Guest12345, is no longer asked for after a drop.
- **Messages a script sends** are shown once, not twice, when the server sends yours back.
- **A bot that changes its nickname** is still marked as a bot, and whoever takes its old name is not.
- **A renamed channel** keeps what /stats, /from, /active, /peek and similar know.

**Your checklist**

- [x] Type  /disconnect  and press Enter, then  /motd  and press Enter. NVDA says "Not connected right now." Type  /connect  and press Enter. The welcome message is not read out, and any friends online are announced as usual.
- [x] With separate windows on, go to a server's status window. Type  one  and press Control+Enter, type  two  and press Enter. NVDA says 2 lines are kept. Press Escape. NVDA says they are thrown away.
- [x] On the Speech tab of settings, tick the typing click with the name. When someone starts typing, you hear the click and their name as before.
- [x] Type  /topwords  and press Enter in a busy channel. It answers as before.
- [x] Send a message in a channel. It is shown and spoken as you chose, as before.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.68.5: six smaller faults from the audits

Numbers 10, 16 and 21 of the spot audit, and 38, 39 and 41 of the high audit, both of 22
December 2026. You said "next" the same day. Each is fixed with tests that fail without the
fix. No new packages and no new settings.

- **A slow /nowplaying or /media.** If Windows took over 15 seconds, the whole hidden script was
  read out, about 4,000 characters. Now you hear "Windows did not answer within 15 seconds".
- **Questions before sending.** If one message brought up two questions, such as a big channel
  and several parts, it took 4 presses of Enter, and three questions took 8. Now each is asked
  once, so it takes 3 and 4. If you go to another channel meanwhile, they are asked again.
- **Pasting more than 100 lines.** The rest were left out without a word. Now the window asks
  "Send only the first 100 of 150 lines to #python?".
- **Your nickname after a dropped connection.** If yours was taken and you became Apple_, the next
  reconnect asked for Apple_ and could give you Apple__. Now it asks for your own again. One you
  chose with /nick is still kept.
- **Part-finished downloads.** If the other person did not agree to carry on, and the connection
  then failed, the part you had was deleted. Now it is kept until something new arrives.
- **Closing with /later messages waiting.** "Ask before closing when something is not sent yet"
  now mentions them, unless you chose to keep them for next time.

**Your checklist**

- [x] On the Window tab of settings, tick "Ask before sending several pasted lines" and "Ask before closing when something is not sent yet", and press OK. Copy a text of more than 100 lines, and paste it in a channel. NVDA says "Send only the first 100 of" and how many lines. Press Escape, and nothing is sent.
- [x] Type  /later 30m test  and press Enter, then close the program. NVDA mentions a message for later. Press Enter for No. Type  /reminders cancel all  and press Enter.
- [x] Type  /nowplaying  and press Enter with something playing. It is said as before.
- [x] Type  /nick  and another nickname, and press Enter. Switch your Wi-Fi off and on. You come back with that nickname.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.68.4: history, clock changes and safer saving

Numbers 18, 19 and 32 of the spot audit of 22 December 2026. You approved fixing them the
same day. Each is fixed with tests that fail without the fix. No new packages and no new
settings.

- **/history, or F9, finds older messages.** Before, it asked only for messages newer than the
  last one you had, so it usually found nothing. Now it asks for those from before the oldest
  you have had since you joined, and each time goes further back. If you have none yet, it asks
  for the latest. "No earlier messages" is now spoken when you asked. Fetching history when you
  join is as before.
- **Clock times are right when the clocks change.** /remind at 8:00, typed the night before,
  came at 9:00 or 7:00. Now it comes at 8:00. /later at and /until are right as well.
- **Saving is safer in a power cut.** Each file is now on the disk itself before it takes the old
  one's place, so you have the old settings or the new ones, not an empty file. This covers
  settings, reminders, waiting /tell messages, saved messages and trusted certificates.

**Your checklist**

- [x] On a server that keeps history, such as irc.ergo.chat, join a channel where people have talked, and press F9. NVDA says how many earlier messages came. Press Alt+M and read them with Up.
- [x] Press F9 again. It brings older ones, or NVDA says "No earlier messages".
- [x] Type  /remind at  with a time two minutes from now and a word, and press Enter. NVDA says the reminder at that time.
- [x] Change a setting, press OK, close the program and open it again. The setting is still as you chose.

- Status: confirmed by you with NVDA on Windows, 22 December 2026. The power cut and the night of a clock change were only tried in tests.

## Added in 9.68.3: the first five faults of the high audit

A longer audit on 22 December 2026 found these, its numbers 33 to 37. You approved fixing
them the same day. Each is fixed with tests that fail without the fix. No new packages and
no new settings.

- **A shaky connection no longer loses channels.** Before, if the connection dropped again
  before every channel was joined again, the rest were forgotten without a word. Now each is
  tried again until you are in it, the server refuses it, or you leave it. The channel you
  were typing to comes back too.
- **/register asks before replacing a saved password.** Before, the new password was saved at
  once, so if your nickname was registered already, the right password was lost. The answer
  starts on No, which still sends the registering and keeps the old password. With no password
  saved yet, nothing is asked.
- **Control+J leaves out messages /hidewords hides.** They no longer count as unread, and are
  not read. The other reading keys are as before: "The reading keys skip messages /hidewords
  hides" still decides for those.
- **Restoring a backup** brings back all its channels when channel passwords are locked. Before,
  a server with a channel password kept only the channels it had now. Any other channel with a
  password saved now is kept as well.
- **File transfers and direct chats** go with you after /disconnect and /connect: /dcc says them
  and stops them, and closing the program asks about them.

**Your checklist**

- [x] Type  /hidewords spoiler  and press Enter. Go to another channel, and have someone say a line with spoiler in the first one. Press Control+J. NVDA does not read that line. Type  /hidewords off  and press Enter.
- [x] On a server with a password saved, type  /register  and press Enter, and fill it in with a different password. NVDA asks whether to replace the saved password, with No chosen. Press Enter, and hear that the old password is kept. This really asks the server to register you, so use a test nickname or a nickname that is registered already.
- [x] Join two or three channels, switch your Wi-Fi off and on, and again as soon as you hear "Connected". You end up in all of them.
- [x] Type  /backup  and press Enter, then  /restore  and press Enter, and choose it. Your channels are all still there in the server's settings.
- [ ] If you have a friend to try it with: start a big file with /dcc send, type  /disconnect  and then  /connect.  /dcc still says the file, and  /dcc close  stops it.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.68.2: easier to see

You asked on 22 December 2026 for fixes that help sighted people and people with low
vision, as long as they do not get in the way of the screen readers already supported.
What a screen reader reads, and what each key does, is meant to be just as before.

- **New messages stay in sight.** The message list now scrolls down by itself. Before, new
  messages went below the bottom of the list. Only the picture moves: never the cursor, or
  the line you are on. It does not scroll while the cursor is in the list, or while you
  have scrolled up to read. Scrolling back down, sending a message or going to another
  window starts it again.
- **Sharper text on Windows** screens set larger than 100%. Before, Windows stretched the
  window, which made it blurry.
- **An icon:** a dark blue speech bubble with a yellow number sign, on the window, the taskbar,
  the system tray and SimpleIRC.exe. The names stay the same.
- **The window opens as big as you left it.**
- **Bigger text and strong colours reach further.** The words above each part grow too, the
  tabs and the people list make room, and the background around the parts takes the colour.
- **Wording:** the choice is called "separate windows or tabs" everywhere.
- Left out, as they could change what a screen reader reads or how it moves: a sideways
  scroll bar for long messages, as on Windows it changes what Left, Right and Page Down do
  in the message list; colours for names and mentions; Windows dark mode; the numbers after
  some settings; and two rows of tabs in settings.
- No new packages. Two things are kept by themselves as you close the window: its size, and
  whether it filled the screen.

**Your checklist**

- [x] Press Alt+M, then Down, Up, Home and End. NVDA reads each message as it did before.
- [x] Press Alt+T and wait for a few new messages. NVDA speaks them, and stays in the typing box.
- [x] Press Control+Shift+Up twice, then press Alt+M and Alt+T. NVDA says the same names as before. Type  /textsize normal  and press Enter.
- [x] Press Control+comma, and go through a few tabs and boxes. NVDA reads them as before.
- [ ] If a sighted person can help: new messages stay in sight, and the text looks sharp.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.68.1: the most serious faults two audits found

Two audits of the code on 22 December 2026 found these. Each is fixed with tests that fail
without the fix. No new packages and no new settings.

- **/disconnect then /connect** no longer forgets what it promised to keep: waiting /tell
  messages, timed /ignore and /hush, /snooze and /waitfor. Older messages in the reading
  buffers work with the new connection too.
- **Scripts:** a condition in several parts, such as if ($nick == bob) && ($2 == hi), is
  read whole. isop, ishop, isvoice and ison now work. A comparison this program does not
  know stops the script with an error, and an if without brackets does not load. Before,
  all of these could run commands for the wrong person.
- **Saved passwords on Linux and Mac** are no longer lost if the keyring is not open when
  the program starts. What could not be unlocked is kept, unless you type something new or
  change the server to a different address or account.
- **/invite bob linux** invites to #linux. **/kick #other bob bye** kicks from #other.
  **/join #a, #b** joins both. **/part #test bye for now** sends the whole reason.
- **Nothing is shown as sent when you are not connected**, with /msg, /amsg, /me, /notice,
  /query, /slap and scripts.
- **Control+F4** closes a channel's window without moving you, if you have already gone to
  another window.
- **Sending a file** says "Sent" only when the other person's program confirms all of it. If it never
  confirms anything, you hear that. If they stop early, it says how far they got.
- **Backups:** one that could not be restored is refused when you make it, not when you
  need it. The limit is now 200,000 files, up from 20,000.
- **Restoring a backup** never switches scripts on, or switches off the question before
  a script sends straight to the server. Those stay as they are on this computer.
- **Chat logs** leave out services at an address, such as NickServ@services.dal.net,
  Q@CServe.quakenet.org and X@channels.undernet.org, as what you send them can be a
  password. Logs made before are not changed: delete any that hold one. Channels whose names end in serv are now logged like any other.
- **On a Mac with Python 3.13,** the labels VoiceOver reads and the spell checker load again.
  Python 3.14 and later were not affected.
- **For testing:** tools/linux-orca/run-wsl.sh installs cryptography, which 9.68 needs.

**Your checklist**

- [x] Connect to a server and join a channel. Type  /tell nosuchperson hello  and press Enter. Type  /disconnect  and press Enter, then  /connect  and press Enter. Type  /tell  and press Enter. NVDA says one message is waiting. Type  /tell cancel all  and press Enter.
- [x] In a channel, type  /disconnect  and press Enter, then  /me waves  and press Enter. NVDA says "Not connected, so that was not sent." and nothing says you waved. Type  /connect  and press Enter.
- [x] Type  /join #sirc-one, #sirc-two  and press Enter. You join both. Type  /part #sirc-one bye for now  and press Enter, then  /part #sirc-two  and press Enter. You leave each one.
- [x] Type  /backup  and press Enter, and save it where you like. Then type  /restore  and press Enter, and choose it. NVDA says it was restored, and scripts are on or off as they were before.
- [x] If you have a friend to try it with: send them a small file with /dcc send. NVDA says "Sent" when it has all arrived.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.68: /makecertificate made by the cryptography package

The first part of the private proposal on well-known packages, which you approved with no
setting. /makecertificate used to make its secret key and certificate with our own code,
finding prime numbers and writing the file byte by byte. Now cryptography does it: the
standard Python package for this, checked by security experts, so if a problem is found a
new version fixes it, and the risk is not yours.

- What you type, what you hear, and the file it saves are the same as before.
- Certificates you made before keep working.
- cryptography 51.0.1 is now part of the program. It is pinned to that exact version, and
  locked with checksums in the release build. Its licence is in THIRD-PARTY-NOTICES.md
  and the licenses folder.
- The built program's own check, when a release is made, now also makes a small
  certificate, so a broken package stops the build.

**Your checklist**

This adds a certificate to your Libera account. To take it away afterwards, type  /msg NickServ CERT DEL  followed by the fingerprint NickServ told you.

- [x] Connect to Libera. Type  /makecertificate new  and press Enter. NVDA says it made your certificate, and what to do next.
- [x] Type  /reconnect  and press Enter, then  /msg NickServ CERT ADD  and press Enter. NickServ says the fingerprint was added.
- [x] Type  /reconnect  and press Enter again. You hear "Signed in with your certificate."

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.67: safer backup restore, and one loop for channel settings

From a fresh eyes audit of security, duplicate code and packages. No security holes were
found, and no new packages are needed. Two small things:

- Restoring a backup now turns down a backup holding a file named like a Windows device,
  such as logs/CON.txt, before anything is written. Before, such a changed backup could
  stop a restore partway on Windows. Real backups never hold such names.
- The four per-channel settings (/speak and /channelnoise, /channelwords, /channelnote and
  /channelvoice) are now read from the settings file by one shared loop. Nothing you hear
  or press changes.

**Your checklist**

- [x] In a channel, type  /channelnote test note  and press Enter. Then type  /channelnote  and press Enter. NVDA reads "test note".
- [x] Close Simple IRC and open it again. Go to that channel, type  /channelnote  and press Enter. NVDA still reads "test note". Type  /channelnote off  and press Enter to take it away.
- [x] Type  /backup  and press Enter, and save the backup where you like. Then type  /restore  and press Enter, and choose that backup. NVDA says it was restored, and your servers and settings are all still there.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.66: one list of Windows device names, and tidier message commands

From the audit for dead and duplicate code. No dead code was found. Two things were
written twice:

- Received files and chat logs each had their own list of names Windows keeps for
  devices, such as CON and COM1. The chat log list had drifted and was missing CONIN$,
  CONOUT$, COM or LPT with a small raised 1, 2 or 3, and a name like "CON .txt", so such a
  log could fail to save on Windows. Now both use one list (is_device_name in paths.py).
- Six commands about the person who sent the message you are on (/namethis, /answerthis,
  /answeredby, /notethis, /theirtime and /privatethis) and the two link commands
  (/linkthis and /openthis) each began with the same lines. They now share small helpers.
  Nothing you hear or press changes.

**Your checklist**

- [x] In the message list (Alt+M), arrow to a message someone sent, and press Shift+F12 (/notethis). NVDA reads their
  note, or that there is none, as before.
- [x] On the same message, press Alt+Shift+Y (/answerthis). Their name goes in the typing
  box as before.
- [x] In the message list, arrow to a message with a link, and press Control+Shift+3 (/linkthis). The link goes
  in the typing box. On a message with no link, NVDA says "That message has no link."
- [x] In the message list, arrow to a server message with nobody's name and press Shift+F12. NVDA says why, as
  before.
- [x] With chat logs on, chat in a channel, then open the logs folder. Today's log is there.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.65: people in a private chat

When the People list is on, a private chat now shows you and the person you are
messaging. You can use the list's private-message shortcuts there, and
channel-only operator actions are hidden.

**Your checklist**

- [x] Turn on the People list in Settings, then open a private chat. NVDA should
  read you and the other person's name in the list.
- [x] Choose the other person and press Control+P. The typing box should offer
  `/msg` and their name. Channel operator actions should not appear in the list's menu.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.64: keys that GNOME lets through

Thanks to jextern for testing 9.62 on real GNOME and reporting the keys that
GNOME and Unicode entry take first. On Linux, six affected defaults now use
Ctrl+Alt keys. Windows and Mac keep their existing defaults. Your own saved
key choices are kept. /keys and /keyhelp say the keys this computer uses.

**Your checklist**

- [ ] On Linux, type /keys and check that the six keys begin with Control+Alt.
- [ ] Try /minenext, /actionnext, /longback, /longnext, /questionnext and
  /unignore from the typing box. Their new keys should reach Simple IRC in GNOME.
- [x] On Windows, Alt+F2 still moves to your next message.

- Status: confirmed by you with NVDA on Windows, 22 December 2026. The Linux keys are not yet tried on a real GNOME desktop.

## Added in 9.63: a neutral default nickname

New server profiles now start with Guest instead of Apple. Your saved nicknames
are kept. The first time setup still asks you to choose your own nickname.

**Your checklist**

- [x] Press Control+comma, then Alt+D. NVDA should read Guest in the nickname
  box for a new server. Your existing server nicknames should stay the same.
- [x] Close the window with Escape.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.62: Alt+N works with tabs on Linux

Thanks to jextern for reporting the freeze when windows are shown as tabs, and
for giving us the exact keys that caused it. On Linux, Alt+N and Alt+T now
directly focus the visible Windows pane and typing box. The same keys still work
with the Windows pane shown as a list.

- [ ] With Separate windows set to Yes, as tabs, press Alt+N, then Alt+T. Type
  hello and press Enter. The text should go to the current channel.
- [ ] Try the same keys with Separate windows set to Yes, as a list.

- Status: Linux only, so nothing for you to try on Windows. Confirmed by jextern with Orca 50.3 on Linux, 20 December 2026, with windows as a list and as tabs. Not yet tried by a person with Cthulhu.

## Added in 9.61: GTK accessibility for Orca and Cthulhu

GTK on Linux passes the names of lists and boxes to screen readers through AT-SPI.
Cthulhu already read the program in our Linux test; now Simple IRC sends its speech,
stop and braille requests through Cthulhu's own D-Bus service. Automatic uses that
native service when it is running. Orca still uses Prism, and Speech Dispatcher
remains available. Thanks to Storm for testing Cthulhu and helping
show what Linux screen reader support needed.

- [ ] On Linux with Cthulhu running, open Settings, choose Cthulhu on the Speech
  tab, and press Test voice. Cthulhu should say the test text through its own
  D-Bus interface, and the program should announce that it is speaking with Cthulhu.
- [ ] With Orca, check that Settings, the People list and the message list still
  have readable names.

- Status: Linux only, so nothing for you to try on Windows. The checks passed here with Cthulhu 2026.12.01 and Orca 50.3; not yet confirmed by a person.

## Added in 9.60: server and buffer switch together

When separate windows are on, switching servers now shows that server's
current channel or status window. The Control+1 to 9 repeat keys now read that
channel, and Control+0 repeats its latest mention.

**Your checklist**

- [x] Switch to one server's channel, then press Control+Page Down. NVDA should
  read the other server's current channel or status window, and its messages.
  Press Control+Page Up and check that you return to the first server's buffer.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Added in 9.59: your own server the first time

Storm suggested this, thank you.

- **New:** the first time the program runs, the list of networks begins with "Add your own server: type its address yourself". Press Enter on it and the Add server window opens, with your nickname filled in. Type a name and the address, and press Enter. Escape there goes back to the list.
- **Changed, you asked for this:** Libera is no longer built in. It is still in the list, as one network among the others, but nothing is chosen for you. Escape on the list starts the program without a server, and it says how to add one. Your nickname is kept for when you do.
- If the settings file is damaged, the program now starts without a server too, instead of with Libera. The damaged file is still kept.
- Servers you already have, Libera included, stay exactly as they are.
- **The program's own tests:** they no longer change what you have copied, and on a computer with the faulty processor they stay off its bad core.

**Your checklist**

This uses a pretend first time, so your own settings are not touched. Close Simple IRC first. Then press Windows+R, type  documents\code  and press Enter, and press Enter on the file "try first time".

- [x] Type a nickname and press Enter. NVDA reads "Add your own server" first in the list.
- [x] Press Enter. The Add server window opens, and the nickname box has the nickname you typed. Press Escape: you are back in the list.
- [x] Press Escape again. The program opens and says no servers are set up, and to press Control+comma.
- [x] Press Control+comma, then Alt+D. The nickname box has your nickname, not Apple. Press Escape twice, and close the program.
- [x] Start Simple IRC the way you always do. Your own servers are all there.

- Status: confirmed by you with NVDA on Windows, 19 December 2026. The setup was also run here with real windows on Linux, but not with Orca.

## Added in 9.58: windows too tall for a small Linux screen

Storm asked for Linux fixes, thank you. Adding a server by hand already worked on Linux from the keyboard, with the same boxes as on Windows, but not with a mouse on a smaller screen.

- **Fixed on Linux:** on a screen 768 dots high, such as many laptops have, the window for adding or editing a server was too tall, so OK and Cancel were squashed to nothing at the bottom. Now the boxes scroll, following the keys, and both buttons stay on show.
- **Fixed on Linux:** Settings had the same fault. The last boxes of the Speech details and Window tabs were cut off, and on a screen 600 dots high, of the Typing and IRCv3 features tabs too.
- **Fixed on Linux, running from the source code:** the program now sets the oldest secure connection it accepts, TLS 1.2, itself. It was left to Python, and the Python that comes with some Linuxes, such as Ubuntu 26.04, sets no limit. The downloads, Windows and macOS already needed TLS 1.2. A stricter limit is kept.
- A window that fits the screen is exactly as before, so this is not a setting. Nothing changes on Windows or macOS.

**Your checklist**

On Windows, only that nothing changed:

- [x] Press Control+comma, then Alt+D. NVDA reads the Add server window as before, and Tab goes through the boxes to OK and Cancel. Press Escape twice to leave.

- Status: confirmed by you with NVDA on Windows, 19 December 2026. The Linux fixes were checked here on small pretend screens, with Orca; not yet on a real Linux laptop.

## Added in 9.57: a Linux download for ARM computers

The last of the six Linux ideas.

- **New: SimpleIRC-<version>-linux-aarch64.tar.gz**, for ARM computers running 64-bit Linux, such as a Raspberry Pi 4 or 5. It installs the same way, with sh install.sh, and /update (9.56) picks the right download for the computer by itself.
- `build_linux.py --arm` builds it, in the ARM copy of the same Debian 12, so it runs on most ARM Linuxes from 2023 on. Without --arm the build is unchanged. Both downloads go in the same checksums file.
- The user guide says how to tell which download you need: uname -m says x86_64 or aarch64.
- Nothing changes on Windows or macOS.
- Built here with Docker imitating an ARM processor (about an hour). The new program passed its own check (wxPython, speech, secure connections), and install.sh installed it and it ran, on ARM. Not yet tried on a real ARM computer with Orca.

**Your checklist**

Nothing for you to try on Windows: this version only adds a download for other computers.

- [x] Nothing to check.

- Status: confirmed by you, 18 December 2026. There was nothing to try on Windows. The ARM download was built, installed and run here on an imitated ARM processor; not yet on a real ARM computer.

## Added in 9.56: /update installs on Linux

The fifth of the Linux ideas.

- **New on Linux: /update can install the new version.** With "When /update finds a new version, offer to download and install it" ticked (Privacy tab, Alt+D, off at first), /update asks "Download the new version?", downloads this computer's .tar.gz (x86_64, or later aarch64) to your downloads folder, and keeps it only if it matches the release's checksum. Then it asks "Update now?". Yes checks the file again, unpacks it beside the program, and closes the program; once it has closed, the new version's own install.sh puts it in place and the program starts again. Before, Linux only said where to download it.
- install.sh is the one from 9.51: it puts the new copy in beside the old one before swapping them, keeps portable settings, and never touches ~/.config/SimpleIRC. If it fails, the old copy is still there and starts again, and the reason is saved as update-problem.txt in the program's folder.
- Only a copy installed with install.sh is updated. A copy run from the unpacked folder is only downloaded, like a portable copy on Windows.
- Nothing in the download may be unpacked outside its own folder, and it must hold the version expected (linux_update.py).
- Nothing changes on Windows or macOS.
- Tested here on Linux in Docker with the real install.sh and a pretend program: the update went in, portable settings were kept, the program started again, and a failed install started the old copy. Not yet with a real release downloaded from GitHub, which needs 9.56 itself out first.

**Your checklist**

You cannot try the new part on Windows, as it is for Linux. One quick check that nothing changed for you:

- [x] Type /update and press Enter. NVDA says you have the newest version, or offers the new one, as before.

- Status: confirmed by you with NVDA on Windows, 18 December 2026. On Linux it was checked here with the real install.sh and a pretend program; not yet with a real release from GitHub.

## Added in 9.55: /volume and /wifi on Linux

The fourth of the Linux ideas.

- **New on Linux: /volume** says the computer's volume and whether it is muted, and /volume 40, /volume up, /volume down and /volume mute change it, as on Windows. It asks wpctl (PipeWire, which most Linuxes now use), or else pactl (PulseAudio). It is the default speakers' or headphones' volume. Before, it said "this does not work on Linux yet".
- **New on Linux: /wifi** says the network you are on and its signal in percent, such as "Connected to Home Net, signal 72 percent.", asking nmcli (NetworkManager, which GNOME, KDE and most desktops use). It only asks what NetworkManager already knows: it never searches for networks or changes anything.
- If a tool is missing, or the sound system is not running, you are told which, in plain words. Nothing has to be installed, and nothing new is added to the program.
- The tools are asked in English, so the answers can be read whatever language the computer speaks (linux_volume_wifi.py).
- Nothing changes on Windows or macOS.
- Tested here with pretend wpctl, pactl and nmcli on every system, and on a real Linux for the "not installed" and "not running" messages. Not yet with real PipeWire, PulseAudio or NetworkManager.

**Your checklist**

You cannot try the new part on Windows, as it is for Linux. Two quick checks that nothing changed for you:

- [x] Type /volume and press Enter. NVDA says the computer's volume, as before.
- [x] Type /wifi and press Enter. NVDA says your Wi-Fi network, or that you are not on Wi-Fi, as before.

- Status: confirmed by you with NVDA on Windows, 18 December 2026: /volume and /wifi work as before. On Linux it was checked here with pretend tools, and on a real Linux for the "not installed" and "not running" messages; not yet with real PipeWire, PulseAudio or NetworkManager.

## Added in 9.54: now playing and media keys on Linux

The third of the Linux ideas.

- **New on Linux: /nowplaying, /np, /nowplaying me (Alt+Shift+N), /nowplaying link (Alt+comma) and every /media command** (Alt+Shift+K plays or pauses, Alt+Shift+PageDown and PageUp skip, Alt+Shift+I says how far through). They work with players that tell the desktop what they play over MPRIS, which most Linux players do: Firefox, Chrome, Chromium, Spotify, VLC, Rhythmbox, Elisa and others. Before, they said "unavailable on this platform".
- /media controls the player that is playing, or else one that is paused. Shuffle, repeat (off, all, this song, in turn), forward, rewind, where, and the sleep timer (/media sleep 30m, which only ever pauses) all work, when the player allows them; if it does not, you are told.
- "Tell me when the song playing changes" (Notifications tab, off at first) works on Linux too.
- A browser says the site, such as YouTube, and /nowplaying link sends only a clean link, the same rules as on Windows (song_links.py).
- The players are asked over D-Bus, through GLib, which every Linux desktop has, so nothing new is installed. Only players already running are asked; none is started. Nothing is sent to a channel unless you type /nowplaying or press Alt+comma, as before.
- Nothing changes on Windows or macOS.
- Tested here with a pretend player on a real D-Bus in a Linux container: play, pause, next, shuffle, repeat, where, forward, rewind and the sleep timer all worked. Not yet with a real player on a real desktop.

**Your checklist**

You cannot try this on Windows, as it is for Linux. Two quick checks that nothing changed for you:

- [x] Play something in Spotify or a browser, then press Alt+Shift+N. NVDA still says what plays.
- [x] Press Alt+Shift+K: it still pauses, and again plays.

- Status: confirmed by you with NVDA on Windows, 18 December 2026. On Linux it was checked here with a pretend player on a real D-Bus; not yet with a real player.

## Added in 9.53: going away by yourself on Linux

The second of the Linux ideas.

- **New on Linux: the Away tab's "Mark me away after this many minutes without using the computer"** (Alt+A there). It works on GNOME, which says how long the computer has been unused, on Wayland and X11 alike, and on other desktops running X11, through the X screen saver extension. KDE on Wayland gives no reliable answer, so there it never marks you away, and the box's label says where it works.
- **New on Linux: "Mark me away when I lock the computer, and back when I unlock it"** (Alt+L there). It asks logind, which GNOME, KDE and most desktops tell when they lock, and also the desktop's screen saver, so the screen saver coming on counts as locked.
- Both stay off at first, as on Windows and macOS, and work the same way: you are marked away within 5 seconds, and back as soon as you use the computer or unlock it. A server you marked away yourself with /away is left alone.
- The desktop is asked over D-Bus, through GLib, which every Linux desktop has, so nothing new is installed. It only asks; it never starts anything on the desktop.
- The Away tab no longer says "not on Linux yet".
- **Orca says the People list's name once** (thanks to jextern, who reported it on issue 25 after testing 9.51 with Orca): it said "People in #test, 2 people", then "People" again. Now a list whose words before it already start with its name is given those words as its name, and the People list's name follows its words as you move between channels. The eight Orca tests all pass, with test 6 now checking that the Away tab says where going away works.
- **Talking privately from the People list goes to the typing box** (a bug fix): Enter (when chosen on the Window tab), Control+Q or a double-click opened the private chat but left you in the People list, which is empty for a private chat, so the next Enter said "Choose someone in the people list first". Now you land in the typing box, as Control+P already did. This is on every system.

**Your checklist**

- [x] On Windows, after updating to 9.53, with "Mark me away when I lock the computer" ticked, Windows+L still marks you away and unlocking marks you back.
- [x] With the people list on and "Enter on a name in the people list talks privately with them" ticked (Window tab, Alt+E), go to the People list with Alt+P, arrow to someone and press Enter. NVDA should land you in the typing box. Type hello and press Enter: it goes to them, with no "Choose someone in the people list first".

- Status: confirmed by you with NVDA on Windows, 18 December 2026. On Linux it was checked here in Docker; not yet on a real GNOME desktop.

## Added in 9.52: saving server passwords on Linux

The first of the Linux ideas you asked for after 9.51 ("all of them").

- **New, on Linux only: "Save server passwords, locked with a key kept in the desktop's keyring"**, on the Privacy tab of settings (Alt+S). Off at first: then, as before, server passwords are not saved on Linux and you type them again after a restart.
- **How it works:** the desktop's keyring (GNOME Keyring, KDE Wallet or another one that speaks the Secret Service) keeps one random key, made the first time, named "Simple IRC Client: key for saved passwords". Each password is locked with that key and saved in settings.json, starting "keyring:", the way the Mac does it. The keyring is reached through libsecret, which desktops with a keyring already have, so nothing new is installed.
- **Ticking it tries the keyring at once.** If it cannot be used, the box unticks itself and a message says what is needed.
- **If the keyring is gone later**, such as on another computer, starting says the saved password could not be unlocked, as on Windows and macOS, and the rest of your settings load.
- **Unticking it** forgets the saved passwords at the next save.
- "Lock each server's commands sent after connecting, and channel passwords" (Alt+O) now works on Linux too, with the keyring box ticked.
- The server window and the register window now say that on Linux the password is saved only with the keyring box ticked.
- The Privacy tab's boxes are now shown in the order Tab reaches them: "Say the title of web pages" moved up, above the two lock boxes.
- Nothing changes on Windows or macOS.

**Your checklist**

- [x] On Windows, after updating to 9.52, the Privacy tab reads as before, ending with "Say the title of web pages", then "Lock each server's commands", then the update boxes, and your saved server passwords still work.

- Status: confirmed by you with NVDA on Windows, 18 December 2026. On Linux it was checked here with a real GNOME Keyring in Docker: the key was made once and kept in the keyring, the password was saved unreadable and loaded back.

## Added in 9.51: an easier way to install on Linux

You asked for this after 9.50: on Linux, people had to build the program themselves, which could take most of an hour.

- **New: a Linux download**, SimpleIRC-9.51-linux-x86_64.tar.gz, with everything the program needs inside, Python included. It runs on most Linuxes from 2023 on, on Intel and AMD processors.
- **Installing:** unpack it, then type `sh install.sh` in the folder it makes. It installs for you alone, with no administrator password. Simple IRC Client is then in the applications menu, and the command `simple-irc` starts it.
- **Updating:** a newer version's install.sh replaces the old copy, all at once, so a failed copy never leaves half a program. Your settings, in ~/.config/SimpleIRC, are never touched, and nor is a portable copy's SimpleIRC-data folder.
- **Removing:** `simple-irc-uninstall` takes away the program, the menu entry and the two commands, and keeps your settings.
- **What it packs:** Python, wxPython, the speech library and the picture libraries. It uses the computer's own GTK, display, fonts, sound and accessibility parts, which any desktop with Orca has, so Orca hears it the same way as other programs. Copies of those from the Debian it was built in clashed with newer Linuxes when tried.
- **Without installing:** SimpleIRC/SimpleIRC in the unpacked folder runs it as it is.
- **For building it:** build_linux.py builds it inside Debian 12, in Docker, from the same locked packages and checksums as the Windows build, and tests the new program before packing it. Its line is added to the release's checksums file beside the Windows ones.
- Programs Simple IRC starts on Linux, such as the web browser for links or the sound player, use the computer's own libraries, not the ones packed inside it.
- Secure connections in the Linux download use the certificates the computer trusts, wherever its Linux keeps them, as Arch and Fedora keep them in other places than Debian.
- /update on Linux still only says that a new version is out.
- Nothing changes on Windows or macOS.

**Your checklist**

- [ ] On Windows, after updating to 9.51, Simple IRC works as before, and /whatsnew tells you about the Linux download.

- Status: not yet confirmed.

## Added in 9.50: send a link to what you are playing

- **New: Alt+comma, or /nowplaying link** (/np link is shorter), says in the channel what you are playing, with a link so others can open it: "* Apple is listening to Song by Artist on YouTube: https://www.youtube.com/watch?v=..." It is in Control+K too, under Media controls. /nowplaying and Alt+Shift+N work as before. Your own /nowplaying words are used here too.
- It sends once each time you press it, and only while something is playing.
- **A real link** is sent for YouTube, YouTube Music, SoundCloud, Bandcamp, Twitch and Vimeo in a browser on Windows, when the song's tab is the one showing in its window; the window may be minimised or behind others. On a Mac, for those and the Spotify app.
- **Otherwise it sends a YouTube search** for the song, and says it is a search. The Spotify app on Windows does not tell other programs its link, and neither do most players.
- Only the part of the address that names the song is sent: not your playlist, your place in it, or tracking. Any other page's address is never sent. The browser is only looked at when you ask for a link.
- /nowplaying is still not on Linux.
- Keys with a comma are now said with the word comma, so NVDA reads them.
- **Fixed, on Linux: the names of the lists.** This is the first version tried here with the real Orca. The names added in 9.49.2 went to the wrong place, so Orca said only "table". Now it says Messages, Windows and People.
- **Fixed, on Linux: Alt+M and Alt+N** put you beside the list, where the arrow keys did not move through it. Now they go into it.
- **Fixed, on Linux: answers Orca did not say.** Just after you pressed Enter, Simple IRC and Orca could wait for each other for two and a half seconds, and the answer to a command, such as /nowplaying, was lost. Simple IRC no longer waits for Orca, and the answer is always passed on. Windows and Mac speak as before.
- **jextern's Orca tests** (tools/linux-orca) now switch on the list of windows and the people list, and leave out lists that are hidden.

**Your checklist**

- [x] Play a YouTube video in your browser, go to a channel where a test is fine, and press Alt+comma: your message has the song and a YouTube link.
- [x] Press Control+L: the link is in the list, and opens the right video.
- [x] Play something in the Spotify app and press Alt+comma: your message says YouTube search, with a link.
- [x] Pause it and press Alt+comma: you hear that nothing was sent.
- [x] Press Control+K and type link to it: you hear the action, with Alt+comma.

- Status: confirmed by you with NVDA on Windows, 17 December 2026. The Linux fixes were checked here with Orca 50.3 on Ubuntu, by reading what Orca was about to say. After that, jextern's eight Orca tests found that the Alt key fix had taken the names from the drop-down boxes in settings, and the lost answers. Both were fixed the same day, and all eight pass.

## Added in 9.49.5: no false speech errors with Orca

jextern ran the Linux checklist with Orca, the Linux screen reader, and wrote it up in issue 25. Speaking, sounds, connecting and sending all worked. This fixes what was wrong.

- **Fixed, on Linux: "Speech error: Speak failure" after every message,** though Orca had spoken it. The fault is in Prism, the speech library. The line no longer goes in your messages; it is written once in the connection log.
- If Orca really stops, you still get the speech error, and so does every other way of speaking. Windows and Mac work as before.
- **Fixed, on Linux: with your windows shown as tabs,** Tab stopped on an empty place between the tabs and the messages.
- Tab was also checked on a real Linux. It reaches the Windows and People lists when they are switched on in settings.
- The lists have had names for Orca since 9.49.2, after the version jextern tried.
- **Fixed, on Mac, by arfy (pull request 26): an emoji in what you type put things in the wrong place.** 9.49.3 fixed this on Windows only; a Mac counts an emoji as two places too.
- **Fixed: your own messages on the number row.** With your own messages in the buffers (Alt+M on the Buffers tab, or /buffer mine on), Control+1 to 9 still skipped them. Now they read them as the other reading keys do. Pressing three times, if you chose that, puts just your words in the typing box.

**Your checklist**

- [x] With your own messages in the buffers, send a message in a channel and press Control+1: you hear your message. Control+2 is the one before it.
- [x] Type /buffer mine off and press Enter, then press Control+1: you hear the last message from someone else. Type /buffer mine on to have yours back.
- [x] Have a message come in: NVDA speaks it as before, with no speech error line after it.
- [x] Put an emoji in the typing box, then type a space and teh, and press Control+D: it says teh.
- [x] Type /settings speech details and press Enter, then press Alt+E, Try this voice: it speaks.

On Linux, for someone with Orca:

- [ ] Messages are spoken, with no speech error lines.
- [ ] Tab to the message list: Orca says Messages.

- Status: confirmed by you on 17 December 2026, on Windows. The two Linux lines wait for someone with Orca.

## Added in 9.49.4: buffer keys that really go off, and three small faults

You asked for a check of all the code, old and new. It found three small faults and no security holes. All three are fixed here.

- **Fixed: the warning about two commands on one line** put the cursor in the wrong place if there was an emoji earlier on that line. It is in a server's settings, in the commands to send after connecting.
- **Fixed, on Linux and Mac: a received file with a very long name in Chinese, Japanese or emoji** could not be saved. The name is now cut a little shorter. Chat log names are too.
- **Fixed: /calc** could answer nan to a sum with no answer. It now says it cannot work it out.

You also asked that keys you switch off really go off.

- **Fixed: choosing only some keys to read the buffer** left Control+Up and Down on, reading everything printed. Now only Left and Right, only the number row, and none switch Control+Up and Down off too. The usual way switches them on again. You can still tick Everything printed yourself, on the Reading keys tab (Alt+R).
- **/buffer keys** also says when Control+Up and Down read everything printed.

And #idlerpg/msg was being joined as a channel each time you connected, as it was in that server's Channels to join box.

- **New: a warning about a command in Channels to join**, such as #idlerpg/msg. The program asks before saving the server. No goes back with the command selected, so Delete takes it out; Yes saves it as it is.

**Your checklist**

- [x] Type /buffer keys numbers and press Enter. Control+Up and Alt+Shift+Left read nothing now, and Control+1 still reads the newest message.
- [x] Type /buffer keys usual and press Enter. Control+Up reads everything printed again.
- [x] Open Settings with Control+comma, go to the Buffers tab, press Alt+K, choose Only the number row, and press Enter. Control+Up reads nothing.
- [x] Type /settings servers and press Enter, press Alt+S and choose the server, then press Alt+E. Press Enter to save: it warns you about /msg. Press N, then Delete, then Enter. #idlerpg/msg is left, and not joined again.
- [x] Type /calc 1e999-1e999 and press Enter: it says that is not a sum it can work out.
- [x] Type /calc 12*7+3 and press Enter: it says 87.

- Status: confirmed by you on 17 December 2026.

## Added in 9.49.3: spelling on Linux

You asked for the spelling check to work on Linux, and then for a check of the code. The check found two faults, both on Windows too, and they are fixed here.

- **Control+D and /spell work on Linux,** the same way as on Windows, once you have switched spelling on in settings. They use Enchant, the spelling library most Linux desktops already have, and its dictionary for your language. If there is none for Australian English, say, another English one is used.
- If Enchant or a dictionary is missing, Control+D says which, and what to install.
- Your own words are kept as before.
- **Fixed: an emoji in what you type put things in the wrong place.** Windows counts an emoji as two places and the program counted one. After an emoji, the spelling check said the wrong letters, and Tab, Control+Backspace (if you chose it) and Control+B could work on the wrong part of the line.
- **Fixed: received files go in your real Downloads folder,** even if you moved it to another drive, or your Linux calls it something else. If you already have a SimpleIRC folder in the usual Downloads, it goes on being used.

**Your checklist**

- [x] With spelling switched on, type teh weather and press Control+D: it says teh.
- [x] Press Control+D again: the list of suggestions opens. Choose one and press Enter, and it takes the place of teh.
- [x] Put an emoji in the box, then type a space and teh, and press Control+D: it still says teh.

- Status: confirmed by you on 17 December 2026.

## Added in 9.49.2: no more taking Windows for granted

You asked for the file transfer test to stop assuming a Windows path, and the same for everything like it, since the program is for Windows, Mac and Linux. On Windows only one thing changes: the file transfer warning knows more kinds of file.

- **The tests** use paths that are right on any system, in place of ones such as C:\Files. The pretend IRC server in them now hangs up properly on Linux too. Tests of saved passwords are skipped on Linux, where passwords are not saved yet.
- **What you hear** names the system you are on. On a Mac or Linux it no longer says a key belongs to Windows, or that your password is locked to your Windows account, and the downloads folder has the right slash.
- **On Linux, /battery, /pc, /pcuptime and /morse work.** /morse uses paplay or aplay, and says so if the computer has neither. /volume and /wifi say they do not work on Linux yet.
- **Fixed on Linux:** a sound pack was only found if its folder had the same capitals as the name you typed or chose.
- **Settings on Linux** says that the box for locking commands and channel passwords does nothing there yet.
- **Fixed on Linux, the typing box:** going to it selected everything in it, so the next key you pressed wiped a half-typed message. Bold, colours and emoji wiped it too.
- **Fixed on Linux, for Orca:** lists and boxes had no names. Now each has the same name NVDA gets. Control+K is always one long list there, since Orca cannot read the sections.
- **On Linux and Mac,** nobody else who uses the computer can open your SimpleIRC folder, with its settings and chat logs. Windows did this already.
- **File transfers:** the Careful warning now also covers programs for Linux and Mac, such as .sh, .deb, .dmg and .py, and archives such as .tar and .gz.
- **Tested on a real Linux, windows and all,** on a pretend screen. Every test passed but one, which checks for the exact wxPython version, and that Linux has an older one. Nobody has heard it with Orca yet.

**Your checklist** (on Windows, all the same as before)

- [x] Type /battery: it says your battery, or that the computer has none.
- [x] Type /pc: it says how long the computer has been on, and its memory and disk.
- [x] Type /morse hi: you hear it as beeps.
- [x] Type /settings dcc and press Alt+F: it says Folder for files you receive, blank for Downloads\SimpleIRC. Press Escape.
- [x] Type half a message, press Alt+M, then Alt+T: the half message is still there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 17 December 2026, and every item passed.

## Added in 9.49.1: a Buffers tab in Settings

You asked for a tab for the buffers.

- **The Buffers tab** comes right after Reading keys. It has the settings for the reading buffers: which keys read them (Alt+K), your own messages (Alt+M), bots and services only in their buffers (Alt+V), not speaking them (Alt+U), who counts as a bot (Alt+N), and copy and paste with Control+1 to 0 (Alt+B).
- **Which keys read the buffer you are in** (Alt+K) is one choice box: Left and Right and the number row (as it was, and how it starts), only Up and Down, only Left and Right, only the number row, all three, or none. It takes the place of the boxes for Alt+Shift+Left and Right (Alt+L) and the repeat keys (Alt+P), and starts on how you had those set.
- With Up and Down chosen, Control+Up and Down read the buffer in place of everything printed. The message list still has everything.
- /buffer keys and usual, updown, leftright, numbers, all or none does the same, and /buffer keys says which. They are in Control+K, under Reading buffers.
- Alt+Shift+Up, Down, Home and End keep working when Left and Right are off.
- The settings stay how you set them. They are no longer on the Reading keys tab.
- **/settings buffers** opens Settings on that tab. Any other tab's name works too, such as /settings sounds, and the start of the name is enough.
- **Control+K** has a new section, Settings tabs, with all sixteen.

**Your checklist**

- [x] Press Control+K, type buffers tab, and press Enter. Settings opens on the Buffers tab, on the choice box for which keys read the buffer.
- [x] Tab through it: each setting is read properly, and is set how you had it.
- [x] Choose All three in the choice box and press OK. Control+Up and Down, Alt+Shift+Left and Right, and Control+1 all read in the buffer you are in. Alt+End to another buffer, and they read in that one.
- [x] Choose the one that starts Only Control+Up and press OK. Control+Up reads the buffer, and Alt+Shift+Left does nothing.
- [x] Type /buffer keys usual: it says Left and Right and Control+1 to 0, and Control+Up reads everything printed again.
- [x] Press Alt+M: the box for your own messages changes. Press Escape to keep it as it was.
- [x] Press Control+comma: Settings still opens on Servers. Press Control+Tab until Reading keys, then once more: you hear Buffers.
- [x] Type /settings sounds: Settings opens on the Sounds tab.
- [x] In Control+K, open the section Settings tabs: it has 16 actions. Choose one, and Settings opens on that tab.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 17 December 2026, and every item passed.

## Added in 9.49: six reading buffers, and copy and paste on Control+1 to 0

A test version. You asked for one buffer system, with services, bots, members, mentions and private messages each in their own, and chat for the channel you are in, in place of the old one, with copy and paste.

- **Six buffers**, in this order: Chat, Mentions, Private messages, Services, Bots, Members. **Alt+End** goes to the next and **Alt+Home** to the one before: you hear its name and how many are new. **Alt+Shift+Left and Right** read in it, and so does every other reading key. Each keeps its own place.
- **/buffer** and a name goes straight to one; /buffer on its own says what is in each. All are in Control+K, in their own section, Reading buffers.
- **Control+1 to 9** read the newest messages of the buffer you are in. **Copy and paste:** on the Reading keys tab of Settings, Alt+B, off at first: twice quickly copies, three times puts the words in the typing box. Control+0 does it for your last mention. /repeat copy 1 and /repeat paste 1 always work.
- **Your own messages:** Alt+M on the Reading keys tab, off at first, or /buffer mine on, puts them in Chat and Private messages, so you can read both sides. /buffer mine off takes them out. Both are in Control+K.
- **Control+Up and Down** are called Everything printed in Settings now (Alt+R), and turning them off no longer turns off Alt+Shift+Left and Right.
- **Gone:** Alt+Page Up and Alt+Page Down, as Alt+Shift+Left and Right do the same; the Alt+Shift reading keys going through every channel mixed together, as Control+Up and Down does that; the settings for what they move through, a place for each channel, and skipping bots, as the buffers do those always; and /bots back and next, as /buffer does it.
- **/bots on** is still your choice: it keeps bots and services out of the message list and everywhere but their buffers. /bots quiet now works with /bots off too.
- Each kind keeps its newest 1000 messages, so busy bots never push out what people said.

**Your checklist**

- [x] Press Alt+End six times: you hear Mentions, Private messages, Services, Bots, Members, then Chat with your channel's name.
- [x] In Bots, Alt+Shift+Left reads what a bot said. Go to Chat and back: Alt+Shift+Left carries on from where you were.
- [x] In Members, Alt+Shift+Left says who joined or left.
- [x] In Chat, Alt+Shift+Left reads only the channel you are in, with no bots.
- [x] On the Reading keys tab, tick Alt+M and press OK. Send a message: in Chat, Alt+Shift+Left reads it, among what others said.
- [x] Press Control+K, type my own messages, and choose the one to keep them out: you hear that they are not in the reading buffers.
- [x] In Control+K, the section Reading buffers starts with the next buffer and the one before.
- [x] Type /buffer: you hear which buffer you are in and what is in each.
- [x] In Settings, Reading keys tab, tick Alt+B and press OK. Control+1 once reads the newest message, twice quickly copies it, and three times puts it in the typing box.
- [x] Control+0 twice quickly copies your last mention.
- [x] With /bots on, a new bot message is in the Bots buffer, and not in the message list or Control+Up.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 17 December 2026, and every item passed.

## Added in 9.48.2: bot messages are only in the bot buffer

A test version. You asked that when the bot buffer is on, bot messages are taken out of every other buffer.

- While /bots is on, new bot messages and notices are in the bot buffer and nowhere else. Before, they were still in the message list, the separate windows, Control+Up and Down, Control+M, Control+0, Control+J and /peek.
- This is so even for a bot message that mentions you, and a notice to you alone, such as from NickServ. You still hear those as they arrive, /bots quiet or not.
- The bot buffer now keeps the newest 1000 messages, not 200, as they are nowhere else.
- Chat logs on disk, and commands that look someone up, such as /last, still have them.
- With /bots off, everything is as it was.

**Your checklist**

- [ ] Type /bots on. After IdleRPG says something new, Alt+Page Up reads it.
- [ ] Press Control+Up, then Alt+Shift+Left: neither reads that message.
- [ ] Go through the message list: that message is not there.
- [ ] When IdleRPG names you, you hear it, but Control+M does not list it and Control+0 does not repeat it.
- [ ] Type /bots off: the next bot message is in the message list again.

- Status: version 9.49 took its place before this checklist was marked. What it does is in 9.49, whose last checklist item covers it, and which you confirmed on 17 December 2026.

## Added in 9.48.1: bot messages and notices in a hidden buffer of their own

A test version. You asked for things like bot notices and IdleRPG's level messages to be there to read if you want, but not in Alt+Shift+Left and Right.

- **/bots on** starts it, or the box on the Reading keys tab of Settings (Alt+V). It is off at first.
- It takes every notice from a person, bot or service; messages from bots, on servers that mark them; and messages from the people and in the channels you name, #idlerpg at first.
- **Alt+Page Up and Alt+Page Down** step through it, or /bots back and /bots next. It keeps its own place.
- **/bots add** and a name or channel adds one to the list, and **/bots remove** takes it off.
- **/bots quiet** stops them being spoken as they arrive. Messages that mention you, and notices to you alone, still are. **/bots aloud** brings it back.
- Only new messages go in. Control+1 to 9 leave them out too. Control+Up and Down, and the message list, still have them all.

**Your checklist**

- [x] Type /bots on. You hear that bot messages and notices now go in their own buffer.
- [x] After IdleRPG says something, press Alt+Shift+Left a few times: you do not hear its message.
- [x] Press Alt+Page Up: you hear IdleRPG's message. Alt+Page Down at the newest says "End of bot messages."
- [x] Type /bots add and the name of another bot. Its next message is only in the bot buffer.
- [x] Type /bots quiet: the next bot message is not spoken, but Alt+Page Up reads it. Type /bots aloud to hear them again.
- [x] In Settings, Reading keys tab, Alt+V, Alt+U and Alt+N are read properly.
- [x] Type /bots off: new bot messages are in Alt+Shift+Left again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 17 December 2026, and every item passed.

## Added in 9.48: media controls, and fixes from checking all the code

The stable version, made on 16 December 2026. It has versions 9.47.1 and 9.47.2 below, with nothing else changed.

- Status: you confirmed everything in it, as versions 9.47.1 and 9.47.2, with NVDA on 16 December 2026.

## Added in 9.47.2: media controls in the actions list

Part of the stable version 9.48. You asked for a section for media controls in the actions list (Control+K).

- **Media controls** is a new section, between Speech and Sounds. It has play or pause, next, back, where you are in the song, forward, rewind, shuffle, repeat, the computer's volume, the sleep timer, what is playing, and the last songs.
- These were in Tools and fun before, mixed with other things. The commands and keys are the same.

**Your checklist**

- [x] Press Control+K, then Down to the list. Press M until you reach Media controls, which says it has 22 actions.
- [x] Press Right arrow to open it, then Down. The first is play or pause, with its key.
- [x] With Spotify open, press Enter on play or pause. Your music plays or pauses.
- [x] Press Control+K and type shuffle. The matches are under Media controls.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.47.1: fixes from checking all the code

Part of the stable version 9.48. You asked for a check of the code for bugs, wiring, broken code and security, and of all the old code too. These are the problems it found, now fixed.

Security:

- If the file of remembered server certificates is damaged, a server whose line is damaged is refused, instead of being trusted as if it were new. /forgetcertificate clears the damage.
- A login certificate the program makes for you can be read only by you on Mac and Linux.
- Nobody can send a message with an odd line break in it that looks like several messages in your chat logs.
- /addserver refuses a link whose address has hidden characters in it.

Your files:

- If another program is holding your settings, saved messages, spelling words, reminders or kept messages, this program tries again, and never writes over a file it could not read.
- Damaged saved messages are kept as saved_messages.broken.json.
- A damaged backup is checked first, and puts nothing back. Before, it could put back part of itself.
- What changes by itself while the settings window is open, such as a channel the server renamed, is no longer lost when you press OK.

Other fixes:

- /media repeat says how repeat is set after reading it back from the player, and puts it in the message list, as shuffle does.
- The menu on a message always acts on the message you opened it on, even when new messages arrive while it is open.
- With DCC off, a mistake in its folder, ports or address no longer stops OK in settings.
- Typing the command to check for a new version while a check is already going now says so.
- Making a second login certificate with a very long name no longer freezes the program, and one can be made on 29 February.
- Strange or huge numbers, dates and scripts, and damaged sound packs, no longer cause errors.

**Your checklist**

- [x] Start the program. Your servers, channels and settings are as you left them, and it connects.
- [x] With Spotify open, type /media repeat. You hear how repeat is set, and it is the newest line in the message list. Type it until it is back as you like it.
- [x] In the message list, press the Applications key on a message and choose Copy. Paste it in Notepad: it is that message.
- [x] Open settings, change one thing, and press OK. Open settings again: it was kept. Change it back.
- [x] Type /backup, then /restore, and choose the backup you just made. You hear that it was put back, and your servers are still there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.47: sharing a server with a friend

The stable version, made on 16 December 2026. It has versions 9.46.1 and 9.46.2 below, with nothing else changed in the program. The source code also has arfy8820's script for building the Mac releases.

- Status: you confirmed everything in it, as versions 9.46.1 and 9.46.2, with NVDA on 16 December 2026.

## Added in 9.46.2: sharing a server with a friend

Part of the stable version 9.47, from Fudge's suggestion: share an IRC link with a friend, and a friendly way to add it to the server list.

- **/sharelink** copies a link to the server and channel you are in, such as ircs://irc.libera.chat:6697/#python. /sharelink server leaves the channel out, and /sharelink #channel gives another channel. It is also in the File menu, as Copy a link to share this server.
- The link never has your nickname, login name or any password in it. If the channel needs a password, or the server makes its own certificate, you hear what to tell your friend.
- **/addserver** adds a server from a link you copied, or a whole message with a link in it. You can also type the link or the server's address after it. It is in the File menu too, as Add a server from a copied link.
- The Add server window opens with everything filled in, and first reads what the link gives. Nothing is added or connected until you press OK. The box for accepting the server's own certificate is never ticked for you.
- If that server is already in your list, you hear its name instead.
- This program always connects securely, so a link to one of the usual ports that are not secure is changed to the secure port, 6697, and you hear so.
- When a server is refused because it makes its own certificate, the message now says which box to tick if you trust it.

**Your checklist**

- [x] In a channel, type /sharelink. You hear that a link was copied. Paste it in Notepad: it has the server and channel, and not your nickname.
- [x] Type /addserver. You hear that the server is already in your list, and its name.
- [x] Type /addserver irc.oftc.net. The Add server window opens and reads where the link goes. Tab through it: the name, address, port and your nickname are filled in.
- [x] Press Escape. You hear that no server was added.
- [x] Do it again and press OK. You hear that the server was added, and it connects. You can remove it in settings, on the Servers tab.
- [x] Press Alt+F: both items are in the File menu, and NVDA reads the command with each.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.46.1: /claude usage with a space, and shuffle on, off or status

Part of the stable version 9.47. You typed /claude usage send, with a space between the words, and it was an unknown command.

- **/claude usage** now works with a space, and so does everything after it, such as /claude usage send. /claudeusage as one word still works.
- If a script of yours has its own /claude command, that is run instead, as before.
- **/media shuffle on** and **/media shuffle off** set shuffle, and **/media shuffle status** says how it is set without changing it. All are in the actions list (Control+K). /media shuffle still switches it the other way.
- What you hear about shuffle is now read back from the player after the change, instead of what was asked for, and is put in the message list too. If it did not change, you hear so.

**Your checklist**

- [x] In a channel, /claude usage send: your usage is said there.
- [x] /claude usage: you hear your own usage.
- [x] /claudeusage send, as one word, still works.
- [x] With Spotify open, /media shuffle on: you hear that shuffle is on, and it is the newest line in the message list.
- [x] /media shuffle status: you hear on again, and nothing changes.
- [x] /media shuffle off: you hear that shuffle is off, and it is in the message list.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.46: telling people where to get plain-usage

The stable version, made on 16 December 2026. It has version 9.45.1 below, with nothing else changed.

- Status: you confirmed everything in it, as version 9.45.1, with NVDA on 16 December 2026.

## Added in 9.45.1: telling people where to get plain-usage

Part of the stable version 9.46. You asked for a way people can get plain-usage from IRC.

- **/claudeusage link** says in the channel you are in where plain-usage is, and the line that installs it.
- **!plainusage**: someone who types it, in a channel you are in or to you privately, gets the same in a notice only they see, once a minute at most. Off until you turn it on, with /claudeusage link on or on the Privacy tab (Alt+P). It is apart from !usage, so you can have either one.
- All three are in the actions list (Control+K).

**Your checklist**

- [x] /claudeusage link in a channel: the GitHub address and the install line are sent there.
- [x] /claudeusage link on, then someone types !plainusage: they get them, and the message list says they asked.
- [x] /claudeusage link off: !plainusage is not answered any more.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.45: your Claude usage, and other people's

The stable version, made on 16 December 2026. It has versions 9.44.1 and 9.44.2 below, with nothing else changed.

- Status: you confirmed everything in it, as versions 9.44.1 and 9.44.2, with NVDA on 16 December 2026.

## Added in 9.44.2: asking other people for their Claude usage

Part of the stable version 9.45. You asked to be able to ask for usage too, from people who run Claude with the plain-usage mod.

- **/claudeusage bob** asks bob for theirs, privately. The answer is spoken.
- **/claudeusage ask**, or typing !usage, asks everyone in the channel you are in. Both are in the actions list too.
- **/claudeusage send** now has your name, and the time and date each allowance resets: "Claude: apple has used 75 percent of the five-hour allowance, which resets at 3 PM on Wednesday 16 December, UTC+11", and the same for the week.
- Only people with the plain-usage mod and Simple IRC 9.44.1 or newer, with /claudeusage on, can answer.

**Your checklist**

- [x] /claudeusage and the name of someone who has it set up: you hear that they were asked, and then their usage.
- [x] /claudeusage ask in a channel: !usage is sent there, and you hear the usage of whoever answers.
- [x] /claudeusage send in a channel: it has your name, both percentages, and when each resets.
- [x] Alt+Shift+F12 still says your own.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.44.1: your Claude usage, for people who ask

Part of the stable version 9.45. You asked for a way people can request your Claude usage.

- **!usage**: someone who types it in a channel you are in, or to you privately, gets a notice only they see, with how much of your Claude allowance is used and how long until it resets. Off until you turn it on, with /claudeusage on or on the Privacy tab (Alt+U).
- **/claudeusage** (Alt+Shift+F12) says it to you, and /claudeusage send says it in the channel.
- The figures come from your plain-usage mod, once its new setting "Save the figures for other programs" is on.
- Each person gets one answer a minute at most. People you ignore get none. Only percentages and times are sent.

**Your checklist**

- [x] With the mod's setting on, and after Claude has answered once, Alt+Shift+F12 says your usage.
- [x] /claudeusage on, then someone types !usage in a channel: they get your usage, and the message list says they asked.
- [x] /claudeusage off: !usage is not answered any more.
- [x] /claudeusage send says it in the channel.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.44: security fixes from a review

The stable version, made on 16 December 2026. It has version 9.43.1 below, with nothing else changed.

- Status: you confirmed everything in it, as version 9.43.1, with NVDA on 16 December 2026.

## Added in 9.43.1: security fixes from a review

Part of the stable version 9.44. You asked for a security review, and then for these fixes.

- **Link titles**: a web page made to be slow to search could freeze the program for half a minute, when link titles are on. It no longer can.
- **Restoring a backup**: a server keeps its saved password only if its port, proxy and certificate choice are the same too, not just its address and account. A changed backup could have sent the password through someone else's computer. For a server that differs, you type the password again.
- **Folders on other computers**: they are refused for scripts' sounds and for received files whichever way the slashes lean.
- **Certificate files on other computers** are refused too, as a changed backup could name one. If yours is on another computer, copy it to this one.
- **/poll** goes on counting after /disconnect and /connect. It used to ignore every vote after that.
- **/theirtime South Korea**, New Delhi, Great Britain and Porto Acre say the time there. They used to save a person called South, New, Great or Porto.
- **Link titles** are no longer said for a message /hidewords hides, and an odd page encoding can no longer keep one busy.
- Very long lines full of brackets no longer slow down finding links.
- **/wifi and now playing** start Windows' own programs from Windows' own folder, never one of the same name left beside this program.

**Your checklist**

- [x] With link titles on (Privacy tab), someone posts a normal web link: its title is still said.
- [x] /wifi still says your Wi-Fi network, or that you are not on Wi-Fi.
- [x] With music playing, /nowplaying still says the song.
- [x] Make a backup with /backup, then /restore it: your servers still sign in without asking for a password.
- [x] /theirtime South Korea says the time in Seoul, and /theirtime on its own does not say anyone called South.
- [x] In a channel, /poll tea, coffee, then /disconnect and /connect. Once you are back, someone says tea, and /poll counts it. /poll stop ends it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.43: their time, birthdays and votes

The stable version, made on 16 December 2026. It has versions 9.42.1 to 9.42.3 below, with nothing else changed.

- Status: you confirmed everything in it, as versions 9.42.1 to 9.42.3, with NVDA on 16 December 2026.

## Added in 9.42.3: counting votes

Part of the stable version 9.43.

- **/poll tea, coffee** counts votes in the channel you are in. You ask the question yourself. A message that names just one choice, or is only its number, is a vote. Each person has one vote, their newest; your own messages are not counted.
- **Control+S**, or /poll, says the score. /poll send sends it to the channel, and /poll stop ends it. Nothing else is sent.

**Your checklist**

- [x] In a channel, /poll tea, coffee. After someone says "tea", Control+S says tea 1.
- [x] /poll send puts the score in the channel, and /poll stop ends it.
- [x] Control+K: searching for "poll", "birthday" and "what time" finds the new actions.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.42.2: birthdays

Part of the stable version 9.43.

- **/birthday bob 3 march** saves a birthday. **Control+Shift+Enter**, or /birthday, says them all, the next one first. /birthday bob says one, and /birthday bob off forgets it.
- On the day, you hear "Today is bob's birthday." each time the program starts, or just after midnight if it is running. It waits for your quiet hours to end. Nothing is ever sent.

**Your checklist**

- [x] /birthday, a name and a date, then Control+Shift+Enter: you hear it, and how many days until then.
- [x] /birthday, a name and today's date, then close and open the program: you hear that it is their birthday.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.42.1: what time it is for someone

Part of the stable version 9.43.

- **/theirtime bob London** saves where bob is, then **/theirtime bob** says "For bob in London it is 9:40 PM, Tuesday, 11 hours behind you." Hours from UTC, such as +5:30, work too. **/theirtime** alone says everyone's on this server, and /theirtime bob off forgets one.
- **Alt+Shift+0**, or /theirtime this, says it for whoever sent the message you are on.
- /theirtime Paris says the time in a city.
- It is worked out on your computer, summer time included. Nobody is asked, and nothing was installed for it.

**Your checklist**

- [x] /theirtime and a friend's name and city: you hear the right time there.
- [x] On one of their messages, Alt+Shift+0 says it again.
- [x] /theirtime Tokyo says the time in Tokyo.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.42: stay in your usual channel, and copy any line

The stable version, released on 16 December 2026. It has everything below, which came out first as development versions 9.41.1 to 9.41.3.

IdleRPG's bot seems to take your login only once you are in its channel, so /join goes above the login in the server's commands. But that /join also put you in the IdleRPG channel when the program opened.

- **Stay in my usual channel when these commands join another** (the server's window, Alt+J, off at first): the channel is still joined, but behind the others. You start in the channel you were in before, or the first one in your channels box.
- With it off, nothing changes.
- **Control+C in the message list** copies the line you are on, messages from the server too. Before, only chat messages had a copy key. It is also "Copy this line" in the list's Applications key menu, and /copyline.
- **A warning about two commands on one line.** Your /join and login were on one line, so the login was never sent. The server's window now asks before saving that. No, the first choice, takes you to the second command, where Enter puts it on its own line.

**Your checklist**

- [x] In the IdleRPG server's window, Alt+O: /join and the IdleRPG channel is on the line above your login.
- [x] Alt+J goes to the new box, and NVDA reads it. Tick it and save.
- [x] Close and open the program: you start in your usual channel, not IdleRPG's.
- [x] The IdleRPG bot takes your login, and the +C message is gone.
- [x] Alt+M, go to a server message, Control+C: you hear "Copied" and the line, and Control+V pastes it.
- [x] On a line in the message list, the Applications key: "Copy this line" is there and copies it.
- [x] Alt+T, then /copyline: it copies the line you were on in the list.
- [x] In the server's window, put two commands on one line and press OK: it warns you. No, then Enter, then OK: it saves.
- [x] After 9.42 is published: in 9.41.3, /update finds 9.42 and updates to it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.41.3: development versions in a new place

A development version, to go into the stable version 9.42 with the changes above.

GitHub does not let a published release be replaced, or its tag used again. The plan from 9.40, one release called "development" replaced each time, could not work: 9.41.1 was deleted to make room for 9.41.2, and GitHub refused 9.41.2. 9.41.2 was never published.

- **Each development version is now its own release on GitHub**, with its own tag, such as v9.41.3. Older ones stay.
- **The program looks through GitHub's list of releases** for the newest development version. Stable versions are looked for as before.
- Copies from 9.40 to 9.41.2 look in the old place, so anyone who wants development versions has to get this one by hand, once.

**Your checklist**

- [x] After 9.41.3 is published: in 9.41.3, /update development says you have the newest version, 9.41.3.
- [x] /update stable says yours is newer than the newest one out, 9.41.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.41.2: how long the computer has been on

A development version, to go into the stable version 9.42 with the changes above.

- **/pcuptime** says only how long the computer has been on, such as "The computer has been on for 3 days and 4 hours." /pc still says that with the memory and free space.
- Two tests of Enter and Tab no longer fail when you hold Control, such as to quieten NVDA, while they run.

**Your checklist**

- [x] /pcuptime says how long the computer has been on, and nothing else.
- [x] /pc still says the time, the memory and the free space.
- [x] Control+K: searching for "computer" finds /pcuptime.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

## Added in 9.41: Enter in the people list

You found that Enter on a name in the people list did nothing, though you had chosen for it to talk privately. Windows kept the Enter key for itself, so the list never got it. The tests missed it because they handed Enter straight to the list.

- **Enter in the people list works**: it talks privately with the person if you chose that (Window tab, Alt+E), or puts the name in the typing box if not.
- **Enter in the Windows list, and in the tabs, works too**: it goes to the typing box. It had the same fault.
- Tab, Shift+Tab and the Alt keys move between the lists as before.
- The new tests send Enter and Tab the way Windows does.

**Your checklist**

- [x] Alt+P, choose someone, Enter: a private conversation with them opens.
- [x] Alt+P, then Tab goes to the typing box, and Shift+Tab goes to the messages.
- [x] Settings, Window tab, Alt+E off: Enter on a name puts it in the typing box. Turn it back on after.
- [x] With separate windows or tabs on: Alt+N, then Enter goes to the typing box.
- [x] Alt+T, Alt+M and Alt+P work from the people list.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.40: stable and development versions

You asked for stable and development update checkers.

- **Stable versions** are the finished releases. They are the only ones looked for at first, as before.
- **Development versions** are newer, but less tested. "Look for development versions too" on the Privacy tab (Alt+V), off at first, looks for both, and tells you about the newer one.
- **/update stable** and **/update development** choose for one check only. /update dev works too. /update alone follows the setting. All three are in the actions window.
- If your version is newer than the newest one out, /update says so.
- Development versions go in a pre-release called "development" on GitHub. There isn't one yet. README.md says how to make one.

**Your checklist**

- [x] /update says you have version 9.40, newer than the newest one out, 9.38 (until a newer one is released).
- [x] /update development says there is no development version out at the moment, then what it found about stable versions.
- [x] /update stable checks for stable versions only.
- [x] Settings, Privacy tab: "Look for development versions too" is there, off, and Alt+V goes to it. Turn it on, save, and /update looks for both.
- [x] Control+K: searching for "update" finds all three.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.39: updating on macOS, from arfy8820

- **/update can update the Mac version**, from arfy8820's pull request 24. With "When /update finds a new version, offer to download and install it" on, it downloads the zip for that Mac, checks it against its checksum, then asks again before it replaces the app and opens it again. If the new app cannot be opened, the old one is put back.
- **Mac copies look for new versions on arfy8820's GitHub page.** You chose this on 15 December 2026. Windows and Linux copies still use your page.
- On a Mac too, words not sent yet are asked about before updating, as in 9.38.
- The Mac build now writes a checksums file.

**Your checklist**

- [x] The program starts, connects and closes as before.
- [x] /update says you have the newest version, or which version is out, and names your liseo21 page.
- [x] Settings, Privacy tab: "When /update finds a new version, offer to download and install it" is still there, and kept as you left it.
- [ ] For arfy8820, on a Mac: /update, Yes, Yes closes the program, replaces the app and opens the new version.

- Status: you confirmed it worked with NVDA on Windows on 15 December 2026. The updating itself has not been tried on a Mac since it was joined with 9.38.

## Added in 9.38: updating never closes the program too soon

Checking pull request 24 turned up a mistake in 9.37's "Update now": it started the installer first and closed the program straight after. Fixed:

- **Words not sent yet are asked about first.** With "Ask before closing when something is not sent yet" on, /update asks before the installer starts. No keeps the program open, with your words still there. Before, the installer could close the program anyway.
- **The program stays open until Windows allows the update.** If you say no to Windows, it stays open and says "Not updated". Before, it had already closed, and did not start again.
- The new copy is told to unpack its own files when it starts after an update, not to look for the old copy's.

**Your checklist**

- [x] Nothing else changed: the program starts, connects and closes as before.
- [x] With "Ask before closing when something is not sent yet" on and words in the typing box, /quit still asks, and No keeps the program open.
- [x] When the version after 9.38 is out: /update, Yes, Yes, then No to Windows. The program stays open and says "Not updated".
- [x] Then /update again, saying yes to Windows: the program closes, updates and starts again.

- Status: you confirmed it worked with NVDA on 15 December 2026. You tried the last two items the same day, updating from 9.38 to 9.40, and both passed.

## Added in 9.37: /update can offer to download and install

You asked for /update to ask whether to download the new version.

- **A new choice on the Privacy tab**, off at first: "When /update finds a new version, offer to download and install it" (Alt+D).
- With it on, when /update finds a new version, it asks "Download the new version?" Yes downloads the installer to your downloads folder (Downloads\SimpleIRC, or the folder on the DCC tab). No says "Not downloaded."
- The installer is kept only if it matches the release's checksums file.
- Then it asks "Update now?" Yes checks the file once more and closes the program. The update runs with no installer screens, replaces only the files that changed, keeps your choices, and starts the program again when it is done. Windows asks you to allow it. No leaves the installer in the folder and says where.
- A portable copy is only downloaded, as the update is for the installed program.
- Only /update asks. The once-a-day check never pops up a question. On Mac and Linux nothing changes, as the installer is for Windows.

**Your checklist**

- [x] Settings, Privacy tab: the new box is there, unticked, and Alt+D reaches it.
- [x] Tick it. When a newer version is out, /update asks "Download the new version?"
- [x] Yes: you hear it downloaded and matches its checksum, and the file is in Downloads\SimpleIRC.
- [x] No to downloading: you hear "Not downloaded."
- [x] Yes to updating: Windows asks to allow it, the program closes, and a little later it starts again; /update then says you have the newest version.
- [x] No to updating: you hear "Not updated" and where the installer is.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.36: make your own certificate

You asked for a way to sign in without remembering passwords. Signing in with a certificate was already there, but you had to make the certificate yourself with a tool such as OpenSSL. Now the program makes it.

- **/makecertificate** makes a certificate for the server you are on, saves it in the certificates folder of your settings folder, and sets the server to use it. Then /reconnect and /msg NickServ CERT ADD, and the certificate signs you in from then on. Also in Control+K, in the Servers section.
- It never replaces a certificate you have; /makecertificate new does, making a new file beside the old one.
- Nothing is installed: it is made in plain Python, and checked with a real secure connection in the tests.
- IdleRPG's bot still needs its own login: it does not know about certificates.

**Your checklist**

- [x] On Libera, /makecertificate says it made your certificate, and what to do next.
- [x] /reconnect, then /msg NickServ CERT ADD: NickServ says the fingerprint was added.
- [x] /reconnect again: you hear "Signed in with your certificate."
- [x] /makecertificate a second time says the server already has one.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.35: what the audit found

You asked for an audit of all the code for broken code, security problems, bugs and broken wiring. No security problems or broken code were found. Fixed:

- **Scripts are really off at first now**, as the guide and release notes always said. If you already had them on, your choice is kept.
- **The release check runs again.** It had stopped at its first step since 9.21, because /fonts, /textsize, /textcolours and /soundwords were not in it. It now runs those and the new operator commands, and passes all 32 of its checks.
- **The user guide** now lists /notice, /topic, /names, /invite, /kick, /channels, /servers, /history and /caps, and the keys for /faster and /slower.
- **The tests never play a real sound**, so running the checks no longer beeps.

**Your checklist**

- [x] Your scripts still work if you had them on: Settings, Scripts tab, the box is still ticked.
- [x] The user guide's TALKING part lists /topic, /names, /kick, /channels and /servers.
- [x] /whatsnew says what is new in 9.35.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.34: the cursor stays in the typing box with tabs, again

- 9.28 brought the cursor back when Windows moved it onto the Windows tabs. But Windows often puts it on the tab's empty page instead, which 9.28 missed, so you still landed in the tab list. Now it comes back from there too.

**Your checklist**

- [x] With separate windows as tabs, switch windows with Control+Tab or Alt+1 to 9: you land in the typing box.
- [x] While you type, have someone send you a private message: you stay in the typing box.
- [x] Tab to the tabs and arrow along them: you stay on the tabs.
- [x] /whatsnew says what is new in 9.34.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.33: hide joins, leaves, quits or nickname changes

- **"Always hide these, in every channel"** (Speech details tab, Alt+3), a list with a checkbox for each: joins, leaves, quits and nickname changes. None are ticked at first.
- A ticked kind is hidden in every channel, whatever Control+E says. Hidden lines are still there with Control+Up and Down.

**Your checklist**

- [x] Speech details tab: Alt+3 reaches the list; Space ticks Quits.
- [x] After OK, someone quitting is not shown or spoken, but joins still are.
- [x] Control+Up still finds the hidden quit.
- [x] /whatsnew says what is new in 9.31, 9.32 and 9.33.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.32: joins and leaves for every channel

- **"Joins, leaves and nickname changes in every channel"** (Speech details tab, Alt+9): all of them (as before), only people who talked in the last 10 minutes, or none.
- A channel where you pressed Control+E keeps its own choice. Control+E can now also choose "all" for one channel when the rest hide them.

**Your checklist**

- [x] Speech details tab: Alt+9 reaches the new choice, on "All of them".
- [x] Set it to None and press OK: joins and leaves no longer show in your channels.
- [x] In one channel, Control+E until it says it shows everyone: that channel shows them again, the others still do not.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.31: quick operator commands

- **/op**, **/deop**, **/voice** and **/devoice** give or take away a rank, for one name or several: /op bob alice.
- **/unban** takes a ban away. **/kickban bob reason** bans and then kicks, so they cannot come straight back.
- **/quiet** stops someone talking without kicking them, on servers such as Libera.Chat; **/unquiet** lets them talk again.
- Each works in the channel you are in, or type the channel first: /op #python bob. They are in Control+K under Channels.

**Your checklist**

- [x] In a channel where you are an operator, /voice and a name gives them voice; /devoice takes it away.
- [x] /op and /deop do the same for operator.
- [x] /kickban with a name and a reason bans and kicks them; /unban with the name lets them back.
- [x] /op on its own says how to use it.
- [x] Control+K, Channels, has the new commands.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.30: a command for sounds as words

- **/soundwords**, **Control+Shift+8**, or "Sounds as words on or off" on the File menu, turns sounds as words on or off without opening settings. /soundwords on and /soundwords off choose.
- With it on, each sound the program plays is written in the status bar, which NVDA+End reads. So when you hear a beep, you can tell whether it came from the program.

**Your checklist**

- [x] Control+Shift+8 says "Sounds as words on", and NVDA+End reads the status bar.
- [x] When a sound plays, NVDA+End says which one, such as "Sound: someone left".
- [x] Control+Shift+8 again says "Sounds as words off".
- [x] The File menu has "Sounds as words on or off", with Control+Shift+8, and Alt+F then W does the same.
- [x] /soundwords on and /soundwords off choose; Control+K finds it under Sounds.
- [x] /whatsnew says what is new in 9.30.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.29: which sounds keep their own choice

- You found that people leaving still beeped after you imported the arfy pack. A sound you chose on its own, such as Standard for leaving (one press of F8 does that), keeps playing whatever the pack is.
- **"Tell me which sounds keep their own choice when I change the sound pack"** (Sounds tab, Alt+T), off at first. With it ticked, changing pack with F6, /soundpack or settings also says, for example, "These keep their own choice, not the pack's: Leave sound, Standard. /sound leave pack makes it follow the pack."
- For the project: update_prs.py brings open pull requests up to date after every push to main and every release.

**Your checklist**

- [x] Sounds tab: Alt+T reaches "Tell me which sounds keep their own choice", unticked.
- [x] Unticked, F6 says only the new pack, as before.
- [x] Tick it and OK. Press F8 once, so leaving has its own sound, then F6: it also says the leave sound keeps its own choice, and how to make it follow the pack.
- [x] Type /sound leave pack, then F6 again: it says only the new pack.
- [x] /whatsnew says what is new in 9.29.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.28: the cursor stays in the typing box with tabs

- With separate windows shown as tabs, changing the tab used to move the cursor onto the tabs, on Windows. That happened when you switched windows, and when a new channel or private chat opened. Now the cursor goes back where it was, such as the typing box.
- If you are on the tabs yourself, moving along them with the arrow keys works as before.

**Your checklist**

- [x] Set separate windows to "Yes, as tabs" and connect. While you type, have someone send you a private message: you stay in the typing box.
- [x] Switch windows with Control+Tab or Alt+1 to 9: you land in the typing box, not on the tabs.
- [x] Tab to the tabs and move along them with the arrow keys: you stay on the tabs.
- [x] /whatsnew says what is new in 9.28.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.27: leave out All messages

- **"With separate windows, leave out All messages, the window with every message"** (Window tab, Alt+A), off at first. With it ticked and separate windows on, All messages is not in the Windows list, the tabs, Control+Tab or Alt+1 to 9, so Alt+1 is your first real window.
- Until you connect, All messages is still what the message list shows; once there is another window, you go to it.
- Closing the first window goes to the next one.

**Your checklist**

- [x] Window tab: Alt+A reaches "leave out All messages", unticked. It is greyed out when separate windows are set to No.
- [x] Set separate windows to Yes, tick Alt+A, OK, and connect. Alt+N: the Windows list starts with the server's status, with no All messages.
- [x] Control+Tab goes round the windows and never says All messages. Alt+1 is the status window.
- [x] Untick it again: All messages is first in the list once more.
- [x] /whatsnew says what is new in 9.27.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.26: a tidier settings window

- **Smaller tabs.** The three long tabs are split, so each has fewer checkboxes:
  - Speech: speaking, voices and words. Speech details: the extra things that are said, such as a channel waking up.
  - Window: how the window looks. Starting and closing: what happens when the program starts or closes, and bouncers.
  - Reading keys: the review and reading keys. Typing: the typing box, Tab and asking before sending.
  - IRCv3 features: the newer IRC features, such as echo, replies, reactions and profiles, gathered from the Speech and Window tabs.
- **Choice boxes instead of linked checkboxes.** Six pairs of checkboxes that went together are one choice box each now:
  - Speech tab, Alt+S, Speak new messages: all of them, only mentions and private messages (quiet mode), or none.
  - Speech tab, Alt+1, when someone starts typing: say nothing, a click and their name in the channel you are in, or in every channel.
  - Window tab, Alt+B, separate windows: no, yes, or yes as tabs.
  - Reading keys tab, Alt+H, what the reading keys move through: every channel together, only the channel you are in, or that with a place kept for each channel.
  - Notifications tab, Alt+D, desktop notifications: none, who and where, or with the message too.
  - Away tab, Alt+N, telling your channels when you go away: no, in every channel, or only the channel you are in and the ones listed below.
- **Your settings are kept.** Each choice saves the same settings as the checkboxes did, so nothing changes until you choose something else.
- A few Alt keys moved, where two would have clashed on a new tab: "Check spelling" is Alt+0 on the Typing tab, "Say when people sign in" is Alt+1 and "Show which message a message replies to" is Alt+2 on the IRCv3 features tab.

**Your checklist**

- [x] Control+comma: Control+Tab goes through Servers, Speech, Speech details, Window, Starting and closing, Reading keys, Typing, IRCv3 features, then Sounds and the rest as before.
- [x] Speech tab, Alt+S: the choice says "All of them". Down arrow reads the other two.
- [x] Window tab, Alt+B: the choice says how your windows are now (no, yes, or yes as tabs).
- [x] Reading keys tab, Alt+H; Notifications tab, Alt+D; Away tab, Alt+N: each choice says what you had before.
- [x] Change one choice, OK, then open settings again: it kept your choice, and the program behaves that way.
- [x] Starting and closing tab: Alt+8 is "join again every channel I was in", as before.
- [x] /whatsnew says what is new in 9.25 and 9.26.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.25: Control+K in sections

- **Control+K comes in sections** you can open and close: Channels, Talking, People and nicknames, Reading messages, Moving through messages, The message you are on, Speech, Sounds, Links, Files and direct chats, Servers, Windows, Scripts, Tools and fun, and The program. Each says how many actions it has.
- In the sections, Right arrow or Enter opens one and Left closes it. Enter on an action does it, as before.
- **Typing in the search box** still shows only the matches, with their sections open and the first match chosen.
- **"Show Control+K's actions as one long list, not in sections"** (Window tab, Alt+0), off at first, brings back the old single list.

**Your checklist**

- [x] Control+K: the list says "Actions: all", then how many, "in 15 sections". The sections are closed, starting with Channels.
- [x] Right arrow (or Enter) on Channels opens it; Down reads "Join a channel" and the rest. Left closes it again.
- [x] Enter on "Join a channel" puts /join in the typing box, as before.
- [x] Type "louder" in the search box: only Sounds shows, open, with the match chosen. Enter does it.
- [x] Window tab, Alt+0, tick "Show Control+K's actions as one long list", OK. Control+K is the old single list again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.24: your own colours

- **Colours of the text** (Window tab, Alt+9): usual colours, white on black, yellow on black, green on black, black on white, or black on yellow, for the message list, people list, typing box and windows list.
- **/textcolours** says the colours and the choices; /textcolours next goes to the next (also in the File menu), /textcolours yellow on black chooses one, and /textcolours usual puts them back.

**Your checklist**

- [x] On the Window tab, Alt+9 reaches "Colours of the text", and it says usual colours at first.
- [x] /textcolours next says "The text is now in white on black". The File menu's "Next colours for the text" does the same.
- [x] /textcolours usual puts the usual colours back.
- [x] /whatsnew says what is new in 9.22, 9.23 and 9.24.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.23: sounds as words

- **Show each sound as words in a status bar at the bottom of the window** (Sounds tab, Alt+W, off at first): for people who cannot hear the sounds. Each sound is also written there, such as "Sound: a mention of you, #python, 14:02", even with sounds off. Nothing is spoken; NVDA+End reads it.

**Your checklist**

- [x] On the Sounds tab, Alt+W reaches the new choice, and it is off at first.
- [x] With it on, have someone mention you, then press NVDA+End. NVDA reads "Sound: a mention of you", the channel and the time.
- [x] With it off again, the status bar goes away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.22: text size keys

- **Control+Shift+Up and Control+Shift+Down** make the text of the message list, people list, typing box and windows list bigger or smaller, 2 points at a time, and say the new size. Fonts chosen with /fonts get bigger too.
- **/textsize bigger, smaller and normal** do the same; /textsize on its own says the size. All three are in the File menu.
- Your own key choices (/bind) can now use Control+Shift+Up and Down too. Other arrow keys stay free for reading and typing.

**Your checklist**

- [x] Control+Shift+Up says the new size, and the text looks bigger. Control+Shift+Down makes it smaller again.
- [x] /textsize normal says "Text size normal", and /textsize says the size.
- [x] The File menu has "Text bigger (Control+Shift+Up)", "Text smaller (Control+Shift+Down)" and "Text normal size".
- [x] Close and open the program: the size is kept.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.21: fonts for parts of the window

- **/fonts**, or **Fonts** in the File menu: a window listing four parts of the window, the message list, the people list, the typing box and the windows list (or tabs), each with its font, or "usual font".
- **Choose font** (Alt+C) opens the system's font window for the part chosen; the new font is used at once and kept. **Default** (Alt+D) puts the usual font back.
- Until you choose a font, every part looks as before. Speech and braille do not change.

**Your checklist**

- [x] /fonts opens the Fonts window, and the list says "usual font" for all four parts.
- [x] The File menu has "Fonts... (/fonts)", and it opens the same window.
- [x] Choose "People list", press Alt+C, pick a bigger size and press Enter. The list now says the font and size, and the people list looks bigger. The other parts do not change.
- [x] Close the program and open it again: the people list keeps its font.
- [x] In the Fonts window, choose "People list" and press Alt+D. It says "usual font" again.
- [x] /whatsnew says what is new in 9.21.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

## Added in 9.20: macOS support, from arfy8820

- **macOS, with VoiceOver**, from arfy8820's pull request 21, merged on 14 December 2026. It runs as SimpleIRC.app, keeps saved passwords in the Mac's keychain, and uses Mac keys such as Command. arfy8820 tested it on a Mac. The build is `build_macos.py`.
- **On Windows, two changes on the Notifications tab:** "Read the FastPlay window for playback reporting" (Alt+W, off at first) lets /nowplaying read FastPlay's window. The desktop notification choice is now Alt+D, where it was Alt+W.
- Before merging, check.py passed on Windows (1,865 tests, pyright on Windows and as if on Linux), and the Windows release built and passed its own check.

**Your checklist**

On Windows, with NVDA:

- [x] Messages are spoken, and the keys work as before.
- [x] On the Notifications tab, Alt+D is the desktop notification choice and Alt+W the FastPlay choice, off at first.
- [x] With the FastPlay choice on and FastPlay playing, /nowplaying says the song.

- Status: you confirmed it worked. You tested the Windows side with NVDA on 14 December 2026, and every item passed. The Mac side was tested by arfy8820.

## Added in 9.19: first steps on Linux, with Orca

- **Runs on Linux, from the source code.** Everything for Linux sits behind a check for which system it is on, so Windows works exactly as before. The user guide's new part, "On Linux, with Orca", says how to start it.
- **Speech:** on Linux, "Speak with" offers Automatic, Orca and Speech Dispatcher, through the same speech library (prismatoid 0.18.4, which already supports Linux). Speech Dispatcher's voice and speed can be chosen.
- **Sounds** are played with paplay, or aplay if there is no paplay, one at a time as on Windows.
- **Folders:** /soundsfolder, /scriptsfolder, /logs and /downloads open the folder with xdg-open on Linux. The four now share one small helper (ui/desktop.py), shaped like the Mac pull request's, so the two can meet.
- **Settings** are kept in the SimpleIRC folder inside .config in your home folder (or XDG_CONFIG_HOME).
- **Not on Linux yet:** server passwords are not saved, since nothing locks them there (the server window says so); idle and lock away (the Away tab says so); the system tray, when the desktop has none; and the Windows-only commands, which already say they need Windows.
- **Checks:** check.py now also runs pyright as if on Linux, and tests/test_linux.py checks the Linux parts, pretending to be Linux.
- **No new dependency.** On Linux, installing wxPython builds it from its source, which needs the GTK 3 development packages.

**What could not be checked:** this computer runs Windows, so nothing was run or heard on Linux. The tests only pretend to be Linux. Whether Orca reads the window, speaks, and shows braille can only be found on a real Linux computer.

**Your checklist**

On Windows, with NVDA (nothing should have changed):

- [x] Messages are spoken, and the Speech tab offers the same choices as before.
- [x] A sound plays when a message comes in.
- [x] /soundsfolder opens the sounds folder.
- [x] In a server's window, the password box still says "saved locked to your Windows account", and a password is still remembered after a restart.
- [x] /whatsnew says what is new in 9.19.

On Linux, with Orca 49 or later (once you or someone else has a Linux computer):

- [ ] The program starts with the commands in "On Linux, with Orca", and Orca reads the window, the message list and the typing box.
- [ ] Messages are spoken. The Speech tab offers Automatic, Orca and Speech Dispatcher, and each speaks.
- [ ] A sound plays when a message comes in.
- [ ] Connect to a server, join a channel, and send a message.
- [ ] /soundsfolder opens the sounds folder in the file manager.
- [ ] /nowplaying says it needs Windows, and the Away tab says idle away is not on Linux yet.

- Status: the Windows part is confirmed. You tested it with NVDA on 14 December 2026, and every item passed. The Linux part is not tried yet.

## Added in 9.18: announce away in one channel only

- **Announce it only in the channel I am in and the channels below** (Away tab, Alt+O, off at first): with "Tell my channels when I go away" on, the away and back messages go only to the channel you are typing in, not to every channel. Some servers, such as blufudge, disconnect you for the same line in every channel at once, as if it were /amsg.
- **Also announce it in these channels** (Away tab, Alt+E, empty at first): with Alt+O on, the channels named here, separated by spaces, hear it too, if you are in them. In a private conversation, only these get it. "Never announce it in these channels" still wins.

**Your checklist**

- [x] On the Away tab, Alt+O and Alt+E reach the new choice and box. Alt+O is off and the box is empty at first.
- [x] With Alt+N and Alt+O both on, in a channel: /away test, then /away. Only that channel gets the two messages, and you stay connected.
- [x] With Alt+O on, put a second channel you are in into the Alt+E box. In a channel: /away test, then /away. Both channels get the messages, and your other channels do not.
- [x] With Alt+O on and the Alt+E box empty, in a private conversation: /away test, then /away. No channel gets a message.
- [x] /whatsnew says what is new in 9.18.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 14 December 2026, and every item passed.

## Added in 9.17: rejoin every channel after a restart

- **Join every channel again** (Window tab, Alt+8, off at first): "When the program starts, join again every channel I was in when I closed it". Closing the program, such as to install an update, keeps every channel you are in on every server. The next start joins them again, along with each server's saved channels.
- A server that was not connected when you closed keeps the channels it had last time.
- Private conversations are not joined again, and a channel with a password comes back only if the password is in the server's saved channels.

**Your checklist**

- [x] On the Window tab, Alt+8 reaches the new choice, and it is off at first.
- [x] With it on: join two channels by hand with /join, close the program, and open it again. Both channels are joined again, along with your saved ones.
- [x] Part one of them with /part, close and open again. Only the other one comes back.
- [x] With it off: join a channel by hand, close and open again. It is not joined, as before.
- [x] /whatsnew says what is new in 9.17.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 14 December 2026, and every item passed.

## Added in 9.16: channels that never hear you go away

- **Never announce it in these channels** (Away tab, Alt+C, empty at first): with "Tell my channels when I go away" on, the channels you name here, separated by spaces, such as #idlerpg, never get the away or back message. Every other channel still does. Capitals do not matter.

**Your checklist**

- [x] On the Away tab, Alt+C reaches the new box, and it is empty at first.
- [x] With announcing on and #idlerpg in the box: /away test, then /away. Nothing is posted in #idlerpg, and your other channels get both messages.
- [x] Close and open settings again: the box still has #idlerpg.
- [x] /whatsnew says what is new in 9.16.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 14 December 2026, and every item passed.

## Added in 9.15: the cursor and notifications

Once, typing meant for Discord went into Simple IRC. The program has no keys that work while another program is in front. The only way it comes forward by itself is when a notification is chosen (or the tray icon), and then the cursor goes to the typing box. So the likely cause is a notification chosen while you typed.

- **Choosing a notification does not bring the program in front** (Notifications tab, Alt+N, off at first): it still goes to that conversation, and says so, but leaves you in the program you were using.
- **Put the cursor in the typing box** (Notifications tab, Alt+Y, off at first): when you come back to the program with Alt+Tab or the taskbar, and when you switch windows by key, such as Control+Tab or Alt+1. Not while you arrow through the Windows list or tabs, so you can still move through them; Enter there already takes you to the typing box. Not while a dialog of the program is open.
- No new hotkey: both are things you set once, so they are only in settings.

**Your checklist**

- [x] In settings, Notifications tab, Alt+N and Alt+Y reach the two new choices, and both are off at first.
- [x] With Alt+Y on: put the cursor in the message list, Alt+Tab away and back. The cursor is in the typing box.
- [x] With Alt+Y on and separate windows on: from the message list, Control+Tab to another window. The cursor is in the typing box.
- [x] With Alt+Y on: arrow through the Windows list. The cursor stays in the list.
- [x] With Alt+N on: get a mention while another program is in front, and choose the notification. You stay in the other program; Simple IRC says "Now talking in" that channel.
- [x] With Alt+N off: choosing a notification brings Simple IRC forward, as before.
- [x] /whatsnew says what is new in 9.15.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 14 December 2026, and every item passed.

## Added in 9.14: a locked build, and GitHub's protections

You asked for jextern's two issues to be fixed, and said yes to each part.

- **Issue 19, the build's lock file:** requirements-build.txt holds the exact version and SHA-256 checksum of every package in a release build: wxPython, prismatoid, PyInstaller and the eight they need. They are the versions you build with now. pip refuses any file that differs from them, and build_exe.py stops before building if a different version is installed. requirements-build.in lists the packages chosen by hand; the lock file is made from it with pip-tools, installed in .venv for this. The README says how to install for a build and how to change a version. Two new tests check the lock file and that the build stops on a different version.
- **Issue 15, GitHub's settings for SympleIrc:** private vulnerability reporting is on, so SECURITY.md's "Report a vulnerability" button is there. The main branch cannot be deleted or force-pushed. Version tags (v and a number) cannot be moved or deleted. Published releases are immutable: their files cannot be swapped. Normal pushes, new tags and new releases work as before.

**Your checklist**

- [x] On the SympleIrc page on GitHub, the Security tab has a "Report a vulnerability" button.
- [x] Building 9.14 works (build_exe.py), and the next push and publish work as usual.
- [x] /whatsnew says what is new in 9.14.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.13: the documents as Markdown

You asked for every .txt document to be Markdown, for good.

- **USER-GUIDE.md, RELEASE-NOTES.md, README.md, THIRD-PARTY-NOTICES.md and LICENSE.md** replace the .txt files, and tests/certificates/README.md too. The headings in capitals now start with # signs (one for the title, two for a part or a section, three for a section of the guide), and a blank line comes before each indented key table, so it shows as a table. Nothing else changed: in Notepad they read as before. In a web browser or a Markdown viewer the headings are real, and NVDA's H key moves between them. The licence was only renamed, as its capital paragraphs are not headings. The certificates' fingerprints.txt is a data file, not a document, and stays.
- **The program** reads its "what's new" from RELEASE-NOTES.md, and understands the # headings.
- **The installer** puts the .md files in, and the Start menu's "Simple IRC Client user guide" opens the guide in Notepad, as Windows may have no program for .md files and would ask which to use. Installing over an older version takes the old .txt copies away.
- **The build, pyproject.toml and the documents themselves** use the new names.
- **Pull request 20 (from jextern), merged at your yes**: versions 1 to 8.9 of this change log and their plans moved, word for word, into CHANGELOG-ARCHIVE.md and PLAN-ARCHIVE.md, checked line by line with none lost, and a CLAUDE.md of notes for Claude was added. 9.13 went on top of it, and CLAUDE.md was corrected: the .md names, the project's own way of running one test file, your name in place of guessed pronouns, and that documents are Markdown.

**Your checklist**

- [x] Open USER-GUIDE.md in Notepad: it reads as before, with # before each heading.
- [x] After installing 9.13, the Start menu's user guide opens in Notepad.
- [x] /whatsnew says what is new in 9.13.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.12: copying in What you missed, conversations and logs

You asked for copying and easier reading with NVDA in the history window, which you said was What you missed (Control+M), and then in the other windows offered: the conversation window (Control+F2) and the chat log lists (Control+O, and the list of what a search found). The log itself was already a text box you can copy from; the lines you typed, for Up and Down, are not a window.

- **"Copy this message"** (Alt+P), or Control+C in the list, copies the message you are on as it is read, closes the window and says "Copied.", as the other windows that copy do.
- **"This message in full"** (Alt+T), a read-only box under the list, holds the message you are on and follows the list. NVDA reads it word by word or letter by letter, and you can select part of it and copy that with Control+C.
- **/open link said "Unknown command"**: you asked why. Written with a space, it was read as a command called /open, which did not exist; /openlink, as one word, worked. Now /open link and /copy link, with a space, do what /openlink and /copylink do, and so do /open and /copy on their own or with a number.
- **The same in the conversation window and the chat log lists**: there, Copy is Alt+P and the box is Alt+T too ("This line in full" in the log lists). The three windows share one piece of code (list_reading.py).

**Your checklist**

- [x] Press Control+M, go to a message, and press Control+C: you hear "Copied.", and pasting gives that message.
- [x] Press Control+M again, then Alt+T: you can read the message word by word, and select and copy part of it.
- [x] Alt+P copies too.
- [x] In the conversation window (Control+F2) and the chat logs (Control+O), Alt+T and Alt+P do the same.
- [x] After someone posts a link, type /open link: it opens, instead of "Unknown command".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.11: tabs on their own

You asked for tabs to work even with separate windows off.

- **The tabs choice works on its own**, renamed "Windows as tabs, for each server, channel and conversation" (Window tab, Alt+5). Ticking it turns separate windows on, with Control+Tab, Alt+1 to 9, Control+F4 and the rest, whether "Separate windows" (Alt+B) is ticked or not. It is no longer greyed out, and the choices that need separate windows (hearing only the window you are in, leaving out the line count) are usable when either is ticked. With both unticked, there is one message list, as before.

**Your checklist**

- [x] Untick "Separate windows" (Alt+B), tick the tabs choice (Alt+5) and press OK: Alt+N reads a tab, and Control+Tab moves between windows.
- [x] Untick both: one message list, as before, and no tabs.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.10: your channel and server in the title bar

You asked for the title bar to say Simple IRC, its version, your channel and your server. It already said "Simple IRC Client version" and the number.

- **"The title bar also says your channel and server"** (Window tab, Alt+6), off at first: the title bar becomes, for example, "Simple IRC Client version 9.10, #python, Libera", or "bob, private" in a private conversation, or only the server before you join a channel. It follows you as you move, and changes only when what it says changes. Off, the title bar is as before.
- **"Moving to a window says its name without how many lines it has"** (Window tab, Alt+7), off at first: you asked to remove the line count, such as "12 lines", said when you move to a window with Control+Tab, Alt+1 to 9 or /window. Ticked, you hear only the window's name. It needs separate windows.

**Your checklist**

- [x] Tick the new choice on the Window tab (Alt+6) and press OK, then press NVDA+T: you hear the version, your channel and the server.
- [x] Go to another channel or a private conversation and press NVDA+T again: it has changed.
- [x] Untick it: NVDA+T says only the program and its version.
- [x] Tick "Moving to a window says its name without how many lines it has" (Alt+7), then press Control+Tab: you hear the window's name with no "lines".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.9: Control+F4 closes a tab

You asked for Control+F4 to close tabs.

- **Control+F4, or /closewindow**, closes the window you are in, with separate windows on, tabs or list. A channel you are still in is left first, and its window closes once the server says you have left. A private conversation is ended. All messages and a server's status window stay open, and say so. Without separate windows, it says how to turn them on. It is in /help, the actions list (Control+K), /keys and the user guide, and can be changed with /bind like any key.
- Leaving a channel another way, such as /part, still keeps its window, as before.

**Your checklist**

- [x] With separate windows on, go to a channel's tab and press Control+F4: you hear that you left it, and the tab is gone.
- [x] In a private conversation's tab, press Control+F4: it is closed.
- [x] On All messages, press Control+F4: you hear "All messages stays open."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.8: the separate windows as tabs

You asked for tabs for window management. Separate windows (Window tab, Alt+B) already gave each server, channel and private chat its own window, chosen from a list; you asked for real tabs as well.

- **"Show the separate windows as tabs instead of a list"** (Window tab, Alt+5), off at first: the Windows list becomes a row of tabs, which NVDA reads as tabs, with the same names and counts of new messages and mentions. Alt+N goes to them, Left and Right choose a window, Enter goes to the typing box, and Control+Tab and Alt+1 to 9 work as before and move the tabs with them. The tabs' pages are empty and Tab never stops on them. It needs separate windows, and is greyed out in settings without them.

**Your checklist**

- [x] Tick Separate windows (Alt+B) and the new tabs choice (Alt+5) on the Window tab, and press OK: Alt+N reads a tab, such as "All messages, tab, 1 of 4".
- [x] Press Right: the next window is shown, and its tab is read.
- [x] Press Control+Tab in the typing box, then Alt+N: the tab has moved too.
- [x] Untick the tabs choice: the Windows list is back.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.7: /motd

You asked for a command that passes /motd straight to the server.

- **/motd** sends MOTD to the server, and the message of the day it sends back is shown and spoken, line by line, ending with "That is the end of the message of the day." /motd and a server's address asks that server. It is in /help, the actions list (Control+K) and the user guide.
- When connecting, the message of the day is still left out, as before. Asking again does not count as connecting, so the friends list is not checked again.
- /raw and /quote, which already sent any line to the server as it is, were missing from the user guide; they are there now.

**Your checklist**

- [x] Type /motd: you hear the server's message of the day, then that it has ended.
- [x] Your friends are not announced again afterwards.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.6: the help in a window, line by line

You asked for an easier way to read /help with NVDA. It was read aloud as one paragraph of about 25,000 characters, with no way to move back, skip or search.

- **/help window** shows the help in a window: one sentence a line, read with the arrow keys; a search box (Alt+S) keeps only the lines with every word you type, and the list's label says how many match; Copy (Alt+C) copies the line you are on; Escape closes it. It is also in the actions list (Control+K).
- **"F1 and /help open the help in a window"** (Window tab, Alt+4), off at first: F1 and /help open the window instead of reading it all aloud. Without it, the spoken help ends by mentioning /help window.

**Your checklist**

- [x] Type /help window: the list comes up, and the arrow keys read one sentence at a time.
- [x] Press Alt+S and type "mention": only lines about mentions are left, and Alt+H says how many.
- [x] Press Escape: you are back in the typing box.
- [x] Tick "F1 and /help open the help in a window" (Window tab, Alt+4), and press F1: the window opens.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

## Added in 9.5: a choice of how often the typing click says the name

You asked why a name such as arfy was said again and again. It was the typing click (Speech tab, Alt+1), which you have on: it says the name each time someone starts typing, and their program says they have stopped whenever they pause or send a message, so a busy person's name comes back nearly every message. You asked for a choice.

- **"Say the name with the typing click"** (Speech tab, Alt+9): every time (as before, and the default), at most once a minute for each person, or never, only the click. The click itself is not changed.

**Your checklist**

- [x] With the typing click on, choose "At most once a minute for each person" (Alt+9): someone typing several messages is named once, and you still hear the click each time.
- [x] Choose "Never, only the click": you hear only the click.
- [x] Choose "Every time": it is as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 9.4: closing the channel list no longer crashes

You found that opening the channel list with its key and closing it with Escape crashed the whole program. I made it happen again in a test: the search timer could go off after the window was gone, and touching the list that was no longer there damaged the program's memory (Windows code 0xc0000374), with no message in the log.

- **The channel list** (F11): both its timers now belong to the window and are stopped before it closes, whether by Escape, Close or joining; and they do nothing once it is closing. 20 rounds of opening and closing it while the list arrives no longer crash.

**Your checklist**

- [x] Press F11, wait a moment, and press Escape: the program keeps running.
- [x] Press F11, type a few letters in the search box, and press Escape at once: the program keeps running.
- [x] Press F11, choose a channel and press Enter: you join it, as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 9.3: security fixes from GitHub issues 16 to 18

You asked me to fix the new issues 16, 17 and 18. Each was checked against the code, and each was real. Fixing 17 turned up a worse mistake of mine from 9.1.

- **Link titles** (#17): the check that keeps titles off your own computer and home network never actually ran in 9.1, because Python replaced it on each connection; the test only checked it on its own. It runs now, and a test fetches from this computer to prove it is refused. The 8 second limit now covers a site's slow first reply too: its connection is cut when time is up.
- **File transfers** (#16): a computer on your own network can take a file you offered only when the person seems to be on it too: the server sees them at a private address or at the same address as you, or the server itself is on your network.
- **Remember what I typed** (#18): every way a line reaches Up and Down (Enter, Control+Enter, Escape clearing, /usethis) now goes through one check, and a test stops a new way being added without it.

**Your checklist**

- [x] With "Remember what I typed" on, in a NickServ window type a line, press Control+Enter, type another and press Enter. Close the program: neither is in settings.json.
- [x] With link titles on, someone posts a normal web link: its title is still said.
- [x] Send a file to someone: it still arrives.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 9.2: one key for a channel's speech, off and on

You asked for keys to turn speech off and on for each channel. Control+Shift+B already went through everything, mentions and nothing; going back from nothing took two presses.

- **Control+Shift+9**, or `/speak toggle`, turns speech in the channel you are in off, and pressed again puts it back how it was (everything, mentions or friends). Saved per channel, like /speak.

**Your checklist**

- [x] In a busy channel, press Control+Shift+9: you hear that nothing there is spoken, and new messages are silent.
- [x] Press Control+Shift+9 again: speech comes back as it was.
- [x] In another channel, nothing has changed.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 9.1: security fixes from GitHub issues 1 to 11

You asked me to review and fix the issues on GitHub. Each was checked against the code, and each was real.

- **Backups** (#1): commands sent after connecting and channel passwords are always left out.
- **Remember what I typed** (#2): nothing typed to NickServ or another service is kept, nor /mode, /amsg or /bind.
- **Link titles** (#3, #4): not fetched on a server reached through a proxy or Tor (said once, not spoken). Only public web sites, checked on the address actually connected to, so redirects cannot get round it; at most 3 redirects, only to web pages; 8 seconds for the whole fetch; at most 2 at a time.
- **Signing in without sending your password** (#5): "signed in" is only believed after the server has proved it knows your password.
- **File transfers** (#6 to #9): offers pointing at your home network are turned down unless the server is on it too; an offer you make can only be taken from the person's own address, when the server shows it; a direct chat flood speaks at most 2 lines a second, then says how many more; more risky kinds of file, and archives, are named; "CON .txt" names are made safe; you are told when a file cannot be marked as from the internet.
- **Scripts** (#10, #11): script errors are cleaned, cut to 200 characters, and spoken at most once every 10 seconds per script; /load only loads from the scripts folder.

**Your checklist**

- [x] Make a backup with /backup, open settings.json inside the zip in Notepad, and check that no NickServ command or channel password is in it.
- [x] With link titles on, someone posts a normal web link: its title is still said.
- [x] Type /load followed by \\1.2.3.4\test: you hear that scripts can only be loaded from your scripts folder.

**Fixed after an audit** (12 December 2026): a slow site could hold a link title fetch past its time limit; a second computer on your home network could not take a file you offered; a bouncer on this computer, or a proxy, let home-network offers through; direct chat lines stopped all counting as unread; and chat lines starting with words such as "join" were no longer remembered.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 9.0: fake channels left out of the channel list

You found that the channel list on one server showed only 5 channels, all "Fake channel for confusing spambots". Some servers send made-up channels to a new connection, and the real list only after it has been connected a while.

- The channel list (F11) leaves those out and says how many, with a reminder to press Refresh from the server in a minute or two. A list of only fake channels is asked for again next time, not used again.

**Your checklist**

- [x] Connect to that server and press F11 at once: you hear how many fake channels were left out. After a minute or two, Refresh from the server (Alt+R) brings the real list.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.9: start where you left off, private chats too

- **"When the program starts, go back to the channel or private chat I was in when I closed it"** (Window tab, Alt+3) now also goes back to a private conversation. A direct chat (DCC) is not kept.

**Your checklist**

- [x] With it ticked, close the program while in a private conversation, and open it again: once connected, you are back in that conversation.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.8: /autofix in actions

- Your /autofix fixes now also change actions, with /me or Shift+Enter. The capital letter choice does not, as an action follows your name.

**Your checklist**

- [x] With /autofix teh = the set, type /me eats teh cake: it goes out as "eats the cake".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.7: what you typed, kept between runs

You asked for all three ideas.

- **"Remember what I typed after the program closes, for Up and Down"** (Keys tab, Alt+0), off at first. The last 100 lines are kept. Commands that can carry a password or a private message (/msg, /nickserv, /identify, /join, /quote and the like) are never kept, nor any line with the word password. Unticking it forgets them.

**Your checklist**

- [x] Tick it, send a message, close and reopen the program, and press Up in the typing box: the message is there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.6: choose how long to wait

- **/sendwait 5** makes a message wait 5 seconds before it is sent, from 1 to 10; /sendwait says how long it is now. The Keys tab choice is now called "Wait before sending a message (3 seconds, or /sendwait)".

**Your checklist**

- [x] With the Keys tab's Alt+9 ticked, type /sendwait 6, then send a message: it goes after about 6 seconds.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.5: start where you left off

- **"When the program starts, go back to the channel I was in when I closed it"** (Window tab, Alt+3), off at first. That server is put in front, and once it connects it goes to the channel, joining it if it is not one of the server's channels.

**Your checklist**

- [x] Tick it, go to a channel that is not the first, close the program and open it again: you are back in that channel.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.4: away when the computer is locked

You asked for all three ideas.

- **"Mark me away when I lock the computer, and back when I unlock it"** (Away tab, Alt+L), off at first. It looks every 5 seconds, and only looks: it changes nothing on the computer. A server you marked away yourself is left alone.

**Your checklist**

- [x] Tick it, press Windows+L, wait 10 seconds and unlock: the messages say you were marked away, then back.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.3: ask before closing

- **"Ask before closing when something is not sent yet"** (Window tab, Alt+2), off at first: words in the typing box, lines kept with Control+Enter, a waiting message, or a file transfer. It asks "Close anyway?", with No first.

**Your checklist**

- [x] Tick it, type something without sending it, and press Alt+F4: it asks first, and No keeps the program open.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.2: a capital letter to start

- **"Start the messages I send with a capital letter"** (Keys tab, Alt+1), off at first. A message starting with a web address is left alone.

**Your checklist**

- [x] Tick it, then send "hello": it goes out as "Hello".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.1: your own automatic fixes

You asked for all three ideas.

- **/autofix teh = the** fixes teh in every message you send, as a whole word; "Teh" becomes "The". /autofix lists them, and /autofix remove teh takes one away.

**Your checklist**

- [x] Type /autofix teh = the, then send "teh end": it goes out as "the end".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 8.0: take back a message

- **"Wait 3 seconds before sending a message, so Escape can take it back"** (Keys tab, Alt+9), off at first. Enter says "Sending. Escape takes it back." **Escape**, or **/takeback**, puts the message back in the typing box. Commands are never kept waiting.

**Your checklist**

- [x] Tick it. Type a message, press Enter, then Escape: it is back in the typing box and was not sent.
- [x] Type a message and press Enter, and wait: it is sent after 3 seconds.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.9: capitals said in ordinary letters

- **"Say words written in capitals in ordinary letters, such as I AM SO HAPPY"** (Speech tab, Alt+8), off at first. Two or more words in capitals in a row are said in small letters; one word, such as USB, is left alone. The message list still shows it as written.

**Your checklist**

- [x] Tick it. A message such as "STOP THAT NOW" is said as ordinary words, not spelled out.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.8: hush someone for a while

You asked for all three ideas.

- **/hush bob 30m** hushes bob for 30 minutes, then they are spoken again by themselves. /hush on its own says how long is left. /unhush bob ends it sooner.

**Your checklist**

- [x] Type /hush and a nickname with 1m after it: their messages are not spoken for a minute, then they are again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.7: Tab finishes emoji codes

- With emoji codes ticked on the Keys tab (Alt+8), **Tab** finishes :thu to :thumbsup:, said with its emoji; Tab again goes to the next.

**Your checklist**

- [x] Type :thu and press Tab: you hear ":thumbsup:" and the emoji, and it is in the typing box.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.6: any emoji as a reaction

- Shift+F2's reactions end with **"Other emoji"**, which opens the emoji list. **/react fire** sends the best match by name.

**Your checklist**

- [x] With reactions on, press Shift+F2 on a message, choose Other emoji, and pick one: it is sent as your reaction.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.5: the emoji you used last come first

You asked for all three ideas.

- The emoji list (Control+Shift+7) puts the emoji you used last first, up to 10, newest first, kept between runs.

**Your checklist**

- [x] Put in a fire with /emoji fire, then open Control+Shift+7: the fire is first.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.4: emoji said by name

- **"Say emoji by name, such as grinning face"** (Speech tab, Alt+7), off at first. For the program's own speech; the message list still shows the emoji.

**Your checklist**

- [x] Tick it. A message with an emoji in it is said with the emoji's name.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.3: emoji codes in what you send

- **"Turn :smile: and other emoji codes into emoji in messages I send"** (Keys tab, Alt+8), off at first.

**Your checklist**

- [x] Tick it, then send "hello :wave:": the message shows the waving hand.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.2: /emoji and a word

- **/emoji smile** puts the best match straight in the typing box.

**Your checklist**

- [x] Type /emoji tada: a party popper is in the typing box.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.1: the emoji list

You asked for emoji support, and chose all four parts.

- **Control+Shift+7**, or /emoji: a list of emoji to search by name, common ones first. Enter puts the chosen one in the typing box, where the cursor is. The names come from Python's own Unicode list, so nothing is downloaded.

**Your checklist**

- [x] Press Control+Shift+7, type "heart", press Down and Enter: a heart is in the typing box.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

## Added in 7.0: what is new

- **/whatsnew** says what is new in the version you have, from the release notes that come with the program.

**Your checklist**

- [x] Type /whatsnew: you hear what is new in 7.0.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.9: key help

- **Control+Shift+6**, or /keyhelp: each key you press says what it does instead of doing it, like NVDA's input help. Escape, or Control+Shift+6 again, turns it off.

**Your checklist**

- [x] Press Control+Shift+6, then a few keys such as F4 and Control+Shift+4: each says what it does, and nothing happens. Escape turns it off.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.8: fill-in words in saved phrases

You asked for all three ideas.

- **{name}, {channel} and {me}** in a saved phrase are filled in when it is put in the typing box. {name} is whoever sent the message you are on, or else whoever last spoke there.

**Your checklist**

- [x] Type /phrase add thanks = thanks {name}!, go to someone's message, and press its Alt+Shift key: "thanks" and their name is in the typing box.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.7: tell people about the program

You asked for a command and key that put a message about the program in the typing box, by your current nickname.

- **Control+Shift+5**, or /shareclient: "This client is the latest version of Simple IRC, version 6.7 by" your nickname, and where to get it: the GitHub page of the newest release. It is only put in the typing box; Enter sends it.

**Your checklist**

- [x] In a channel, press Control+Shift+5: the message, with your nickname and the link, is in the typing box. Enter sends it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.6: your notes in the people list

- **"The people list says my note about someone after their name"** (Window tab, Alt+1), off at first.

**Your checklist**

- [x] Tick it, with the people list on. A person you have a note about reads "bob, note:" and the note.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.5: the last talker's name to the typing box

- **Control+Shift+4**, or /namelast: "bob: " in an empty typing box for whoever last spoke in the channel you are in, or just the name where the cursor is.

**Your checklist**

- [x] Press Control+Shift+4: the last talker's name is in the typing box.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.4: /speak friends

You asked for all three ideas.

- **/speak friends**: in the channel you are in, only people on your friends list, and messages that name you, are spoken. Control+Shift+B still goes through everything, mentions and nothing, and goes on from friends to everything.

**Your checklist**

- [x] In a channel with a friend in it, type /speak friends: only your friend's messages, and ones naming you, are spoken.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.3: was my question answered?

- **/myquestion**: whether anyone answered the last question you asked in the channel you are in, by starting a message with your name; the answer becomes your reading place.

**Your checklist**

- [x] Ask a question in a channel. Type /myquestion: you hear no one has answered. When someone answers with your name, /myquestion says who and goes there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.2: /aboutthis says when they joined

- **Alt+Shift+V**, or /aboutthis, says "bob joined at" a time, if the program saw them join.

**Your checklist**

- [x] On a message from someone who joined while you were there, press Alt+Shift+V: you hear when they joined.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.1: say a channel's name only when it changes

You asked for all three ideas.

- **"Say a channel's name only when it changes"** (Speech tab, Alt+6), off at first. The message list still shows it every time.

**Your checklist**

- [x] Tick it. In several channels, messages that stay in one channel are said without its name; the name comes back when another channel talks.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 6.0: Tab finishes words people used

After 5.9 the numbers go on from 6.0.

- **"Tab finishes long words people used in the channel"** (Keys tab, Alt+7), off at first: words of 5 letters or more, newest first, once you have typed 3 letters. Names come first.

**Your checklist**

- [x] Tick it. Type the start of a long word someone used, and press Tab: it is finished; Tab again gives the next.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.9: hear what is waiting when you move

- **"When I move to a channel, say how many new messages it has"** (Speech tab, Alt+5), off at first: "12 new messages, 2 mentioning you", after "Now talking in".

**Your checklist**

- [x] Tick it. Move to a channel with new messages: you hear how many.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.8: go to a channel by part of its name

You asked for all three ideas.

- **/channel py** goes to #python when only one of your channels or conversations has "py" in its name; if several have it, it says which. Only used when there is no exact match.

**Your checklist**

- [x] Type /channel and part of a channel's name: you move there. With part that several share, you hear which.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.7: the link to the typing box

- **Control+Shift+3**, or /linkthis, puts the link in the message you are on in the typing box, where the cursor is; /linkthis 2 the second.

**Your checklist**

- [x] On a message with a link, press Control+Shift+3: the link is in the typing box.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.6: hear a channel wake up

- **"Say #python wakes up when a channel talks after 10 minutes of quiet"** (Speech tab, Alt+4), off at first.

**Your checklist**

- [x] Tick it. When a quiet channel talks again after 10 minutes, you hear "#python wakes up" first.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.5: follow a conversation between two people

You asked for all three ideas.

- **Control+Shift+1 and 2**, or /betweenback and /betweennext: on a message such as "erin: carol: yes", step through only erin's and carol's messages in that channel. Control+Alt keys were first planned, but they are kept for NVDA.

**Your checklist**

- [x] On a message that starts with someone's name, press Control+Shift+1 and 2: you hear only those two people's messages.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.4: /aboutthis says when they are away

- **Alt+Shift+V**, or /aboutthis, starts with "bob is marked away" when the server says the sender is away.

**Your checklist**

- [x] On a message from someone who is away, press Alt+Shift+V: you hear that they are marked away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.3: go to where someone last spoke

You picked the second and third ideas.

- **/lastgo bob** goes to the channel or conversation where bob last spoke, with your reading place on that message. The server you are on is looked at first. Alt+Shift+Z goes back.

**Your checklist**

- [x] Type /lastgo and the name of someone who spoke in another channel: you are taken there and hear their message; Alt+Shift+Right reads on.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.2: the typing click in every channel

You asked for a choice: the typing click for the channel in front only, or for all channels.

- **"The typing click for every channel I am in, not only the one in front, with its name"** (Speech tab, Alt+3), off at first, so the click stays with the channel in front unless you tick it. Other channels say "bob, #python". It needs the click choice (Alt+1) ticked, and keeps quiet in a channel set to speak nothing or only mentions.

**Your checklist**

- [x] Tick Alt+1 and Alt+3. When someone types in another channel, you hear a click and "their name, the channel".
- [x] Untick Alt+3: only the channel in front clicks.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.1: fixes from an audit of 4.69 to 5.0

You asked for an audit of the code and a wiring check. The wiring was all joined up. These were fixed:

- **The typing click** kept talking in a channel set to speak nothing or only mentions (Control+Shift+B, /snooze), and for hushed people. It keeps quiet there now.
- **Shift+F4, Control+Shift+F11, and Control+F1 and F3** could jump to a message in another channel, when the reading keys go through every channel. They stay in the channel of the message you are on now.
- **Control+F5** (questions not answered) and /sincemine only counted what you typed in the channel itself. /msg and /me count too now.
- **The user guide** did not name 27 older commands, such as /find, /links and /people. It names them now, with their keys.

**Your checklist**

- [x] With the typing click on, set a channel to speak nothing (Control+Shift+B): no click when someone types there.
- [x] On a message that starts with a name, Shift+F4 finds that person's message in the same channel only.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 5.0: a click and the name when someone types

You asked for this with the three ideas: "a little click when people are typing, so it just clicks and says bob". After 4.99 the numbers go on from 5.0.

- **"When someone starts typing to me or in the channel I am in, just a click and their name"** (Speech tab, Alt+1), off at first. A new sound, typing.wav, that packs can change; not put in the message list; quiet mode and quiet hours keep it quiet.

**Your checklist**

- [x] Tick it. When someone starts typing in the channel you are in, you hear a click and their name.
- [x] When someone starts typing to you privately, the same, instead of "is typing to you".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.99: /personnote here

- **/personnote here** says the notes for only the people in the channel you are in.

**Your checklist**

- [x] In a channel, type /personnote here: you hear the notes for the people in it, and no others.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.98: hear a note when they join

- **"Say my note about someone when they join a channel I am in"** (Speech tab, Alt+2), off at first. Still only once each time the program runs.

**Your checklist**

- [x] Tick it. When someone with a note joins, you hear the note after the join.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.97: /aboutthis says your note and their voice

- **Alt+Shift+V**, or /aboutthis, now ends with your note about whoever sent the message you are on, and the Windows voice they have, if they have them.

**Your checklist**

- [x] On a message from someone with a note, press Alt+Shift+V: you hear the note at the end.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.96: save a note from the message you are on

- **/notethis and words** saves a note about whoever sent the message you are on, without typing their name. /notethis alone, or Shift+F12, still says it.

**Your checklist**

- [x] On someone's message, type /notethis and a note, then press Shift+F12: you hear it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.95: go forward to the answer

- **Control+Shift+F11**, or /answeredby: the next message that starts with the name of whoever sent the one you are on. Shift+F4 goes the other way.

**Your checklist**

- [x] On someone's question, press Control+Shift+F11: you hear the answer that starts with their name.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.94: a voice of its own for one person

- **/personvoice bob 2** has the second Windows voice speak bob's new messages, wherever bob talks; a speed after it, /personvoice bob speed 70, /personvoice bob off, and /personvoice alone to list who has one. It comes before a channel's own voice.

**Your checklist**

- [x] /personvoice list, then give someone a voice: their next message is spoken in it, and others as usual.
- [x] /personvoice and their name and off: back to your usual speech.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.93: notes about people

- **/personnote bob met at the meetup**: said the first time bob talks after the program starts. **Shift+F12**, or /notethis, says the note for whoever sent the message you are on. /personnote bob off takes it away; /personnote alone lists them.

**Your checklist**

- [x] Save a note about someone in a channel. When they next talk, you hear the note once.
- [x] On their message, press Shift+F12: you hear the note.
- [x] /personnote lists your notes, and /personnote and their name off takes one away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.92: the reading keys skip hidden messages

- **"The reading keys skip messages /hidewords hides"** (Keys tab, Alt+6), off at first. Before, Alt+Shift+Left and Right still read them.

**Your checklist**

- [x] With /hidewords and a word set, and the box ticked, step back past a message with that word: it is passed over. A message naming you is still read.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.91: say why and how long you were away

- **"When I come back, also say why and how long I was away"** (Away tab, Alt+H), off at first: "* Apple is back, has been sleeping for 2 hours and 15 minutes". The back wording can use {reason} and {time}.

**Your checklist**

- [x] With "Tell my channels" and this box ticked, type /away sleeping, wait a few minutes, then /away: your channels see why and how long.
- [x] Write your own back wording with {time}, such as "is back after {time}": they see yours.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.90: tell your channels when you go away

- **"Tell my channels when I go away or come back with /away"** (Away tab, Alt+N), off at first: "* Apple is now away: sleeping" and "* Apple is back". Both wordings can be changed below the box; {reason} is your reason. Going away by yourself after idle minutes never announces.

**Your checklist**

- [x] Tick the box, type /away sleeping: your channels see "* Apple is now away: sleeping". /away on its own: "* Apple is back".
- [x] Change the wordings, and try again: they see yours.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.89: Enter reads on

- **"Enter in an empty typing box reads the next message"** (Keys tab, Alt+5), off at first.

**Your checklist**

- [x] Tick the box, step back with Alt+Shift+Left, then press Enter in the empty typing box: you hear the next message. Typed text is still sent as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.88: who talked since here

- **Shift+F1**, or /talkers: "Since here: bob 5, carol 3." Who spoke after the message you are on, busiest first.

**Your checklist**

- [x] Step back a little way with Alt+Shift+Left and press Shift+F1: you hear who spoke since, with how many messages each.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.87: questions you have not answered

- **Control+F5**, or /unanswered: "2 questions to you not answered yet, from carol and dave. Alt+F3 goes to them." One counts until you speak where it was asked.

**Your checklist**

- [x] After someone asks you something by name, press Control+F5: you hear it is waiting, and from whom. Answer, and press it again: none are waiting.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.86: questions to you

- **Alt+F3 and Alt+Shift+F3**, or /askedback and /askednext: questions that name you or came privately.

**Your checklist**

- [x] After someone asks you something by name, press Alt+F3: you hear their question. Other people's questions are passed over.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.85: go to what a message answers

- **Shift+F4**, or /answered: on "carol: bob: yes", goes to bob's last message before it.

**Your checklist**

- [x] On a message that starts with someone's name, press Shift+F4: you hear that person's message before it.
- [x] On one that starts with no name: "That message does not start with a name."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.84: their name where you are typing

- **Shift+F9**, or /namethis: the name of whoever sent the message you are on goes in the typing box where the cursor is.

**Your checklist**

- [x] Type "thanks  that worked", put the cursor between the two spaces, go to someone's message and press Shift+F9: their name is put in there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.83: take a message's words into the typing box

- **Control+F9**, or /usethis: the words of the message you are on, without who said them, go in the typing box. What you had typed is kept: Up brings it back.

**Your checklist**

- [x] On a message, press Control+F9: you hear its words, and they are in the typing box ready to change or send.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.82: join the channel named in a message

- **Alt+F9**, or /jointhis: joins the channel named in the message you are on. If it names several, you hear them, and the first is joined.

**Your checklist**

- [x] On a message naming a channel, press Alt+F9: you hear "Joining" and the name, and you are in it.
- [x] On a message naming none: "That message names no channel."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.81: Control+Backspace deletes a word

- **"Control+Backspace deletes the word before the cursor"** (Keys tab, Alt+4), off at first: "Deleted friend." Left off, Windows puts an invisible character in the box instead, as before.

**Your checklist**

- [x] Tick the box, type a few words and press Control+Backspace: you hear the last word deleted, and it is gone.
- [x] Untick it: Control+Backspace behaves as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.80: say long quiets while reading

- **"The reading keys say a quiet of 10 minutes or more before a message"** (Keys tab, Alt+3), off at first: "dave: anyone around?. After 39 minutes of quiet."

**Your checklist**

- [x] Tick the box and step back with Alt+Shift+Left past a quiet spell: you hear how long the quiet was. Other messages are read as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.79: answers to someone

- **Control+F1 and Control+F3**, or /toback and /tonext: messages that start with the name of whoever sent the one you are on, such as "bob: yes". They keep following that person.

**Your checklist**

- [x] On a message from someone people answered by name, press Control+F1: you hear an answer to them. Control+F3 goes the other way.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.78: where conversations start

- **Alt+F11 and F12**, or /gapback and /gapnext: the message before or after where you are that came after 10 minutes or more of quiet in its place.

**Your checklist**

- [x] In a channel that went quiet for a while, press Alt+F11: you hear the first message after the quiet.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.77: long messages

- **Alt+F7 and F8**, or /longback and /longnext: the message longer than 200 letters before or after where you are.

**Your checklist**

- [x] In a busy channel, press Alt+F7: you hear a long message. With none, you hear "No earlier long message."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.76: actions

- **Alt+F5 and F6**, or /actionback and /actionnext: the action, such as "* bob waves", before or after where you are.

**Your checklist**

- [x] After someone uses /me, press Alt+F5: you hear their action.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.75: your own messages

- **Alt+F1 and F2**, or /mineback and /minenext: the message you sent before or after where you are. Control+Up and Down go on from there.

**Your checklist**

- [x] Send two messages, let others talk, then press Alt+F1: you hear your newest message. Again: the one before.
- [x] Press Control+Down: you hear the line after it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.74: ask before sending the same thing twice

- **"Ask before sending the same message twice in a row"** (Keys tab, Alt+2), off at first: sending exactly what you just sent in the same place says "You just sent that. Press Enter again to send it again."

**Your checklist**

- [x] Tick the box. Send hello, press Up and Enter: you are asked, and nothing is sent. Enter again sends it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.73: newcomers' first messages

- **Shift+F7 and F8**, or /firstback and /firstnext: the message before or after the one you are on that is the first someone has said since the program started.

**Your checklist**

- [x] After a few people have talked, press Shift+F7: you hear the first message from the newest person to talk.
- [x] Press it until there are none: you hear "No earlier first message from someone."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.72: ten messages at a time

- **Shift+F5 and F6**, or /tenback and /tennext: your reading place moves 10 messages back or on.

**Your checklist**

- [x] In a busy channel, press Shift+F5: you hear the message 10 back. Shift+F6 goes 10 on.
- [x] Near the start, Shift+F5 says "Oldest." with the first message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.71: ask before sending to a big channel

- **"Ask before sending in a channel of more than 500 people"** (Keys tab, Alt+Z), off at first: "#python has 1500 people. Press Enter again to send it." It stays in the typing box until you do.

**Your checklist**

- [x] Tick the box. In a channel of more than 500 people, send something: you hear how many people, and nothing is sent. Enter again sends it.
- [x] In a small channel, messages go straight away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.70: /ago at a time of day

- **/ago at 14:00**, or /ago at 3pm: the first message from that time of day. A time still to come today means yesterday.

**Your checklist**

- [x] Type /ago at and a time a little while ago: you hear the first message from then, and Alt+Shift+Right reads on.
- [x] /ago at teatime says how to give the time.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.69: skip hushed people

- **"The reading keys skip people I hushed with /hush"** (Keys tab, Alt+Q), off at first: Alt+Shift+Left and Right pass over their messages.

**Your checklist**

- [x] Hush someone who has spoken (/hush and their name), tick the box, and step back with Alt+Shift+Left: their messages are passed over.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.68: the reading keys say the number

- **"The reading keys say exactly where each message is, such as 12 of 40"** (Keys tab, Alt+X), off at first: Alt+Shift+Left says "bob: hi. 12 of 40."

**Your checklist**

- [x] Tick the box. Alt+Shift+Left: you hear the message, then which one it is, and of how many.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.67: Shift+Enter for an action

- **"Shift+Enter sends what I typed as an action, as /me does"** (Keys tab, Alt+I), off at first: type "waves" and press Shift+Enter, and it goes out as "* Apple waves". A line starting with / is left alone.

**Your checklist**

- [x] Tick the box. Type waves and press Shift+Enter: it is sent as an action.
- [x] Enter on its own still sends a normal message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.66: Control+J to the first unread

- **"Control+J goes to the first unread message, to read on at my own pace"** (Keys tab, Alt+J), off at first: Control+J puts your reading place on the first new message where it takes you, and says only that one. Alt+Shift+Right then reads on.

**Your checklist**

- [x] Tick the box. When another channel has several new messages, press Control+J: you hear how many, and only the first.
- [x] Alt+Shift+Right reads the next one.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.65: operators' messages

- **Control+Shift+F4 and F5**, or /opback and /opnext: the message before or after the one you are on from an operator of its channel.

**Your checklist**

- [x] In a channel where an operator has spoken, press Control+Shift+F4: you hear their message.
- [x] Press it until there are none: you hear "No earlier message from an operator."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.64: quiet while reading back

- **"Do not speak new messages while I am reading back; mentions still are"** (Keys tab, Alt+D), off at first: while your reading place is on an older message, new messages are shown but not spoken. Messages that name you, and private messages, still are. Stepping past the newest says how many came.

**Your checklist**

- [x] Tick the box. Step back with Alt+Shift+Left while people are talking: new messages are not spoken.
- [x] Someone says your name: you hear it.
- [x] Step past the newest: you hear how many came while you were reading, and new messages are spoken again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.63: since you last spoke

- **Control+Shift+F3**, or /sincemine: the first message after the last thing you said in the channel or conversation you are in, with how many came since: "3 since you last spoke. bob: I agree".

**Your checklist**

- [x] Say something in a channel, wait for others to talk, then press Control+Shift+F3: you hear how many came since, and the first of them.
- [x] In a channel where you have said nothing, you hear that you have not said anything there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.62: friends' messages

- **Control+Shift+F1 and F2**, or /friendback and /friendnext: the message before or after the one you are on from someone on your friends list.

**Your checklist**

- [x] With a friend on your friends list (/notify add and their name) who has spoken, press Control+Shift+F1: you hear their message.
- [x] Press it until there are none: you hear "No earlier message from a friend."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.61: marked back when you talk

- **"Mark me back when I talk in a channel after /away"** (Away tab, Alt+T), off at first: once you send a message in a channel or conversation, you are marked back, as /away on its own does.
- **Fixed** from 4.59: a message a channel refused was forgotten by /fix too. Now /fix still corrects it.

**Your checklist**

- [x] Tick the box. Type /away lunch, then send a message in a channel: you hear that you are no longer marked as away.
- [x] Untick it, and do the same: you stay away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.60: ask before a split message

- **"Ask before sending a message that goes in several parts"** (Keys tab, Alt+V), off at first: a message too long for one line says "That will be sent in 3 parts. Press Enter again to send it." It stays in the typing box until you do.

**Your checklist**

- [x] Tick the box. Paste a very long paragraph and press Enter: you hear how many parts, and nothing is sent.
- [x] Press Enter again: it is sent.
- [x] A short message is sent straight away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.59: a refused message comes back

- **"Put a message a channel refuses back in the typing box"** (Keys tab, Alt+U), off at first: when a channel will not take your message, you hear "#python did not take your message: Cannot send to channel. It is back in the typing box." If you have typed something else since, that is left alone, and Up brings the message back.

**Your checklist**

- [x] Tick the box. In a channel where you cannot talk (one that is moderated, +m, where you have no voice), send a message: you hear that it was not taken, and it is back in the typing box.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.58: step through messages with links

- **Alt+Shift+F1 and F2**, or /linkback and /linknext: the message before or after the one you are on that has a web address. Your reading place moves there, so Alt+Shift+U opens it.

**Your checklist**

- [x] After someone posts a link, press Alt+Shift+F1: you hear their message. Alt+Shift+U opens the link.
- [x] Press Alt+Shift+F1 until there are none: you hear "No earlier message with a link."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.57: pass it on

- **/forwardthis and a name**, or **Alt+Shift+F11**, which puts /forwardthis in the typing box: the message you are on goes to them privately, as "carol said in #python: are you there?"

**Your checklist**

- [x] Step back to a message, press Alt+Shift+F11, type a friend's name and press Enter: they get the message, with who said it and where.
- [x] /forwardthis on its own says how to use it, and sends nothing.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.56: skip very short messages

- **"The reading keys skip very short messages, such as ok and lol"** (Keys tab, Alt+O), off at first: messages of 3 characters or fewer are passed over.

**Your checklist**

- [x] Tick the box. Alt+Shift+Left passes over messages such as "ok" and "lol".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.55: talk privately with them

- **Alt+Shift+F9**, or **/privatethis**: talk privately with whoever sent the message you are on, on its server.

**Your checklist**

- [x] Step back to someone's message with Alt+Shift+Left and press Alt+Shift+F9: you are talking privately with them.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.54: on to the next person speaking

- **Alt+Shift+F8**, or /speakernext, skips the rest of the messages in a row from the person you are on, to where someone else starts talking. **Alt+Shift+F7**, or /speakerback, goes back to where the person before started.

**Your checklist**

- [x] When someone has sent several messages in a row, step onto the first with Alt+Shift+Left, then press Alt+Shift+F8: you hear the next person's message.
- [x] Press Alt+Shift+F7: you go back to where the person before started.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.53: step through questions

- **Alt+Shift+F5 and F6**, or /questionback and /questionnext: the message before or after the one you are on that ends with a question mark. Your reading place moves there.

**Your checklist**

- [x] After someone asks a question, press Alt+Shift+F5: you hear it. Alt+Shift+Left and Right then read around it.
- [x] Press Alt+Shift+F5 again until there are none: you hear "No earlier question."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.52: /amsg to every channel

- **/amsg and a message** sends it to every channel you are in on this server, not to private conversations, and says "Sent to 3 channels."

**Your checklist**

- [x] Join two channels. Type /amsg back soon: it appears in both, and you hear how many channels it went to.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.51: how long ago

- **"The reading keys say how long ago each message came"** (Keys tab, Alt+G), off at first: Alt+Shift+Left says "bob: hi. 5 minutes ago."

**Your checklist**

- [x] Tick the box. Alt+Shift+Left: you hear the message, then how long ago it came.
- [x] Untick it: you hear just the message, as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.50: the reading keys skip bots

- **"The reading keys skip messages from bots"** (Keys tab, Alt+B), off at first: Alt+Shift+Left and Right pass over messages from bots, on servers that mark them.

**Your checklist**

- [x] In a channel with a bot (one the people list says "bot" after), tick the box. Alt+Shift+Left passes over the bot's messages.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.49: forgot the slash

- **"Ask before sending a message that looks like a command without its slash"** (Keys tab, Alt+S), off at first: send "join #python" and you hear "That looks like the /join command. Press Enter again to send it as a message." It stays in the typing box. It asks when the first word is a command on its own or before a channel name, and for msg, nick, query, whois and notice before anything.

**Your checklist**

- [x] Tick the box. In a channel, type join #python and press Enter: you hear the question, nothing is sent, and the words are still in the typing box.
- [x] Press Enter again: it is sent as a message.
- [x] Type join us later: it is sent straight away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.48: did you mean?

- **"Suggest the closest command when I mistype one"** (Keys tab, Alt+M), off at first: /jion says "Unknown command /jion. Did you mean /join?" When two are close, you hear both, such as /topic or /topics. Nothing is run for you.

**Your checklist**

- [x] With the box off, type /jion: you hear "Unknown command. Type /help for the list.", as before.
- [x] Tick the box (Alt+M on the Keys tab). Type /jion: you hear "Unknown command /jion. Did you mean /join?"
- [x] Type /xyzzy: nothing is close, so you hear the old message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 11 December 2026, and every item passed.

## Added in 4.47: a warning when they are not there

- **"Warn when I address someone who is not in the channel"** (Alt+A): after you send "bob: hi", you hear "bob is not in #test." if bob has been seen on the server but is not in the channel now. The message is still sent.

**Your checklist**

- [x] Tick the box. After someone has left the channel, send "their name: hi": you hear that they are not in the channel.
- [x] Send "name: hi" to someone who is there: no warning.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.46: Escape empties the typing box

- **"Escape empties the typing box"** (Alt+E): Escape clears what you typed, and you hear "Cleared. Up brings it back."

**Your checklist**

- [x] Tick the box. Type something, press Escape: the box is empty. Press Up: it is back.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.45: Tab for channel names

You asked for all three of the next ideas, for the typing box. They are built together, as one release, 4.47, each with its own checklist. Each is a Keys tab choice, off at first.

- **"Tab finishes channel names too"** (Alt+N): #py and Tab gives #python, from the channels you are in first, then the ones /list found. Tab again gives the next.
- 1551 automatic tests, 5 of them new (in test_tab_escape_warn.py), for all three versions.

**Your checklist**

- [x] Tick the box. Type # and the start of a channel you are in, then press Tab: it is finished for you.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.44: a place for each channel

- **"Each channel keeps its own reading place, when the reading keys stay in it"** (Alt+K): with "stay in the channel I am in" ticked too, each channel remembers where you were reading in it.

**Your checklist**

- [x] Tick both boxes. In one channel, step back a few messages. Go to another channel and back, then press Alt+Shift+Right: you carry on from where you were.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.43: what came while you read

- **"Say how many messages came while I was reading back"** (Alt+W): stepping past the newest says "End of messages. 3 came while you were reading."

**Your checklist**

- [x] Tick the box. Step back with Alt+Shift+Left, wait for a new message, then press Alt+Shift+Right until the end: you hear how many came.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.42: the message list follows

You asked for all three of the next ideas. They are built together, as one release, 4.44, each with its own checklist. Each is a Keys tab choice, off at first.

- **"The message list follows the reading keys"** (Alt+F): the message you hear with Alt+Shift+Left and Right, and the other reading keys, is selected in the message list, so the keys for the line you are on there act on it.
- 1546 automatic tests, 4 of them new (in test_list_arrived_places.py), for all three versions.

**Your checklist**

- [x] Tick the box. Step back to a message with Alt+Shift+Left, then press Alt+M: the message list is on that message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.41: answer there

- On the Keys tab, **"Alt+Shift+Y answers in the message's own channel"** (Alt+Y), off at first. When it is on, Alt+Shift+Y goes to the message's channel before it puts the name in the typing box.

**Your checklist**

- [x] Tick the box. Step back to a message from another channel and press Alt+Shift+Y: you are in that channel, with the name in the typing box.
- [x] Untick it: Alt+Shift+Y leaves you where you are.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.40: go to its channel

You asked for all three of the next ideas. The first, saying the channel when the reading keys move to another one, was already there: once you are in more than one channel, every message starts with its channel's name. So it was left out, and the other two are built together, as one release, 4.41.

- **Alt+Shift+Enter**, or **/gothere**, takes you to the channel or conversation the message you are reading came from.
- 1542 automatic tests, 5 of them new (in test_place_gothere_answer.py), for both versions.

**Your checklist**

- [x] In two channels, step back with Alt+Shift+Left to a message from the other one and press Alt+Shift+Enter: you hear "Now in" and that channel, and you are typing there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.39: return after a jump

- **Alt+Shift+Z**, or **/return**, goes back to where you were reading before a jump: Alt+Shift+Home or End, Alt+Shift+J, Control+Shift+Page Up or Down, or /ago. Pressed again, it goes back to where the jump took you.

**Your checklist**

- [x] Step back to a message, press Alt+Shift+Home, then Alt+Shift+Z: you are back on the message you were reading.
- [x] Press Alt+Shift+Z again: you are back on the oldest.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.38: go back in time

- **/ago** and how long, such as /ago 10m or /ago 1h, moves your reading place to the first message from that long ago. Alt+Shift+Left and Right go on from there.

**Your checklist**

- [x] Type /ago 10m: you hear the first message from about 10 minutes ago. Alt+Shift+Right reads the next one.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.37: read on

You asked for all three of the next ideas, for reading. They are built together, as one release, 4.39, each with its own checklist.

- **Alt+Shift+G**, or **/readon**, reads every message after the one you are on, up to the newest (at most 100), one after another. Any key stops it. Your place ends on the newest.
- 1537 automatic tests, 6 of them new (in test_readon_ago_return.py), for all three versions.

**Your checklist**

- [x] Step back a few messages with Alt+Shift+Left, then press Alt+Shift+G: you hear every message after it, up to the newest.
- [x] Press any key while it reads: it stops.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.36: about the sender

- **Alt+Shift+V**, or **/aboutthis**, says whether whoever sent the message you are reading is still in the channel, and how many of the kept messages are theirs, with when the newest came.

**Your checklist**

- [x] Step back to someone's message and press Alt+Shift+V: you hear whether they are still in the channel, and how many messages are theirs.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.35: open its link

- **Alt+Shift+U**, or **/openthis**, opens the link in the message you are reading, with the same checks as Control+L. If it has more than one, /openthis 2 opens the second.

**Your checklist**

- [x] Step back to a message with a link and press Alt+Shift+U: it opens in your browser.
- [x] On a message with no link, Alt+Shift+U says so.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.34: one channel only

You asked for all three of the next ideas, for the message you are reading. They are built together, as one release, 4.36, each with its own checklist.

- On the Keys tab, **"Alt+Shift+Left, Right and the other reading keys stay in the channel I am in"** (Alt+H), off at first. When it is on, Alt+Shift+Left and Right, Up and Down, Home and End, Control+Shift+Page Up and Down, and Alt+Shift+H skip messages from anywhere but the channel or conversation you are in.
- 1531 automatic tests, 7 of them new (in test_here_open_about.py), for all three versions.

**Your checklist**

- [x] With the box ticked, in a channel, press Alt+Shift+Left a few times: you hear only that channel's messages.
- [x] Untick it: Alt+Shift+Left steps through every channel again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.33: copy the one you are reading

- **Alt+Shift+E**, or **/copythis**, copies the message you are on.

**Your checklist**

- [x] Step back to a message and press Alt+Shift+E: you hear "Copied:" and the message. Paste it somewhere: it is there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.32: answer the one you are reading

- **Alt+Shift+Y**, or **/answerthis**, puts "bob: " in the typing box for whoever sent the message you are on. It is sent where you are typing.

**Your checklist**

- [x] Step back to someone's message and press Alt+Shift+Y: you hear "Answering" and their name, and the typing box has their name in it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.31: mark your place

You asked for all three of the next ideas, for the message you are reading. They are built together, as one release, 4.33, each with its own checklist. Each acts on the message your reading place is on, or the newest if you have not stepped back.

- **Alt+Shift+X**, or **/mark**, marks the message you are on. **Alt+Shift+J**, or **/gomark**, goes back to it, and Alt+Shift+Left and Right go on from there.
- 1524 automatic tests, 8 of them new (in test_mark_answer_copy.py), for all three versions.

**Your checklist**

- [x] Step back to a message with Alt+Shift+Left and press Alt+Shift+X: you hear "Marked." and the message.
- [x] Wander off with Alt+Shift+End, then press Alt+Shift+J: you hear the marked message again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.30: where you are

- **Alt+Shift+H**, or **/position**, says where you are reading, such as "Message 12 of 40, from bob, 14:05:32, 3 minutes ago." After Control+Up or Down it counts lines instead.

**Your checklist**

- [x] Step back a few messages with Alt+Shift+Left, then press Alt+Shift+H: you hear the message number, who sent it and when.
- [x] Without stepping back, Alt+Shift+H says you are after the newest message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.29: your mentions in place

- **Control+Shift+Page Up** goes to the message before the one you are on that names you, or is private, and **Control+Shift+Page Down** to the one after. Your place moves there, so Alt+Shift+Left and Right read around it. **/mentionback** and **/mentionnext** do the same.

**Your checklist**

- [x] After someone has named you, press Control+Shift+Page Up: you hear their message. Alt+Shift+Left and Right then read the messages around it.
- [x] Keep pressing Control+Shift+Page Up: at the oldest you hear "No earlier message that names you."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.28: both ends

You asked for all three of the next ideas, for moving around the messages. They are built together, as one release, 4.30, each with its own checklist.

- **Alt+Shift+Home** jumps to the oldest message from other people that is kept, and **Alt+Shift+End** to the newest. Alt+Shift+Left and Right go on from there. **/oldest** and **/newest** do the same.
- 1516 automatic tests, 7 of them new (in test_ends_mentions_position.py), for all three versions.

**Your checklist**

- [x] Press Alt+Shift+Home: you hear "Oldest." and the oldest message. Alt+Shift+Right then reads the next one.
- [x] Press Alt+Shift+End: you hear "Newest." and the newest message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.27: every topic

- **/topics** lists every topic of the channel you are in since you joined, newest first, with who set each and how long ago; the one it had when you joined is last. Enter on one copies it. Up to 50 are kept for each channel.

**Your checklist**

- [x] In a channel whose topic has changed, type /topics: you hear the list, newest first. Press Enter on one: you hear "Copied the topic."
- [x] In a channel whose topic has not changed, /topics says so.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.26: a name only once in a row

- **"Say a name only once when the same person sends several messages in a row"**, on the Speech tab (Alt+Z), off at first. You hear "carol: hi", then just "how are you" while carol goes on in the same place. The name comes back when someone else speaks or anything else is shown. /me actions always say the name, and the messages are still shown with it.

**Your checklist**

- [x] Tick the box on the Speech tab. When someone sends a few messages in a row, you hear their name only on the first.
- [x] When someone else speaks in between, you hear the name again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.25: follow one person

You asked for all three of the next ideas, for the chat itself rather than for fun. They are built together, as one release, 4.27, each with its own checklist.

- **Alt+Shift+Up and Down** step to the message before or after from the same person as the message you are on, or from the newest if you are on none. They share your place with Alt+Shift+Left and Right. **/follow** and **/follow next** do the same.
- 1509 automatic tests, 10 of them new (in test_follow_names_topics.py), for all three versions.

**Your checklist**

- [x] In a busy channel, press Alt+Shift+Up a few times: you hear only the newest speaker's messages, older each time.
- [x] Press Alt+Shift+Left to land on someone else, then Alt+Shift+Up: you now hear only theirs. Alt+Shift+Down goes back newer.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.24: Morse code

- **/morse hello** plays the words as Morse code beeps, in the background, so you can carry on. **/morse stop** ends it early.

**Your checklist**

- [x] Type /morse sos: you hear three short, three long, three short beeps.
- [x] Type /morse hello world, then /morse stop: it stops.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.23: the moon

- **/moon** says tonight's moon: its phase, how much is lit, and the next full or new moon: "Waxing gibbous, 78 percent lit. Full moon in 4 days." Worked out on your computer, with nothing asked of the internet. Checked against the real new moon of 9 December 2026 and full moon of 24 December.

**Your checklist**

- [x] Type /moon: you hear the phase, how much is lit, and when the next full or new moon is.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.22: a countdown

You asked for all three of the next ideas. They are built together, as one release, 4.24, each with its own checklist.

- **/countdown 10** counts down out loud, a number a second, then plays the notify sound and says "Go!" From 1 to 60; **/countdown** alone counts from 10, and **/countdown stop** ends it early.
- 1499 automatic tests, 9 of them new (in test_countdown_moon_morse.py), for all three versions. Tests and the release check never beep aloud.

**Your checklist**

- [x] Type /countdown 5: you hear 5, 4, 3, 2, 1, then the sound and "Go!"
- [x] Type /countdown, then /countdown stop: it stops, and says so.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.21: a breathing guide

You picked the third of the next ideas.

- **/breathe** is a calm breathing guide for one minute: "Breathe in", "Hold" and "Breathe out", 4 seconds each, then "Done. Well breathed." **/breathe 3** goes on for three minutes (up to 10), and **/breathe stop** ends it early.
- 1490 automatic tests, 2 of them new (in test_breathe.py).

**Your checklist**

- [x] Type /breathe: you hear "Breathe in", "Hold" and "Breathe out" every 4 seconds, and after a minute "Done. Well breathed."
- [x] Type /breathe 2, then /breathe stop: it stops, and says so.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.20: a focus timer

- **/pomodoro start** times 25 minutes of work, then a 5-minute break, again and again, with the notify sound and a word at each change: "Break time: 5 minutes. Round 1 done." **/pomodoro 50 10** uses your own minutes. **/pomodoro** says how long is left and how many rounds are done, and **/pomodoro stop** ends it.

**Your checklist**

- [x] Type /pomodoro 1 1: after a minute you hear the sound and "Break time"; after another minute, "Back to work".
- [x] Type /pomodoro: you hear how long is left. Then /pomodoro stop.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.19: days until a date

- **/days 25 dec** says how many days until then: "15 days until Friday 25 December, or 2 weeks and 1 day." A date already gone this year means next year's. **Dec 25**, **25/12** (day first) and **25 december 2027** work too. **/days** on its own counts to the end of the year.

**Your checklist**

- [x] Type /days 25 dec: you hear how many days until Christmas, and the weekday.
- [x] Type /days on its own: you hear the days left in the year.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.18: the time every hour

You asked for all three of the next ideas. They are built together, as one release, 4.20, each with its own checklist.

- **"Say the time every hour, on the hour"**, on the Notifications tab of settings (Alt+T there), off at first. With it ticked, the program says "It is 3 PM." on each hour; "noon" and "midnight" too. Not in your quiet hours, and not in quiet mode.
- 1488 automatic tests, 12 of them new (in test_time_tools.py), for all three versions. One of them caught a mistake before you saw it: a name clash that would have stopped the settings window opening.
- **Fixed**: the release check, run before each commit, pressed every key in the real program, so Alt+Shift+K paused (and PageDown and PageUp skipped) your YouTube or music each time. It now never reaches Windows media, and a new check proves the media keys ran without touching what plays.

**Your checklist**

- [x] Tick the box on the Notifications tab and press OK. At the next hour, you hear the time.
- [x] Untick it: the next hour is quiet.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.17: the Wi-Fi

- **/wifi** says the Wi-Fi network you are on and its signal: "Connected to HomeNet, signal 84 percent." On a cable, or with no Wi-Fi, it says you are not on Wi-Fi. If Windows will not say because location is off for apps, it says where to turn it on.

**Your checklist**

- [x] Type /wifi: you hear your network's name and signal.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.16: flip a coin

- **/flip** says heads or tails, just to you. **/flip send** sends it to the channel, as /roll send does: "flipped a coin: heads".

**Your checklist**

- [x] Type /flip a few times: you hear heads or tails.
- [x] In a channel, type /flip send: the channel gets "flipped a coin" and the side.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.15: the computer

You asked for all three of the next ideas. They are built together, as one release, 4.17, each with its own checklist.

- **/pc** says how long the computer has been on since it last started, how much memory is used, and the free space on the drive Windows is on: "On for 3 days and 4 hours, since it last started. Memory 62 percent used, of 16 GB. Drive C has 120 GB free, of 476 GB." From 1000 GB it says TB.
- 1476 automatic tests, 6 of them new (in test_pc_flip_wifi.py), for all three versions.
- **Fixed** in the release check: it now waits for your own message to come back from the server before checking it, instead of sometimes looking a moment too soon.

**Your checklist**

- [x] Type /pc: you hear how long the computer has been on, the memory used, and the free space.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.14: slap

- **/slap bob** sends "* Apple slaps bob around a bit with a large trout" to the channel you are in. **/slap words gives {nick} a cookie** changes it: {nick} is where the name goes, or else it goes at the end. **/slap words** says them, and **/slap words off** goes back to the trout.

**Your checklist**

- [x] In a channel, type /slap and someone's name: the channel gets the trout.
- [x] Type /slap words hugs, then /slap and a name: the channel gets "hugs" and the name. Then /slap words off.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.13: the computer's volume

- **/volume** says the whole computer's volume, out of 100, and whether it is muted. **/volume 40** sets it, **/volume up** and **/volume down** change it by 10, and **/volume mute** turns the sound off or back on. This is your speakers' or headphones' volume, for everything; this program's own sounds are still /soundvolume.

**Your checklist**

- [x] Type /volume: you hear the volume.
- [x] Type /volume down, then /volume up: it gets quieter, then louder again, and you hear each level.
- [x] Type /volume mute: the computer goes silent and NVDA says the sound is off (you may hear it as it goes). Type /volume mute again: sound comes back.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.12: the battery

You asked for all three of the next ideas. They are built together, as one release, 4.14, each with its own checklist.

- **/battery** says your battery level and whether it is charging: "Battery 64 percent, charging", with how long is left when Windows knows. A computer with no battery says so. Windows is asked straight away; nothing is installed.
- 1470 automatic tests, 11 of them new (in test_battery_volume_slap.py), for all three versions. No test changes the computer's real volume: they use a pretend one.

**Your checklist**

- [x] Type /battery: on a laptop you hear the level and whether it charges; on a desktop, that there is no battery.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.11: converting units

- **/convert 5 km to miles** says "5 kilometres is 3.11 miles", with no internet. Length, weight, volume (the US cups, pints and gallons), speed and temperature. Short or long names, "to" or "in": **/convert 70 f in c**. A comma before three digits is thousands (1,000); before others it is a decimal point (1,5).

**Your checklist**

- [x] Type /convert 5 km to miles: you hear 3.11 miles.
- [x] Type /convert 70 f to c: you hear 21.11 degrees Celsius.
- [x] Type /convert 5 km to kg: you hear one is length and the other weight.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.10: a sleep timer

- **/media sleep 30m** pauses your player after 30 minutes; 1h is an hour. **/media sleep** on its own says how long is left, and **/media sleep off** stops it. When the time is up it only pauses, and says so: a player already paused stays paused.

**Your checklist**

- [x] Play something, then type /media sleep 1m: you hear it will pause in 1 minute. After a minute it pauses, and you hear the sleep timer is up.
- [x] Type /media sleep 10m, then /media sleep: you hear how long is left. Then /media sleep off: it stops.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.9: keys for the to-do list and where in the song

You asked for all three of the next ideas. They are built together, as one release, 4.11, each with its own checklist.

- **Alt+Shift+D** reads your to-do list, the same as /todo. **Alt+Shift+I** says how far through the song or video you are, the same as /media where.
- 1459 automatic tests, 7 of them new (2 in test_now_playing.py, 5 in test_unit_convert.py), for all three versions.
- **Fixed** in the tests, since 4.1: a test that switches every setting on also switched on "Tell me when the song playing changes", which really asked Windows what was playing, during the tests. Now no test ever asks Windows. In the program, an answer from Windows that comes after the window has closed is left alone.

**Your checklist**

- [x] With something on your to-do list, press Alt+Shift+D: you hear the list.
- [x] With a video playing, press Alt+Shift+I: you hear how far through it is.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.8: your to-do list

- **/todo buy milk** adds to a to-do list of your own, kept between runs. **/todo** on its own reads it, numbered: "2 things to do: 1, buy milk; 2, call the bank." **/todo done 1** crosses off number 1, and **/todo done all** empties the list. It holds up to 50.

**Your checklist**

- [x] Type /todo buy milk, then /todo call the bank, then /todo: you hear both, numbered.
- [x] Close the program and open it again, then type /todo: the list is still there.
- [x] Type /todo done 1, then /todo: only call the bank is left.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.7: jump ahead or back

- **/media forward 30s** jumps ahead 30 seconds, and **/media rewind 30s** jumps back. On their own they jump 10 seconds; 1m is a minute, and a plain number is seconds. After a jump you hear where you are now. A player that does not say how long a song is cannot jump, and you hear so.

**Your checklist**

- [x] Type /media forward 30s: the video jumps ahead, and you hear the new place.
- [x] Type /media rewind: it jumps back 10 seconds.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.6: how far through

You asked for all three of the next ideas. They are built together, as one release, 4.8, each with its own checklist.

- **/media where** says how far through the song or video you are, and whether it plays: "1:23 of 3:45, playing in Spotify."
- 1452 automatic tests, 7 of them new (3 in test_now_playing.py, 4 in test_todo_list.py), for all three versions.

**Your checklist**

- [x] Play a YouTube video, then type /media where: you hear how far through, of how long, and that it plays in your browser.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.5: how long until

- **/until 17:00**, or /until 5pm, or /until 5:30 pm, says how long until then: "2 hours and 15 minutes until 5:00 PM", with "tomorrow" if that time has passed today. **/until** on its own says how long until midnight.

**Your checklist**

- [x] Type /until and a time later today: you hear how long until then.
- [x] Type /until and a time earlier today: you hear how long, and "tomorrow".
- [x] Type /until alone: you hear how long until midnight.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.4: shuffle and repeat

- **/media shuffle** turns shuffle on or off in your player; **/media repeat** goes from off, to repeat all, to repeat this song, and back to off. You hear how it is set now: "Shuffle is on in Spotify." A player that cannot, such as YouTube in a browser, says so.

**Your checklist**

- [x] In Media Player, Spotify or another music player, type /media shuffle twice: you hear shuffle on, then off (or that this player cannot).
- [x] Type /media repeat three times: you hear repeat all, this song, then off.
- [x] With only a YouTube video playing, type /media shuffle: you hear Chrome (or your browser) cannot do that.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.3: the last songs

You asked for all three of the next ideas. They are built together, as one release, 4.5, each with its own checklist.

- **/songs** says the last 10 songs heard since the program started, newest first, each with how long ago: "2 songs, newest first: Blue Song by The Band, on Spotify, 3 minutes ago; ..." A song is kept when /nowplaying, /media, or "Tell me when the song playing changes" hears it playing, once each time it changes.
- 1445 automatic tests, 9 of them new (6 in test_now_playing.py, 3 in test_until_clock.py), for all three versions.

**Your checklist**

- [x] Play two songs, pressing Alt+Shift+N during each, then type /songs: you hear both, the newest first, with how long ago.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.2: control your player

- **Alt+Shift+K**, or **/media pause**, plays or pauses; **Alt+Shift+Page Down**, or **/media next**, skips to the next song; **Alt+Shift+Page Up**, or **/media back**, goes to the song before. They work in whichever player Windows says is in use: Spotify, YouTube in a browser, Apple Music, iTunes and others. After each you hear what is playing now.
- **Fixed** for now playing: if Windows cannot answer, you now hear its plain error message, not a jumble of XML.

**Your checklist**

- [x] Play a YouTube video, then press Alt+Shift+K: it pauses, and you hear it is paused. Press it again: it plays.
- [x] In Spotify or Apple Music, press Alt+Shift+Page Down: the next song plays, and you hear its name. Alt+Shift+Page Up goes back.
- [x] Find /media with Control+K: pause, next and back are there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.1: hear when the song changes

- **"Tell me when the song playing changes"**, on the Notifications tab of settings (Alt+P there), off at first. With it ticked, the program looks every 5 seconds and tells you when a new song or video starts: "Now playing: Song by Artist, on Spotify." It only tells you, and sends nothing. The same song going on again after a pause is not said, and nor is the one already playing when you tick it.

**Your checklist**

- [x] Tick the box on the Notifications tab and press OK. Play a song, then skip to the next one: you hear "Now playing" and the new song.
- [x] Pause and play again: nothing is said.
- [x] Untick the box: changing song says nothing.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 4.0: your own words for now playing

You asked for all three of the next ideas. They are built together, as one release, 4.2, each with its own checklist. After 3.99 the numbers go on from 4.0.

- **/nowplaying words is jamming to** makes /nowplaying say your own words instead of "is listening to". Put **{song}** where the song goes, if not at the end: "/nowplaying words plays {song} loud". **/nowplaying words** on its own says them; **/nowplaying words off** goes back. Until you change it, it says "is listening to", as before.
- 1436 automatic tests, 12 of them new (in test_now_playing.py), for all three versions.

**Your checklist**

- [x] Type /nowplaying words is jamming to, then play something and type /np in a channel: it says "is jamming to" and the song.
- [x] Type /nowplaying words off, then /np: it says "is listening to" again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.99: now playing

You asked for a now playing that gets the title from YouTube, Spotify, Apple Music, iTunes and others.

- **/nowplaying**, or **/np**, says in the channel you are in what you are playing, as an action: "* Apple is listening to Song by Artist on YouTube". If nothing is playing, or it is paused, nothing is sent and you hear why.
- **Alt+Shift+N**, or **/nowplaying me**, just tells you: "Playing on YouTube in Chrome: Song by Artist." It sends nothing.
- It works with any player that tells Windows what it plays, for the media keys: Spotify, YouTube and other sites in a browser, Apple Music, iTunes, VLC, Media Player and more. Nothing is installed: the program asks Windows through its own PowerShell, in the background, which takes about a quarter of a second. In a browser it names the site, such as YouTube or SoundCloud, when that tab is the one showing in its window.
- 1424 automatic tests, 14 of them new (in test_now_playing.py). Windows is never really asked in them.

**Your checklist**

- [x] Play a video on YouTube, then press Alt+Shift+N: you hear it is playing on YouTube, with its title and channel.
- [x] Play a song in Spotify, Apple Music or iTunes, then type /np in a channel: the channel gets "is listening to" with the song and the player.
- [x] Pause it and type /nowplaying: nothing is sent, and you hear it is paused.
- [x] Find /nowplaying with Control+K: both it and /nowplaying me are there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.98: the quietest channels

You asked for all three of the next ideas. Two of them, /lastjoin and /lastleft, turned out to be covered already: /joined says who joined, left or quit, and /joined 1h looks back further. So only /quietest is built, as release 3.98.

- **/quietest** is the opposite of /busiest: it says which of your channels, on every server, have been quiet longest, quietest first (up to 5), each with how long since anyone spoke there: "Quietest first: #help, no messages since the program started; #test, 12 minutes; #python, 2 minutes." From when the program started.
- **Fixed** in the user guide: the /me sound now says it came in 3.75. Each new version number was wrongly changing it.
- 1410 automatic tests, 4 of them new (in test_quietest.py).

**Your checklist**

- [x] In two or more channels, type /quietest: you hear the quietest first, with how long since anyone spoke in each.
- [x] Find /quietest with Control+K, and press Enter on it: it does the same.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.97: the last private message

- **/lastprivate** says the last private message you got: who sent it, how long ago, and what it said. Control+Shift+F9 then answers it, as before.
- **Fixed**, after you asked me to look over everything from 3.72 on: /rejoin now gives a channel's password when it has one, and you type there again once back in; /created hides the server's modes reply only that once, so a later /mode still shows it on servers that never say when a channel was made; /waitfor follows someone who changes nickname; /readall also clears the "new" counts in the list of windows. 5 more automatic tests (in test_audit_fixes.py), 1406 in all.

**Your checklist**

- [x] After someone sends you a private message, type /lastprivate in any channel: you hear who, how long ago, and the message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.96: away for a while

- **/awayfor 30m lunch** marks you away with that reason, and marks you back by yourself after 30 minutes, saying so. Without a reason it says "Away". **/away** on its own brings you back sooner, and then the time is forgotten.

**Your checklist**

- [x] Type /awayfor 1m test: you hear you are away for 1 minute. After a minute, you hear your time away is up and you are marked back.
- [x] Type /awayfor 10m, then /away: you are back straight away, and nothing happens after 10 minutes.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.95: say that again

You asked for all three of the next ideas. They are built together, as one release, 3.97, each with its own checklist.

- **Alt+Shift+A**, or **/sayagain**, says the last thing the program said again, whatever it was: an answer to a command, a message or a notice.
- 1401 automatic tests, 6 of them new (in test_again_awayfor_lastprivate.py), for all three versions.

**Your checklist**

- [x] Type /clock, then press Alt+Shift+A: you hear the time again.
- [x] When a message is spoken, press Alt+Shift+A: you hear it again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.94: who said a word

- **/whosaid apple** says the latest message in the channel you are in with that word in it: who, how long ago, and what they said. Whole words only, and capitals do not matter.

**Your checklist**

- [x] In a busy channel, type /whosaid and a word you saw: you hear who said it, how long ago, and the message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.93: when a channel was made

- **/created** says when the channel you are in was made, such as "#python was made 12 years ago, on 3 March 2014". The first time, it asks the server; the answer is kept.

**Your checklist**

- [x] In a channel, type /created: you hear "Asking the server", then when the channel was made.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.92: waiting for someone to speak

You asked for all three of the next ideas. They are built together, as one release, 3.94, each with its own checklist.

- **/waitfor bob** tells you, with the friends sound, the next time bob says anything on that server, in a channel or privately. It tells you once. **/waitfor** on its own says who you are waiting for, and **/waitfor stop** stops.
- 1395 automatic tests, 5 of them new (in test_waitfor_created_whosaid.py), for all three versions.

**Your checklist**

- [x] Type /waitfor and the nickname of someone in a channel. When they next say something, you hear the friends sound and "has spoken, as you waited for".
- [x] When they speak again, you are not told a second time.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.91: emptying the message list

- **/clear** empties the message list of the window you are in. Chat logs are kept, and new messages show as usual.

**Your checklist**

- [x] Type /clear: you hear the list was cleared, and the message list is empty.
- [x] When the next message comes, it shows as usual.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.90: the words used most

- **/topwords** says the five words used most in the latest messages in the channel you are in (up to 200, since the program started), with how many times each. Little words such as "the", names and web addresses are left out.

**Your checklist**

- [x] In a busy channel, type /topwords: you hear five words, each with a number.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.89: closing every private conversation

You asked for all three of the next ideas. They are built together, as one release, 3.91, each with its own checklist.

- **/closeall** closes every private conversation at once, on every server, and says how many. Channels and direct chats stay open.
- 1390 automatic tests, 4 of them new (in test_closeall_topwords_clear.py), for all three versions.

**Your checklist**

- [x] With two or more private conversations open, type /closeall: you hear how many were closed, and they are gone from the list of windows.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.88: sounds off for a while

- **Alt+Shift+O**, or **/soundsoff**, turns sounds off for 30 minutes. They come back by themselves. Press it again to bring them back now. **/soundsoff 10m** turns them off for 10 minutes, or any time you give. The Sounds tab setting is not changed.

**Your checklist**

- [x] Press Alt+Shift+O: you hear sounds are off for 30 minutes, and messages make no sound.
- [x] Press Alt+Shift+O again: you hear sounds are back on, and they play again.
- [x] Type /soundsoff 1m and wait a minute: sounds come back by themselves.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.87: someone picked by chance

You asked for all three of the next ideas. The first, notes for a channel, was already there: /channelnote does it. So these two are built together, as one release, 3.88.

- **/random** picks one person in the channel you are in by chance, and says how many it picked from. It never picks you.
- 1386 automatic tests, 6 of them new (in test_random_soundsoff.py), for both versions.

**Your checklist**

- [x] In a channel, type /random a few times: you hear a different person picked, out of how many.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.86: who runs the channel

- **/ops** says who the operators are in the channel you are in, half-operators, admins and owners too, and which of them are away.

**Your checklist**

- [x] In a channel with operators, type /ops: you hear how many, and their names.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.85: rejoining a channel

- **/rejoin** leaves the channel you are in and joins it again straight away.

**Your checklist**

- [x] In a channel, type /rejoin: you hear "Rejoining", then you are back in the channel.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.84: the time now

You asked for all three of the next ideas. They are built together, as one release, 3.86, each with its own checklist.

- **Alt+Shift+T**, or **/clock**, says the time and date, such as "3:42 PM, Thursday 10 December".
- 1380 automatic tests, 5 of them new (in test_clock_rejoin_ops.py), for all three versions.

**Your checklist**

- [x] Press Alt+Shift+T: you hear the time and the date.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.83: a stopwatch

- **/stopwatch** starts a stopwatch. /stopwatch again says how long it has run, and **/stopwatch stop** says how long and stops it.

**Your checklist**

- [x] Type /stopwatch: you hear it started. Wait a little and type /stopwatch: you hear how long.
- [x] Type /stopwatch stop: you hear how long, and that it stopped.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.82: counting a word

- **/count** and a word, such as /count apple, says how many times it came up in the latest messages in the channel you are in (up to 200, since the program started), and who said it most. Whole words only, and capitals do not matter.

**Your checklist**

- [x] In a busy channel, type /count and a word you saw: you hear how many times, and who said it most.
- [x] Type /count and a made-up word: you hear it is not there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.81: who set the topic

You asked for all three of the next ideas. They are built together, as one release, 3.83, each with its own checklist.

- **/topicwho** says who set the topic of the channel you are in, and how long ago. The server says so when you join; until now the program left it out. A topic changed while you are there counts too.
- 1375 automatic tests, 3 of them new (in test_topic_count_stopwatch.py), one for each version.

**Your checklist**

- [x] Join a channel with a topic and type /topicwho: you hear who set it and how long ago.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.80: long runs of one letter said shorter

- A setting on the Speech tab, off at first: **"Say long runs of one letter shorter: loooool is said lool"** (Alt+X). Four or more of one letter or mark are said as two, so "!!!!!!" is said "!!". Three, such as "...", and numbers are left alone. The message is still shown as written.

**Your checklist**

- [x] On the Speech tab, tick "Say long runs of one letter shorter". When someone writes "loooool", you hear "lool".
- [x] Untick it: you hear every letter again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.79: back to where you were

You asked for all three of the next ideas. The third, asking before a big paste, was already there: the setting "Ask before sending several pasted lines" on the Window tab does it, so these two are built together, as one release, 3.80.

- **Alt+Shift+B**, or **/back**, goes back to the channel or conversation you were in just before this one. Again, and you are back where you started, so it switches between two places. If that place has since been closed, it says so.
- 1372 automatic tests, 4 of them new (in test_back_repeats.py), for both versions.

**Your checklist**

- [x] Go to one channel, then another. Press Alt+Shift+B: you hear "Back in" and the first channel.
- [x] Press Alt+Shift+B again: you are back in the second.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.78: marking everything read

- **Alt+Shift+R**, or **/readall**, marks every channel and conversation read, on every server, at once: the unread counts are cleared, and servers that keep read markers are told, as going to each one would. It says how many places.

**Your checklist**

- [x] With unread messages in other channels, press Alt+Shift+R: you hear how many places were marked read.
- [x] Type /unread: you hear nothing is unread.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.77: Tab finishes commands

- A setting on the Keys tab, off at first: **"Tab finishes commands as well as names, such as /jo to /join"** (Alt+C). With it on, typing /jo and pressing Tab gives "/join "; Tab again gives the next command starting the same, and it says "1 of 2". Names after a command, such as /msg bo, still finish as names.

**Your checklist**

- [x] On the Keys tab, tick "Tab finishes commands". In the typing box, type /jo and press Tab: you hear /join, and it is in the box.
- [x] Press Tab again: you hear the next command that starts with /jo.
- [x] Type /zzz and press Tab: you hear no command starts with it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.76: /me said without the star

You asked for all three of the next ideas. They are built together, as one release, 3.78, each with its own checklist.

- A setting on the Speech tab, off at first: **"Say /me actions without the star: * bob waves is spoken bob waves"** (Alt+K). "* bob waves" is then said "bob waves". The star is still shown, and a star in the middle of someone's words is still said.
- 1368 automatic tests, 5 of them new (in test_star_tab_readall.py), for all three versions.

**Your checklist**

- [x] On the Speech tab, tick "Say /me actions without the star". When someone uses /me, you hear their name and the action, with no star.
- [x] Untick it: the star is said again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.75: Alt+Shift arrows for chat, and a /me sound

You asked for these two.

- **Stepping through messages from other people** is now **Alt+Shift+Left** and **Alt+Shift+Right**. Control+Left and Right are left to the typing box, so they jump by word again, whatever the setting. The setting on the Keys tab is now "Alt+Shift+Left and Alt+Shift+Right step through chat only", on as before. Control+Up and Down are unchanged.
- **A sound for /me actions**, such as "* bob waves", in a channel. It plays only once you choose it, on the Sounds tab ("Sound when someone does an action, with /me") or with **/sound me standard**; until then an action plays the message sound, as before. A pack can have its own action.wav. A mention or private message keeps its own sound.
- 1363 automatic tests, 4 of them new (3 in test_arrows_action_sound.py, and one in test_window.py), and one changed for the new keys.

**Your checklist**

- [x] In the typing box, type a few words and press Control+Left and Control+Right: the cursor jumps by word.
- [x] Press Alt+Shift+Left and Alt+Shift+Right: you step through messages from other people.
- [x] Type /sound me standard. When someone uses /me in a channel, you hear the new sound.
- [x] On the Sounds tab, "Sound when someone does an action, with /me" is in the list of events.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.74: how long it has been running

- **/uptime** says how long the program has been open, how long each server has been connected, and how many channel and private messages have come in since it opened.
- Fixed: a message from the server that arrived just as the window closed could still be shown, and that logged an error. It is now let go. Found by the release check, once in a while.

**Your checklist**

- [x] Type /uptime: you hear how long the program has been open, how long your server has been connected, and how many messages.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.73: who is away

- **/awaylist** says who in the channel you are in is marked away: "2 people in #python are away: bob, carol." Only servers that tell you (away-notify, or after the people list asked) say so.

**Your checklist**

- [x] In a channel, type /awaylist: you hear who is away, or that no one is.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.72: answering whoever mentioned you

You asked for all three of the next ideas. They are built together, as one release, 3.74, each with its own checklist.

- **Alt+Shift+M**, or **/mentioned**, puts "bob: " in the typing box, with the cursor after it, for the last person who mentioned you in the channel you are in. It says who.
- Nothing changes until you use it.
- 1359 automatic tests, 5 of them new (in test_mentioned_away_uptime.py), for all three versions.

**Your checklist**

- [x] After someone mentions you in a channel, press Alt+Shift+M: you are in the typing box with their name and a colon, and you hear who.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 10 December 2026, and every item passed.

## Added in 3.71: someone's other nicknames

- **/nicks bob** says the nicknames bob has used since the program started, in order: "Nicknames: bob, then bob_away, then bobby." It works with any of those names.

**Your checklist**

- [x] After someone changes nickname, type /nicks and either name: you hear both, in order.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.70: who am I

- **/whoami** says your nickname, which server you are on, whether you are marked away (and why), and your channels; and your nickname on each other connected server: "You are Apple on Libera, marked away: lunch, in 2 channels: #python, #help."

**Your checklist**

- [x] Type /whoami: you hear your nickname, the server and your channels.
- [x] Type /away lunch, then /whoami: you also hear you are marked away, and why.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.69: the busiest channels

You asked for all three of the next ideas. They are built together, as one release, 3.71, each with its own checklist.

- **/busiest** says which of your channels, on every server, have had the most messages in the last 10 minutes, busiest first (up to 5): "Busiest in the last 10 minutes: #python 30, #help 12." **/busiest 1h** looks back an hour.
- Nothing changes until you use it.
- 1354 automatic tests, 3 of them new (in test_busiest_whoami_nicks.py), for all three versions.

**Your checklist**

- [x] In two or more channels, type /busiest: you hear the busiest first, with how many messages.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.68: who came and went

- **/joined** says who joined, left or quit the channel you are in during the last 10 minutes, oldest first: "In the last 10 minutes in #python: dave joined, carol left, bob quit." **/joined 1h** looks back an hour. From when the program started.

**Your checklist**

- [x] In a busy channel, type /joined: you hear who came and went lately.
- [x] Type /joined 1h: you hear the last hour.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.67: ignoring someone for a while

- **/ignore bob 1h** ignores bob for an hour, then stops by itself; closing the program stops it too. It is not saved in your settings. **/ignore** lists them with how long is left; **/unignore bob** stops it sooner. /ignore bob without a time works as before, for good.

**Your checklist**

- [x] Type /ignore and someone's name and 1m: you hear for how long, and their messages are hidden.
- [x] Type /ignore: you hear them, with how long is left.
- [x] After a minute, their messages show again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.66: spelling a name

You asked for all three of the next ideas. They are built together, as one release, 3.68, each with its own checklist.

- **/letters bob_99** spells a nickname, or any word, letter by letter: "b, o, b, underscore, 9, 9". It says capitals, and names signs such as underscore, dash, bar and brackets. Up to 60 characters.
- Nothing changes until you use it.
- 1351 automatic tests, 5 of them new (in test_letters_ignore_joined.py), for all three versions.

**Your checklist**

- [x] Type /letters and a nickname with a sign in it, such as /letters Bob_99: you hear "capital B, o, b, underscore, 9, 9".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.65: copying the latest messages

- **Alt+Shift+C**, or **/copylast**, copies the newest message where you are to the clipboard and says it; **/copylast 3** copies the last three (up to 10), one to a line.

**Your checklist**

- [x] In a channel, press Alt+Shift+C, then paste somewhere: the newest message is there.
- [x] Type /copylast 3 and paste: the last three are there, one to a line.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.64: what one person said

- **/from bob** says bob's last 5 messages in the channel or conversation you are in, oldest first; **/from bob 10** says more, up to 20. From when the program started.

**Your checklist**

- [x] After someone has said a few things, type /from and their name: you hear their last messages, oldest first.
- [x] Type /from and a name nobody uses: you hear they have not said anything there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.63: snoozing every channel

You asked for all three of the next ideas. They are built together, as one release, 3.65, each with its own checklist.

- **/snoozeall 30m** snoozes every channel, on every server, at once: only messages that mention you, and private messages, are spoken until the time is up (up to a day). **/snoozeall** says until when; **/snoozeall off** wakes them all. /where says a channel is snoozed, as with /snooze. Not kept when the program closes.
- Nothing changes until you use it.
- 1346 automatic tests, 5 of them new (in test_snoozeall_from_copy.py), for all three versions.

**Your checklist**

- [x] Type /snoozeall 1m: channel messages stop being spoken, but a mention or private message is.
- [x] After a minute, channel messages are spoken again.
- [x] Type /snoozeall 30m, then /snoozeall off: you hear every channel is awake.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.62: catching up on a channel

- **/catchup** says what was said in the channel you are in while you were last away from it: how long you were away, how many messages, from whom, busiest first, and how many mentioned you. From when the program started.
- The release check failed once in 22 runs: it gave the pretend server a fixed 0.8 seconds to receive everything, and the program spaces out what it sends. It now waits until the lines arrive, up to 10 seconds. Only the check changed; the program did not.

**Your checklist**

- [x] Go to another channel for a while, then come back and type /catchup: you hear how long you were away, how many messages, and who sent them.
- [x] In a channel you have not left, type /catchup: you hear you have not been away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.61: a faster or slower voice

- **Alt+Shift+F**, or **/faster**, makes the program's own Windows voice a step faster (10 of 100); **Alt+Shift+S**, or **/slower**, a step slower. It says the new speed, and keeps it, as the Speech tab does. When the program speaks through your screen reader, it says the screen reader keeps its own speed.

**Your checklist**

- [x] With Speak with set to a Windows voice on the Speech tab, press Alt+Shift+F: the voice is faster, and you hear the speed.
- [x] Press Alt+Shift+S twice: it is slower.
- [x] With Speak with set to your screen reader, press Alt+Shift+F: you hear the screen reader keeps its own speed.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.60: who is typing

You asked for all three of the next ideas. They are built together, as one release, 3.62, each with its own checklist.

- **/typing** says who is typing in the channel or conversation you are in right now: "bob and carol are typing in #python." Only servers that share typing (IRCv3) say so; others always say no one is.
- Nothing changes until you use it.
- 1341 automatic tests, 5 of them new (in test_typing_speed_catchup.py), for all three versions.

**Your checklist**

- [x] In a quiet channel, type /typing: you hear no one is typing.
- [x] On a server that shares typing, while someone is typing, type /typing: you hear their name.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.59: dice and picking at random

- **/roll 2d6** rolls two six-sided dice and says each and the total; **/roll** rolls one; **/roll d20+3** adds 3. **/pick pizza, pasta or salad** picks one at random. Nothing is sent unless you put **send** after the command, such as /roll send 2d6, which sends the result to the channel.

**Your checklist**

- [x] Type /roll 2d6: you hear two numbers and the total.
- [x] Type /pick tea or coffee: you hear which was picked.
- [x] In a channel, type /roll send d20: the result is sent there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.58: a quick calculator

- **/calc 12*7+3** says the answer. + - * /, x for times, ^ for powers, % and brackets all work. **/calc send 12*7** puts "12*7 = 84" in the typing box, to send or change. It works the sum out itself, safely: nothing typed is run as a program.

**Your checklist**

- [x] Type /calc 12*7+3: you hear 87.
- [x] Type /calc 1/0: you hear it divides by zero.
- [x] Type /calc send 2^10: the typing box has "2^10 = 1024".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.57: is the server slow

You asked for all three of the next ideas. They are built together, as one release, 3.59, each with its own checklist.

- **/lag** asks the server for an answer (a PING) and says how long it took, in milliseconds, and how long you have been connected: "The server answered in 85 milliseconds. Connected for 2 hours."
- Nothing changes until you use it.
- 1336 automatic tests, 6 of them new (in test_lag_calc_dice.py), for all three versions.

**Your checklist**

- [x] On a connected server, type /lag: you hear "Asking the server", then how many milliseconds it took and how long you have been connected.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.56: favourite channels

- **/pin** makes the channel or conversation you are in a favourite; **/unpin** stops; **/pinned** lists them. **Alt+Shift+P**, or **/pinned next**, goes to your next favourite that is open, skipping the rest. Kept for each server, and they follow a channel the server renames.

**Your checklist**

- [x] In two channels, type /pin in each.
- [x] From a third channel, press Alt+Shift+P: you go to a favourite. Press it again: you go to the other one.
- [x] Type /pinned: you hear your favourites. Type /unpin: you hear it is no longer one.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.55: the old topic

- **/oldtopic** says what the topic of the channel you are in was before it last changed, who changed it, and how long ago. From when you joined.

**Your checklist**

- [x] In a channel whose topic has not changed, type /oldtopic: you hear it has not changed since you joined.
- [x] After someone changes the topic (or you do, with /topic), type /oldtopic: you hear the topic before, who changed it, and when.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.54: where am I

You asked for all three of the next ideas. They are built together, as one release, 3.56, each with its own checklist.

- **Alt+Shift+W**, or **/where**, says the channel or conversation you are in, its server, how many people are in it, and anything you set for it: snoozed, only mentions or nothing spoken, a note, a favourite. In a server's status window, it says which server and whether it is connected.
- Nothing changes until you use it.
- 1330 automatic tests, 5 of them new (in test_where_topic_pins.py), for all three versions.

**Your checklist**

- [x] In a channel, press Alt+Shift+W: you hear the channel, the server and how many people.
- [x] Type /snooze 30m, then press Alt+Shift+W again: you also hear it is snoozed, and until when.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.53: quoting a message

- **Alt+Shift+Q**, or **/cite**, puts the message you are on in the message list (Alt+M), or else the newest one where you are typing, into the typing box in quotes, with the cursor after it, so you can answer with its words in front. It says what it quoted.

**Your checklist**

- [x] In the message list, go to a message and press Alt+Shift+Q: you are in the typing box, with that message in quotes.
- [x] In the typing box, press Alt+Shift+Q: the newest message is quoted.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.52: who is talking now

- **/active** says who has spoken in the channel you are in during the last 10 minutes, and how many messages each, busiest first: "3 people spoke in #python in the last 10 minutes: bob 5, carol 2, dave 1." **/active 1h** looks back an hour. From when the program started.

**Your checklist**

- [x] In a busy channel, type /active: you hear who has spoken lately, busiest first.
- [x] Type /active 1h: you hear the last hour instead.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.51: fixing a typo in what you just sent

You asked for all three of the next ideas. They are built together, as one release, 3.53, each with its own checklist.

- **/fix teh the** sends "*the" to the channel or conversation you are in, the usual way to correct a word on IRC. It first checks your last message there had "teh" in it (in any case). **/fix the** sends "*the" without checking.
- Nothing changes until you use it.
- 1325 automatic tests, 4 of them new (in test_fix_active_quote.py), for all three versions.

**Your checklist**

- [x] In a channel, send a message with a typo, then type /fix, the typo and the right word: "*" and the right word is sent.
- [x] Type /fix with a word that was not in your message: you hear it was not there, and nothing is sent.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.50: how long is my message

- **Alt+Shift+L**, or **/length**, says how many characters are in the typing box, and how many more fit before it is sent in two parts: "42 characters. 380 more fit in one message." A longer one says how many parts it will be sent in.
- The test that failed now and then: running the tests 12 times showed a crash, once, inside a test of settings, caused by leftover windows from earlier tests being cleaned up at a bad moment. The tests now clean them up straight after each window test, which should stop it. Because it happened only once in 12 runs, I cannot be sure yet. Only the tests changed; the program did not.

**Your checklist**

- [x] Type a short message and press Alt+Shift+L: you hear how many characters, and how many more fit.
- [x] Paste a very long message and press Alt+Shift+L: you hear how many parts it will be sent in.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.49: typing history for each channel

- A setting on the Keys tab, off at first: **"Up and Down in the typing box bring back only what I typed in the channel I am in"** (Alt+T). With it on, each channel and conversation keeps its own list. Off keeps one list for everywhere, as before.

**Your checklist**

- [x] Turn the setting on. Type something in one channel, then something else in another.
- [x] In each channel, press Up: you hear only what you typed there.
- [x] Turn it off: Up brings back everything again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.48: snoozing a channel

You asked for all three of the next ideas. They are built together, as one release, 3.50, each with its own checklist.

- **/snooze 30m** speaks only messages that mention you, in the channel or conversation you are in, for 30 minutes (up to a day). Then it speaks as before by itself. **/snooze** says whether it is snoozed and until when; **/snooze off** wakes it now. Not kept when the program closes.
- Nothing changes until you use it.
- 1321 automatic tests, 6 of them new (in test_snooze_history_length.py), for all three versions.

**Your checklist**

- [x] In a busy channel, type /snooze 1m: you hear it is snoozed, and messages stop being spoken, but one that mentions you is.
- [x] After a minute, messages are spoken again.
- [x] Type /snooze 30m, then /snooze off: you hear it is awake.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.47: how busy a channel has been

- **/stats** in a channel says how many messages since the program started, from how many people, and the three who said the most: "#python: 120 messages since 14:05, from 15 people. Most: bob 40, carol 22, dave 10."

**Your checklist**

- [x] In a busy channel, type /stats: you hear how many messages, from how many people, and who said the most.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.46: when someone was last around

You asked for all three of the next ideas: these two, and finding the test that failed now and then (see 3.47).

- **/seen bob** says when bob was last around and what they did: joined, left, quit, spoke, sent you a private message, or changed nickname; and which of your channels bob is in now. "bob quit 20 minutes ago." The server you are on is looked at first. From when the program started.
- Nothing changes until you use it.
- 1315 automatic tests, 4 of them new (in test_seen_stats.py), for both versions.

**Your checklist**

- [x] Type /seen and the name of someone in your channel who has spoken: you hear they spoke, how long ago, and that they are in it now.
- [x] After someone leaves or quits, /seen and their name: you hear they left or quit, and how long ago.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.45: a note of your own for a channel

- **/channelnote ask about the meetup** saves a note for the channel or conversation you are in. It is said when you join it, and when you move to it ("Your note:"), until **/channelnote off** takes it away. **/channelnote** says it.
- Kept for each server and channel; follows a channel the server renames.

**Your checklist**

- [x] In a channel, type /channelnote and some words: you hear it is saved.
- [x] Move to another channel and back: you hear "Your note:" and your words.
- [x] Type /channelnote off: moving back no longer says it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.44: hiding messages with some words

- **/hidewords spoiler, crypto** hides channel messages with any of those words, matched whole, in any case: not shown, not spoken. A message that mentions you, and a private message, still are.
- **/hidewords** says the words; **/hidewords off** stops. Kept in your settings.

**Your checklist**

- [x] Type /hidewords and a word: you hear messages with it are hidden.
- [x] When someone says that word in a channel: nothing is said, and Alt+M does not show it.
- [x] Type /hidewords off: messages with it are back.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.43: what someone last said

You asked for all three of the next ideas. They are built together, as one release, 3.45, each with its own checklist.

- **/last bob** says bob's latest message, where, and how long ago: "bob, 5 minutes ago in #python: see you there", or "privately". The server you are on is looked at first, then the others. From when the program started.
- Nothing changes until you use it.
- 1311 automatic tests, 7 of them new (in test_last_hide_notes.py), for all three versions.

**Your checklist**

- [x] After someone has spoken in a channel, type /last and their name: you hear what they said, how long ago, and where.
- [x] Type /last and a name nobody uses: you hear they have not said anything you saw.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.42: saying what a link is

- **"Say the title of web pages people link to"** on the Privacy tab (Alt+W), off at first. When someone posts a link in a channel or a private message, the program asks that site for the page, and says its title: "Link: Python 3.15 released".
- Only the first link in a message, only web pages, at most 6 seconds; nothing is said if it cannot be had. The site learns your computer's address, which is why it is off at first. Not for hushed people.

**Your checklist**

- [x] Control+comma, Privacy tab, Alt+W: tick it, and OK.
- [x] Have someone post a link to a web page, such as https://www.python.org: a moment later you hear "Link:" and the page's title.
- [x] Untick it: links are not looked up.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.41: a sound for one person

- **/personsound bob join**: bob's channel messages play the join sound, so you know who it is before the name; you hear the sound as you choose it. The sounds are mention, private, join, leave, connect, disconnect and notify.
- A message that mentions you, and a private message, keep their own sounds. **/personsound bob off** takes it away; **/personsound** says who has one. Kept in your settings.

**Your checklist**

- [x] Type /personsound and the name of someone who talks, then notify: you hear the notify sound, and that it is chosen.
- [x] When they speak in a channel: the notify sound plays, not the message tick.
- [x] Type /personsound and their name, then off: the usual sound again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.40: saying less of a long message

You asked for all three of the next ideas. They are built together, as one release, 3.42, each with its own checklist.

- **/speakwords 40** says at most the first 40 words of a new message, then "and more" (from 5 to 500). The message list has all of it, and Control+1 reads the latest in full. **/speakwords off** says all of it again; **/speakwords** says which it is. Kept in your settings.
- 1304 automatic tests, 10 of them new (in test_words_sounds_titles.py), for all three versions.

**Your checklist**

- [x] Type /speakwords 5: you hear "At most 5 words".
- [x] When someone sends a long message: you hear its first 5 words, then "and more". Control+1 reads all of it.
- [x] Type /speakwords off: whole messages are said again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.39: a channel's topic, when you move to it

- **"Say a channel's topic when I move to it"** on the Speech tab (Alt+M), off at first. Going to a channel you are already in says "Topic:" and its topic, once, after what moving says; or "No topic."
- Joining a channel says its topic anyway, so it is not said twice then.

**Your checklist**

- [x] Control+comma, Speech tab, Alt+M: tick it, and OK.
- [x] Be in two channels. Move to the other: after its name, you hear its topic.
- [x] Untick it: moving says only where you are, as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.38: how many people, when you join

- **"Say how many people are in a channel when I join it"** on the Speech tab (Alt+J), off at first. Joining then says, for example, "214 people in #python." after "You joined".
- Only when you join, not on /names.

**Your checklist**

- [x] Control+comma, Speech tab, Alt+J: tick it, and OK.
- [x] Join a channel: you hear how many people are in it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.37: hushing someone

You asked for all three of the next ideas. They are built together, as one release, 3.39, each with its own checklist.

- **/hush bob**: bob's channel messages are still shown, but not spoken, and play no sound, unless bob mentions you. Private messages from bob are still spoken. Unlike /ignore, nothing is hidden.
- **/hush** on its own says who is hushed; **/unhush bob** undoes it. Kept in your settings.
- 1294 automatic tests, 8 of them new (in test_hush_count_topic.py), for all three versions.

**Your checklist**

- [x] In a channel, type /hush and someone who talks there: you hear they are hushed.
- [x] When they speak: nothing is said, but Alt+M shows the message.
- [x] Type /unhush and their name: their messages are spoken again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.36: quiet hours

- **/quiethours 22:00 7:00** (or 10pm 7am): every day between those times it is quiet by itself, as quiet mode, and the sounds of ordinary messages and joins do not play either. Your name, private messages and important notices still get through.
- **/quiethours** says the hours and whether it is quiet now; **/quiethours off** takes them away. Kept in your settings.

**Your checklist**

- [x] Look at the clock, and type /quiethours with the minute just past and an hour from now, such as /quiethours 14:00 15:00: you hear "Quiet hours are now from".
- [x] Type /quiethours: you hear it is quiet now. Ordinary messages in a channel are not spoken and make no sound; your name still is.
- [x] Type /quiethours off: messages are spoken again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.35: saved phrases

- **/phrase add Hello everyone, welcome!** saves a phrase; **/phrase add hi = Hello everyone** saves one named hi. At most 9.
- **Alt+Shift+1 to Alt+Shift+9**, or **/phrase 2** or **/phrase hi**, put that phrase in the typing box, and you hear it. Change it if you like; Enter sends it.
- **/phrase** says them, numbered; **/phrase remove 2** takes one away. Kept in your settings.

**Your checklist**

- [x] Type /phrase add hi = Hello everyone: you hear "Saved as phrase 1, hi".
- [x] Press Alt+Shift+1: you hear "Hello everyone", and it is in the typing box. Enter sends it.
- [x] Type /phrase, then /phrase remove 1: you hear them, then that it was taken away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.34: answering private messages while you are away

You asked for all three of the next ideas. They are built together, as one release, 3.36, each with its own checklist.

- **"While I am away, answer each private message once with my away message"** on the Away tab (Alt+R), off at first.
- While a server says you are away (by /away, or by being away from the computer), each person who sends you a private message gets one notice, "I am away:" and your away message. You see "Told bob you are away" in the messages, not spoken. They get it again only after you have been back.
- 1286 automatic tests, 11 of them new (in test_away_phrases_quiet.py), for all three versions.

**Your checklist**

- [x] Control+comma, Away tab, Alt+R: the box is not ticked. Tick it, and OK.
- [x] Type /away Gone fishing. Have someone (or your second copy of the program) send you two private messages: they get "I am away: Gone fishing" once.
- [x] Type /away on its own to come back: no more answers.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.33: /tell messages kept when the program closes

- With **"Keep reminders, messages for later and /tell messages saved when the program closes"** ticked (Window tab, Alt+V, renamed from 3.25's), /tell messages are kept in tells.json in the settings folder, and wait again when the program starts. You hear "Your /tell messages are waiting again."
- Not ticked, nothing is kept, as before.

**Your checklist**

- [x] With Alt+V on the Window tab ticked, type /tell and someone not there, then a message.
- [x] Close the program completely and start it: you hear your /tell messages are waiting again, and /tell lists it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.32: hearing another channel without going there

- **Control+Shift+F12** puts "/peek " in the typing box. **/peek #python** says the last 3 messages in #python, on the server you are on; the # can be left out. **/peek python 5** says the last 5 (at most 10). **/peek bob** does the same for your conversation with bob.
- Only messages from people count, not joins and leaves; from when the program started.

**Your checklist**

- [x] Join two channels. Stay in one, and press Control+Shift+F12, type the other's name and Enter: you hear "Last 3 in" it, and its messages. You are still where you were.
- [x] Type /peek and the other channel, then 1: you hear only its newest message.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.31: answering your last private message from anywhere

You asked for all three of the next ideas. They are built together, as one release, 3.33, each with its own checklist.

- **Control+Shift+F9** puts "/answer " in the typing box. **/answer and words** sends them privately to whoever last sent you a private message, on any server, and you stay where you are. You hear "Sent to bob."
- **/answer** on its own says who that is, and on which server. It follows them if they change nickname.
- Nothing changes until you use it.
- 1275 automatic tests, 9 of them new (in test_answer_peek_kept_tells.py), for all three versions.

**Your checklist**

- [x] Have someone send you a private message (or use your own second copy of the program). Stay in a channel.
- [x] Press Control+Shift+F9, type thanks and Enter: you hear "Sent to" them, and you are still in the channel.
- [x] Type /answer: you hear who your last private message was from.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.30: exporting saved messages

- **Export (Alt+X)** in Shift+F11's saved messages writes the ones the list shows, newest first, with their notes, where and when, to a text file you choose; "Saved messages.txt" in Documents is offered. With Find, only the ones it shows.
- **/exportsaved** does the same for all of them; **/exportsaved and a file name** writes them there without asking (a name without a folder goes in Documents).

**Your checklist**

- [x] Shift+F11, then Alt+X: a save box offers "Saved messages.txt". Press Enter: you are told how many were exported, and where.
- [x] Open that file in Notepad: each message, with its note and where it was, and a blank line between them.
- [x] Type /exportsaved test: it is written to test.txt in Documents.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.29: a voice of its own for one channel

- **Control+Shift+F7, or /channelvoice**: **/channelvoice list** says the Windows voices on your computer, numbered. **/channelvoice 2** has the second speak the new messages in the channel or conversation you are in; **/channelvoice 2 70** at speed 70 (0 to 100, 50 is its own speed); **/channelvoice speed 70** changes only the speed.
- **/channelvoice** says which voice it has; **/channelvoice off** goes back to your usual speech.
- Everything else is still spoken by NVDA, and the two can speak at the same time. Kept for each server and channel; follows a renamed channel. Nothing changes until you choose one.

**Your checklist**

- [x] In a channel, press Control+Shift+F7, type list and Enter: you hear the Windows voices, numbered.
- [x] Type /channelvoice 1 and Enter: you hear it is now spoken by that voice. The next message there is spoken by that voice, not NVDA; messages elsewhere are still NVDA.
- [x] Type /channelvoice speed 80: it is faster. Type /channelvoice off: that channel is NVDA again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.28: a message for someone when they are next seen

You asked for all three of the next ideas. They are built together, as one release, 3.30, each with its own checklist.

- **Control+Shift+F8, or /tell bob see you at 8**: waits until bob is next seen on the server you are on, then sends it to them privately. You hear "bob was just seen, so your message was sent to them."
- Seen means joining one of your channels, saying something where you can see it, or changing nickname to bob. Old messages fetched from history do not count.
- **/tell** says what is waiting, numbered; **/tell cancel 2** cancels one, and **/tell cancel all** all of them. Kept only while the program runs.
- Nothing changes until you use it, so it needs no setting.
- 1266 automatic tests, 14 of them new (in test_tell_voice_export.py), for all three versions.

**Your checklist**

- [x] On a server, press Control+Shift+F8: "/tell " is in the typing box. Type the nickname of someone not there now (or a friend, or your own second copy of the program), a space, and hello, then Enter: you hear "When ... is next seen".
- [x] Type /tell: you hear it waiting, numbered.
- [x] When that person joins or speaks in one of your channels: you hear they were just seen, and the message is sent to them privately.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.27: half-typed text kept for each channel

- **"Keep half-typed text for each channel, and bring it back when you return"** on the Window tab (Alt+X), off at first: what is in the typing box stays where it is today, going with you to the next channel.
- With it ticked, moving to another channel, conversation or server (any way: keys, the windows list, /join, going to a mention) keeps your unfinished words with the place you left. The new place's box is empty, or has what you left there. Kept only while the program runs.

**Your checklist**

- [x] Control+comma, Window tab, Alt+X: tick it, and OK.
- [x] In one channel, type some words but do not press Enter. Move to another channel: the typing box is empty. Move back: your words are there, with the cursor at the end.
- [x] Untick it: words in the box go with you to the next channel, as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.26: reminders at a time of day, and repeating ones

- **/remind at 15:30 call mum**: at that time today, or tomorrow if it has passed. 3pm, 3:30pm, 3:30 pm and 9:05 work too. You hear "At 15:30, in 2 hours and 5 minutes, I will remind you: call mum".
- **/later at 9:00 good morning** sends a message at that time of day.
- **/remind every 1h stretch** reminds you every hour until you cancel it; from every minute to once a day. /reminders says "every 1 hour, next in ...". Messages for later do not repeat.

**Your checklist**

- [x] Look at the clock, and type /remind at and the next minute, such as /remind at 14:31 tea: you hear "At 14:31, in ..." and then, at that minute, "Reminder: tea".
- [x] Type /remind every 1m stretch: you hear "Reminder: stretch" each minute. /reminders, then /reminders cancel and its number: it stops.
- [x] Type /remind every 30s too often: you are told it must be from a minute to a day.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.25: keeping reminders when the program closes

You asked for all three of the next ideas. They are built together, as one release, 3.27, each with its own checklist.

- **"Keep reminders and messages for later saved when the program closes"** on the Window tab (Alt+V), off at first, so nothing changes until you tick it.
- They are kept in reminders.json in the settings folder. When the program starts, a reminder that came due while it was closed is said at once ("Reminder, due while the program was closed: ..."), with the mention sound.
- A message for later that came due while it was closed is **not** sent late; you are told instead. One still to come is sent as usual, if you are connected and in that channel then.
- Untick it and nothing more is kept: the file is deleted.
- 1252 automatic tests, 15 of them new (in test_kept_reminders_drafts.py), for all three versions.

**Your checklist**

- [x] Control+comma, Window tab, Alt+V: the box is not ticked. Tick it, and OK.
- [x] Type /remind 1m tea, then close the program completely (Alt+F4; with the system tray on, quit from its menu). Wait two minutes and start it: you hear "Reminder, due while the program was closed: tea".
- [x] Type /remind 1h cake, close and start the program, then /reminders: cake is still waiting.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.24: mention words for one channel

- **Control+Shift+F6, or /channelwords and words**, separated by commas, adds words that count as mentions only in the channel you are in, as well as your nickname and the Speech tab's words that count everywhere. They are heard in quiet mode, play the mention sound, and go in Control+M's list.
- **/channelwords** says them, **/channelwords remove and a word** takes one away, and **/channelwords off** takes them all away.
- They are kept for each server and channel, and follow a channel the server renames (3.13).
- Nothing changes until you add some, so it needs no setting.

**Your checklist**

- [x] In a channel, press Control+Shift+F6: "/channelwords " is put in the typing box. Type tea and Enter: you hear "In" the channel, "these also count as mentions: tea".
- [x] Switch quiet mode on (settings, Speech tab, Alt+Q). Someone says "tea" in that channel: you hear it. In another channel, "tea" is not spoken.
- [x] Type /channelwords off: you hear the channel has no mention words of its own now.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.23: reminders, and sending later

- **/remind 10m check the oven**: in 10 minutes you hear "Reminder: check the oven", with the mention sound, and it is in Control+M's list.
- **/later 5m see you soon**: sends "see you soon" in 5 minutes, to the channel or conversation you are in now. If you have left it, or the server, by then, it is not sent, and you are told.
- A time is 10m, 1h, 1h30m, 90s, or just a number for minutes, at most a day.
- **/reminders** says what is waiting, numbered, with how long is left. **/reminders cancel 2** cancels the second, and **/reminders cancel all** all of them. They are kept only while the program runs.

**Your checklist**

- [x] Type /remind 1m tea: you hear "In 1 minute, I will remind you: tea". A minute later you hear "Reminder: tea".
- [x] In a channel, type /later 1m hello: a minute later "hello" is sent there, and you hear "Sent your message for later".
- [x] Type /remind 10m one, then /reminders: you hear it, with how long is left. /reminders cancel 1: you hear "Cancelled".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.22: words and names said another way

You asked for all three of the next ideas. They are built together, as one release, 3.24, each with its own checklist.

- **"Words and names said another way"** on the Speech tab (Alt+Y): one to a line, such as "ty = thank you" or "xX_dragon_Xx = dragon". Nothing after the = says nothing for it. Empty at first, so nothing changes until you add one.
- **/sayas ty = thank you** adds one, **/sayas remove ty** takes it away, and **/sayas** on its own lists them. Its answers are spoken as written, so you hear the word itself.
- Only what is spoken changes (and the braille display, which shows what is said). The message list, logs and copying keep the words as written. A word is matched whole, in any case: "ty" does not change "type".
- 1237 automatic tests, 22 of them new (in test_sayas_reminders_words.py), for all three versions.

**Your checklist**

- [x] Control+comma, Speech tab, Alt+Y: an empty box for words said another way, one to a line, so Enter there starts a new line. Type  ty = thank you, then Tab to OK and press it.
- [x] Type ty in a channel: you hear "thank you" in your own message (with your own messages spoken), and Alt+M shows "ty".
- [x] Type /sayas: you hear "1 said another way: ty as thank you". Type /sayas remove ty: you hear it is said as written again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.21: notes and finding in saved messages

- In the saved messages window (Shift+F11), **Note (Alt+N)** gives the message you are on a note of your own. It is read with the message in the list ("..., note: ask bob"), kept between visits, and empty takes it away.
- **Find (Alt+F)**, after the list, shows only the messages with every word you type, in the message, its note or where it was. Clearing it shows them all.
- Focus still starts on the list, and Enter, Delete and Escape work as before, so it needs no setting.

**Your checklist**

- [x] Shift+F11, on a saved message, Alt+N: a box asks for your note. Type one, Enter: you are back on the list, and the message now reads with "note:" and your words.
- [x] Alt+F and type a word from one message: only the matching ones are left. Tab back to the list (Shift+Tab), Enter copies it.
- [x] Close and open Shift+F11 again: the note is still there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.20: which channel a private message is about

- **"Say which channel a private message is about, when the sender's program says"** on the Speech tab (Alt+U), off at first. Some programs tag a private message with the channel it came from (IRCv3, +draft/channel-context). You then hear "Private message from bob, about #python: did you see that?".
- Off, or without the tag, private messages read as before.

**Your checklist**

- [x] Control+comma, Speech tab: "Say which channel a private message is about" (Alt+U) is there and off. Tick it, OK.
- [x] Few programs send this yet. With a friend whose program does, or by sending one to yourself on irc.ergo.chat with echo off (Window tab, Alt+H unticked): /quote @+draft/channel-context=#ergo PRIVMSG yournick :test. You hear "Private message from" you, "about #ergo".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.19: bots

You asked for all three of the next ideas. They are built together, as one release, 3.21, each with its own checklist.

- **"Say (bot) after a bot's name, and show bots in the people list"** on the Speech tab (Alt+O), off at first. On servers that mark bots (IRCv3, the bot tag), a bot's message reads "helper (bot): Hello", and its notices "Notice from helper (bot): ...". The people list says "helper, bot".
- The program also asks the server who is a bot when you join, where the server says how (BOT=B).
- 1215 automatic tests, 13 of them new (in test_bots_context_notes.py), for all three versions.

**Your checklist**

- [x] Control+comma, Speech tab: "Say (bot) after a bot's name" (Alt+O) is there and off. Tick it, OK.
- [x] On irc.ergo.chat, join a channel with a bot in it (or ask in #ergo which one has one): when it speaks, you hear "(bot)" after its name. With the people list on, it says "bot" after it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.18: people's profiles

- **"Show people's profiles"** on the Window tab (Alt+P), off at first. The program then asks the server for IRCv3 metadata, on servers that have it.
- **Control+F12, or /profile and a name**, says someone's profile in one line: their display name, pronouns, status and homepage, where set. On the people list it uses the name you are on, and in a private conversation the person you are talking to; otherwise it asks whose. The people list's menu has "Their profile" too, only with the box ticked.
- **/myprofile** says yours. **/myprofile pronouns she/her** sets one; status, name and homepage too. A key with nothing after it clears it.
- When someone in your channels changes theirs, you hear it. What the server sends as you join a channel is kept quietly, not read out.
- Not every server has profiles yet; on one that does not, Control+F12 says so.

**Your checklist**

- [x] Control+comma, Window tab: "Show people's profiles" (Alt+P) is there and off. Press Control+F12: you hear profiles are off, and where to switch them on.
- [x] Tick it, OK. On irc.ergo.chat, type /caps: if draft/metadata-2 is in the list, type /myprofile pronouns she/her, and you hear "Your pronouns are now: she/her". Then /myprofile: you hear your profile. (If it is not in the list, Control+F12 says the server has no profiles.)
- [x] With the people list on, go to someone, Applications key: "Their profile" is there. Choose it: you hear their profile, or that they have none set.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.17: people signing in, and invites to others

- **"Say when people sign in to or out of their accounts"** on the Speech tab (Alt+G), off at first: "bob signed in to their account", "bob signed out of their account" (IRCv3 account-notify).
- **"Say when someone invites another person to a channel you are in"** on the Speech tab (Alt+I), off at first: "bob invited ann to #channel" (IRCv3 invite-notify). Invites to you are said as before, either way.
- Both are skipped by quiet mode and by a channel's joins and leaves choice (Control+E), like nickname changes.

**Your checklist**

- [x] Control+comma, Speech tab: both boxes are there and off. Tick them, OK.
- [x] On irc.ergo.chat, with a second program or a friend in a channel with you: when they sign in to their account, you hear it. If they invite someone else to that channel, you hear who invited whom.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.16: changing your real name

- **"Let me change my real name"** on the Window tab (Alt+N), off at first. The program then asks the server for setname (IRCv3).
- **/setname and words** changes your real name while you are connected, and you hear "Your real name is now: ...". When someone in your channels changes theirs, you hear it, like a nickname change.
- Off, /setname says where to switch it on. Next time you connect, your real name is your nickname again, as always.

**Your checklist**

- [x] Control+comma, Window tab: "Let me change my real name" (Alt+N) is there and off. Type /setname Sam: you hear it is off, and where to switch it on.
- [x] Tick it, OK. On irc.ergo.chat, type /setname Sam: you hear "Your real name is now: Sam". Control+Shift+W and your own nickname: the who-is answer shows the new real name.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.15: registering the server's own way

You asked for all four of the next ideas. They are built together, as one release, 3.18, each with its own checklist.

- **"Register nicknames the server's own way"** on the Window tab (Alt+G), off at first. On a server that offers IRCv3 account registration, /register sends your email and password to the server itself (REGISTER), instead of to NickServ. Elsewhere it still uses NickServ.
- The server's answer is said in plain words. If it sends a code, usually by email, **/verify and the code** finishes. A failure is always said, such as "Could not register: Password too weak."
- The password is still saved with the server, locked, and never shown or spoken.
- 1202 automatic tests, 28 of them new (in test_accounts_profiles.py), for all four versions.

**Your checklist**

- [x] Control+comma, Window tab: "Register nicknames the server's own way" (Alt+G) is there and off. Tick it, OK.
- [x] On irc.ergo.chat, with a new nickname nobody has (/nick and a new name), type /register and fill in the window: you hear "Asked the server to register", then the server's answer in plain words.
- [x] If it asks for a code, type /verify and the code from your email: you hear that the account is registered. (If you would rather not make an account there, check only that /verify 123 says no registration is waiting.)

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.14: saved messages

- **Control+F11, or /savemessage**, saves the line you are on in the message list, or from the typing box the newest line, to a list kept between visits. You hear "Saved" and the start of it. Saving the same one twice says it is already saved. It is also in the message list's Applications key menu, "Save this message", which is now always there.
- **Shift+F11, or /saved**, lists them, newest first, each with where it was and when you saved it. Copy (Alt+C, or Enter) and Remove (Alt+R, or Delete); Escape closes it.
- They are kept in saved_messages.json, in the SimpleIRC folder, and go into a backup with your settings.
- Nothing changes until you press the key, so it needs no setting.

**Your checklist**

- [x] Alt+M, go to a message, press Control+F11: you hear "Saved" and the message. Press it again: you hear it is already saved.
- [x] From the typing box, press Shift+F11: the saved messages window opens on that message, with where it was and when.
- [x] Press Enter: the window closes, you hear "Copied", and Control+V in the typing box pastes it.
- [x] Shift+F11, then Delete: it is removed. With nothing left the window closes; Shift+F11 then says you have no saved messages.
- [x] Alt+M, Applications key: "Save this message" is in the menu.
- [x] Close the program and open it again: a message you saved is still in Shift+F11's list.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.13: when a server renames a channel

- **"Follow a channel when the server renames it"** on the Window tab (Alt+L), off at first. The program then asks the server for channel-rename (IRCv3).
- When a channel you are in is renamed, you hear "#old is now called #new" and the reason. You are still in it, with its people, topic, unread messages and window (in the same place in the Windows list), all under the new name.
- Your saved channels for that server, and your speech (/speak), sounds (Control+F6) and joins-and-leaves (Control+E) choices for it, move to the new name, keeping its password, and you hear "Your saved choices for #old now go with #new."
- Off, the server makes it look as if you left the old channel and joined the new one, as before.

**Your checklist**

- [x] Control+comma, Window tab: "Follow a channel when the server renames it" (Alt+L) is there and off. Tick it, OK.
- [x] On irc.ergo.chat, make a channel of your own (/join #a-new-name-of-yours), then rename it with /quote RENAME #a-new-name-of-yours #another-name-of-yours: you hear it is now called the new name, and you can still talk there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.12: the server's warnings and notes

You asked for all three of the next ideas. They are built together, as one release, 3.14, each with its own checklist.

- **"Say the server's warnings and notes"** on the Window tab (Alt+S), off at first. Newer servers send short lines when something could not be done (FAIL), or with a warning (WARN) or a note (NOTE), naming the command it is about. They were left unsaid; with the box ticked they are shown and spoken in plain words, such as "The server could not do NICK: That nickname is reserved."
- A failed delete (3.6) is still always said, once.
- **Also fixed:** a deleted message was changed in the window from the network's thread, instead of waiting its turn on the window's own thread like every other line. That could rarely upset the window. It now waits its turn.
- 1174 automatic tests, 20 of them new (in test_notes_renames_saved.py), for all three versions.

**Your checklist**

- [x] Control+comma, Window tab: "Say the server's warnings and notes" (Alt+S) is there and off. Tick it, OK.
- [x] On irc.ergo.chat, join a new channel of your own (/join #a-new-name-of-yours), then type /quote RENAME #a-new-name-of-yours #ergo: as #ergo is taken, you hear "The server could not do RENAME" and why. (Most refusals still come the old way, as "Server message".)
- [x] Untick it, OK, and do the same: you hear nothing, as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.11: taking back a reaction

- Reacting again with a reaction you already gave **takes it back** (a +draft/unreact tag), and you hear "Took back 👍 from bob's message". In the list Shift+F2 offers, yours say "yours, choose it to take it back".
- **/unreact** takes back your latest reaction to the message, and /unreact and a reaction that one.
- When someone takes theirs back you hear "bob took back 👍 from your message".
- Your reactions are remembered while the program runs, including ones you sent from another device, when echo is on.

**Your checklist**

- [x] With reactions ticked, Shift+F2 on a message and choose thumbs up. Shift+F2 again: thumbs up now says "yours, choose it to take it back". Choose it: you hear "Took back".
- [x] React with /react 🎉, then type /unreact: you hear that you took back 🎉.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.10: following a conversation

- **Control+F2, or /thread**, opens a window with the message you are on (or the newest where you are typing), and every reply to it or to its replies, oldest first. Each line says whom it answers, when that is not the line just before it: "You, replying to ann: me too".
- **Enter, or Reply (Alt+R)**, replies to the message you are on in it; Escape closes it. It is also on the message list's menu, "Show the conversation".
- It needs replies ticked, and shows what the program has seen since it started (the last 2000 messages on each server).

**Your checklist**

- [x] On irc.ergo.chat with replies ticked, after a message and a couple of replies to it, go to one of them in the message list and press Control+F2: a window "Conversation in" the channel opens, listing them oldest first.
- [x] Arrow to one and press Enter: the window closes and you hear "Replying to" that message. Type and Enter sends the reply.
- [x] Control+F2 on a message nobody replied to: you hear "No replies".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.9: sounds for replies and reactions

- Two new sounds, **"Sound when someone replies to your message"** and **"Sound when someone reacts to your message"**, on the Sounds tab and in /sound (/sound reply, /sound reaction). A pack can have reply.wav and reaction.wav.
- Like the sounds 1.11 added, they play nothing different until you choose one or a pack has one: a reply to you plays the message sound, as before, and a reaction plays nothing.
- A channel set to "only mentions" with Control+F6 still plays them.

**Your checklist**

- [x] Control+comma, Sounds tab: in Events, "Sound when someone replies to your message" and "Sound when someone reacts to your message" are there, each playing as you move to it.
- [x] Choose the standard sound for both, OK. Have someone reply to your message, then react to it: you hear the reply sound, then the reaction sound.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.8: replies and reactions to you count as mentions

You asked for all four of the next ideas. They are built together, as one release, 3.11, each with its own checklist.

- **"Replies and reactions to my messages count as mentions"** on the Speech tab (Alt+R), off at first. A reply or reaction to a message of yours is then spoken in quiet mode, plays the mention sound, is listed by Control+M and goes in notifications.
- The program knows a message is yours by its ID, which comes with echo, so "Show your messages as the server sends them back" (Window tab, Alt+H) must be ticked too.
- 1154 automatic tests, 18 of them new (in test_message_actions.py), for all four versions.

**Your checklist**

- [x] Control+comma, Speech tab: "Replies and reactions to my messages count as mentions" (Alt+R) is there and off. Tick it; on the Window tab tick echo (Alt+H), replies (Alt+R) and reactions (Alt+A). OK.
- [x] Switch quiet mode on. On irc.ergo.chat, send a message, and have someone reply to it: you still hear the reply, and Control+M lists it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 9 December 2026, and every item passed.

## Added in 3.7: reacting to a message

- **"Show reactions to messages, and let me react to one"** on the Window tab (Alt+A), off at first.
- Someone reacting is said: "bob reacted 👍 to your message: hello". NVDA reads the emoji by its name.
- **Shift+F2, or /react**, offers a list: thumbs up, heart, laughing, party, surprised, sad, eyes, done and thank you, each name read first. **/react and a reaction**, such as /react 👍 or /react nice, sends it at once.
- A reaction is a +draft/react tag on a TAGMSG. Programs that do not know it show nothing.

**Your checklist**

- [x] Control+comma, Window tab: tick "Show reactions to messages" (Alt+A). OK.
- [x] On irc.ergo.chat, when someone says something, press Shift+F2: a list of reactions opens, read as "thumbs up", "heart" and so on. Choose one: you hear "Reacted" and the message.
- [x] Someone reacts to your message (from a second program, or ask someone): you hear who reacted, with what, to your message.
- [x] Untick the three new boxes, OK, and press F2: you hear that replies are off, and where to switch them on.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 8 December 2026, and every item passed.

## Added in 3.6: deleting a message

- **"Let me delete my messages, and say when someone deletes one"** on the Window tab (Alt+D), off at first. With it on, the program asks servers for message-redaction.
- **Control+Shift+Delete, or /deletemessage**, deletes your message: the one you are on in the message list, or your newest where you are typing. It asks first, Yes or No, saying that programs that do not know about deleting will still show it. **/deletemessage and a reason** gives one.
- Your own messages only have IDs when "Show your messages as the server sends them back" (echo, Alt+H) is ticked too, as the ID comes with the echo.
- When someone deletes a message, it is replaced in the list (and in every window) by "bob deleted this message", and you hear "bob deleted their message", or "bob deleted carol's message (reason: spam)" when an operator does it.
- If the server will not delete it, you hear why.

**Your checklist**

- [x] Control+comma, Window tab: tick "Let me delete my messages" (Alt+D) and "Show your messages as the server sends them back" (Alt+H). OK.
- [x] On irc.ergo.chat, type /caps: draft/message-redaction is in the list.
- [x] Send a message, then press Control+Shift+Delete: a window asks "Delete your message". Choose Yes: you hear "Asked the server to delete your message", then, when the server has done it, "You deleted your message", and your line in the message list now says "You deleted this message."
- [x] Press Control+Shift+Delete again, and choose No: nothing is deleted.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 8 December 2026, and every item passed.

## Added in 3.5: replying to a message

You asked for replies, typing notices, deleting and reactions. Typing notices were already there (hearing them is on the Speech tab, sharing yours on the Privacy tab), so 3.5 to 3.7 are the other three. They are built together, as one release, 3.7, but each has its own checklist.

- **Which message is which.** On servers that give messages IDs (IRCv3 message-tags), each message in the list now remembers its ID, who wrote it and where. You choose a message by being on it in the message list (Alt+M); from the typing box it is the newest one where you are typing. In the message list, the Applications key gives a menu of reply, react and delete, with their keys.
- **"Show which message a message replies to, and let me reply to one"** on the Window tab (Alt+R), off at first. A reply says whose message it answers: "bob, replying to carol: yes", "replying to you", or "replying to an earlier message" when that one is not known.
- **F2, or /reply**, says "Replying to bob's message: tea anyone?", and the next message you send is a reply to it. Only that one: after it, messages are ordinary again. **/reply off** stops, and **/reply and text** replies at once. Replying to a message somewhere else moves your typing there.
- A reply carries the +draft/reply tag. Programs that do not know it show an ordinary message.
- 1136 automatic tests, 34 of them new (test_message_actions.py), for all three versions.

**Your checklist**

- [x] Control+comma, Window tab: "Show which message a message replies to" (Alt+R) is there and off. Tick it, OK.
- [x] Connect to irc.ergo.chat and join a channel where someone talks (or have a second program there). When someone says something, press F2: you hear "Replying to" their name and message.
- [x] Type a reply and press Enter: you hear "You, replying to" their name, and your words. The next message you send is ordinary.
- [x] Alt+M, go to an older message, press the Applications key: the menu has "Reply to this message, F2". Choose it, type, Enter: it replies to that message.
- [x] Type /reply off after F2: you hear "No longer replying".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 8 December 2026, and every item passed.

## Added in 3.4: long and pasted messages as one message

Version 2.7 left IRCv3 multiline for later. Now:

- **"Send long and pasted messages as one message, on servers that offer it"** on the Window tab (Alt+M), off at first. On a server that offers draft/multiline, a long message goes out in one batch, its parts marked to join together, and pasted lines (or lines kept with Control+Enter) go out as one message of several lines. Programs that know multiline show one message; the server sends separate lines to the rest. A message too big for the server's limits, an action (/me), or a direct chat goes the old way.
- With it on, other people's messages of several lines arrive as one, and a new line in them is shown and spoken as " / ".
- Turning it on or off while connected asks the server straight away.
- 1102 automatic tests, 17 of them new (test_multiline.py, and one in test_paste_lines.py).

**Your checklist**

- [x] Control+comma, Window tab: "Send long and pasted messages as one message" (Alt+M) is there and off.
- [x] Tick it, OK, and connect to irc.ergo.chat (it offers multiline). Type /caps: draft/multiline is in the list.
- [x] Join a channel there and paste two lines (with "Ask before sending several pasted lines" ticked, choose Send): you hear one message, "You: first / second".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 8 December 2026, and every item passed.

## Added in 3.3: three more safety choices

You asked for suggestions on libraries and security, and chose three. The libraries needed no change: wxPython 4.3.2 and prismatoid 0.18.4 are the newest, and Python 3.15.2's OpenSSL is 3.5.9.

- **"Lock each server's commands sent after connecting, and channel passwords"** on the Privacy tab (Alt+O), off at first. Windows locks the commands, and the channels if one has a password, as it already does server passwords. The channel names stay readable. If they cannot be unlocked (another computer or Windows account), the commands are dropped, the channels are joined without passwords, and you are told. A backup leaves them out.
- **/servercertificate** says the whole fingerprint of the server's certificate (SHA-256) and whether an authority vouches for it, to check with its owner. In /help and Control+K.
- **Checksums:** the build writes SimpleIRC-3.3-checksums.txt, with the SHA-256 of the zip and the installer, as PowerShell's Get-FileHash says it. It goes on each GitHub release. The guide's "CHECKING WHAT YOU DOWNLOADED" says how to check.
- 1085 automatic tests, 11 of them new (test_lock_more.py).

**Your checklist**

- [x] Control+comma, Privacy tab: "Lock each server's commands sent after connecting, and channel passwords" (Alt+O) is there and off.
- [x] Tick it, press OK, close the program and start it again: your channels are joined and your commands sent after connecting still run.
- [x] While connected to Libera, type /servercertificate: it says the fingerprint, and that an authority vouches for it.
- [x] Control+K, type "certificate": "Say the fingerprint of the server's certificate" is listed.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 8 December 2026, and every item passed.

## Added in 3.2: two safety choices for each server

You asked for IRC libraries with good security and privacy features. None was worth adding: this program already does what they do (secure connections only, checked certificates, signing in with a password or certificate, proxies and Tor, privacy choices), and the encryption add-ons are not standards other people's programs share. Two features were built in instead, with only Python's own tools. STS was left out, as it only upgrades unprotected connections, which this program never makes.

- **Sign in without sending my password** (Alt+H in a server's window), off at first: SCRAM-SHA-512 or SCRAM-SHA-256, where the server offers it (new network\scram.py). The program and the server each prove they know your password, and it is never sent. If the server cannot prove it, or asks for an unsafe number of rounds, signing in stops with nothing sent. If the server does not offer SCRAM, or it fails for your account, PLAIN is used as before, and you are told. It comes after a certificate and before PLAIN. Checked against RFC 7677's own example.
- **Accept this server's own certificate** (Alt+A in a server's window), off at first: a certificate nobody vouches for (self-made, or from an unknown issuer) is let through on a second try, and its fingerprint remembered (new network\known_certificates.py, known_certificates.txt in the settings folder). After that, a different certificate is refused, with a warning that someone may be pretending to be the server. Other problems, such as a certificate for another name, expired or withdrawn, are still refused. Certificates an authority vouches for are checked as always.
- **/forgetcertificate** forgets the remembered certificate, for when the server's owner changed it. In /help and Control+K. Not allowed in lines sent after connecting.
- The security test that no connection skips checking now allows only that second try, only with the setting, and only after the checked way failed.
- Version 3.2 in the window title, the version answer, and the release.
- 1074 automatic tests, 22 of them new (test_scram.py, test_known_certificates.py).

**Your checklist**

- [x] Edit your Libera server: "Sign in without sending my password" (Alt+H) and "Accept this server's own certificate" (Alt+A) are there, and both off.
- [x] Tick Alt+H, OK, and connect (or /reconnect): it says "Signed in as ..., without sending your password." If it says it sent it the usual way instead, tell me what it said.
- [x] Type /forgetcertificate: it says Libera does not accept its own certificate, so nothing is remembered.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 8 December 2026, and every item passed.

## Added in 3.1: the update check asks GitHub

- **The update check has an address:** the program is now on GitHub (liseo21/SympleIrc), so app_info.py points the update check at latest-version.txt on the newest GitHub release, and says the release page as the place to get it. So "Tell me when a new version is out" (Privacy tab, Alt+N) now shows. It is still off at first, asks once a day, and never downloads or runs anything. /update asks straight away.
- **build_exe.py** now also writes dist\latest-version.txt, holding just the version number. It goes on each GitHub release with the installer and zip; GitHub's "latest" address then always hands out the newest one.
- Only https is ever asked, the answer may be at most 200 bytes, and nothing about you is sent beyond the program's name and version, as before.
- **Until a release carries latest-version.txt**, /update says it could not check (GitHub answers "not found"). The 3.0 release on GitHub does not have it; the 3.1 release will.
- **Tests never ask the internet:** tests/support.py gives every window's update check a pretend answer, there and then. Without it, tests that press every menu item ran /update for real, and its late answer reached windows already closed.
- Version 3.1 in the window title, the version answer, and the release.
- 1052 automatic tests, 2 of them new (test_update_check.py).

**Your checklist**

- [x] Control+comma (settings), Privacy tab: "Tell me when a new version is out" is there, Alt+N reaches it, and it is off.
- [x] Type /update: it says it is checking. Until the 3.1 release is on GitHub with latest-version.txt, it then says it could not check (not found); after that, that you have the newest version.
- [x] The user guide's Privacy line says the same.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 7 December 2026, and every item passed.

## Added in 3.0: a complete simple IRC client

- **A tutorial first:** USER-GUIDE.txt now starts with part one, four short lessons to read in order: "Your first five minutes", "Talking to someone privately", "Finding channels" and "Making it quieter". Part two is everything that was there before, to look things up. The first lesson says what to do about the Windows warning for an installer that is not signed.
- **A fresh review** of all the code by a separate reviewer, for safety and mistakes, as before release 1.0. It found no way for a server, another person, a sound pack, a script, a direct chat or a backup to write files where they do not belong or run programs. It found nine smaller problems, all fixed:
  1. **Restoring a backup and passwords:** a server keeps the password saved now only if it has the same id, address and account. Before, the id alone was enough, so an old backup could give a new password to an old address. A password inside a backup is never used.
  2. **Restoring a backup and scripts:** which scripts may send raw lines is never restored, so each asks again. The restore question says how many scripts the backup has, and to restore only a backup you trust.
  3. **Floods:** a direct chat takes at most 20 lines a second, and says once that lines are coming too fast. If the window falls 2000 lines behind, as when a server floods it, lines are read more slowly instead of piling up.
  4. **Mode letters:** the program now uses the server's own list of which channel modes take a value (CHANMODES). On Libera, "+qo mask alice" now marks alice as an operator, and a channel with a forward (+f) shows its limit and key right in Control+R.
  5. **The topic in Control+R:** a topic is only sent if you changed more than spaces, and never when you cannot change it.
  6. **Sounds:** playing a sound no longer lists the sounds folder or tries to unpack zips each time. A zip that cannot be unpacked is not tried again until it changes.
  7. **Restoring while scripts run:** scripts stop before the backup's files are written, so their variables cannot be written over the backup's.
  8. **Lists others can make grow:** at most 200 private conversations (a flood of new names closes the oldest, never the one you talk in), and limits on who-is replies and away messages.
  9. **REGAIN** only sends your password to NickServ once the server has signed you in, so it cannot go to someone who took the name NickServ on a network without services. The setting's label says so.
  - Also: received files can no longer be called CONIN$, CONOUT$, COM¹ to COM³ or LPT¹ to LPT³, which Windows keeps for itself.
- **Signing:** not done, as there is no certificate. The program works the same; Windows warns about the installer, and the guide says what to choose.
- **The update check:** still off in this copy, as there is no web address for it to ask.
- Version 3.0 in the window title, the version answer, and the release.
- 1050 automatic tests, 21 of them new (test_review_fixes.py, and in test_nick_choices.py and test_dcc.py).

**Your checklist**

- [x] On a computer that has never had the program (or a new Windows account, with the old SimpleIRC folder in AppData moved away), install SimpleIRC-3.0-setup.exe, following only part one of the new user guide.
- [x] "Your first five minutes": nickname, network, channel, hello, Control+1, F1 and Control+K all do what the guide says.
- [x] "Talking to someone privately", "Finding channels" and "Making it quieter": each step does what the guide says.
- [x] Anything in the lessons that was unclear, or said differently from what you heard, tell me.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.12: reading colours and formatting (Control+B and Control+G)

- **Reading, off at first:** "Say formatting in messages, such as [bold: important], instead of leaving it out" (Speech tab, Alt+F). Bold, italic, underlined, struck out, fixed width, reversed and the 16 IRC colours by name are said in square brackets around the words they cover, such as "[red on yellow: warning]". Off, everything is as before. Hidden characters are still taken out either way. Chat logs, links and mentions still use the plain words.
- **Writing:** in the typing box, **Control+B**, or **/bold**, starts or ends bold, and you hear "Bold on" or "Bold off". **Control+G**, or **/colour**, opens a list of the 16 colours, with "End the colour" first; **/colour red** and **/colour off** skip the list. You hear which colour starts. Other people see it; your own message as it comes back is read the way you chose.
- Help (F1) and Control+K both have them.
- Version 2.12 in the window title, the version answer, and the release.
- 1029 automatic tests, 8 of them new. The window tests now answer list windows too, so one can never wait for a key.

**Your checklist**

- [x] In a channel, Control+B: "Bold on". Type a word, Control+B: "Bold off". Type more, Enter. Someone with HexChat (or another IRC program) sees the word bold.
- [x] Control+G: a list of colours. Choose red, type a word, Enter: they see it red.
- [x] Tick "Say formatting in messages" (Speech tab, Alt+F). When someone sends bold or colour, you hear it in square brackets.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, by ear: the colours and bold were heard read back with "Say formatting in messages" ticked. Every item passed.

## Added in 2.11: other screen readers, and braille

- **Speak with** (Speech tab, Alt+H): **automatic** (as before, and at first), **NVDA**, **JAWS**, **Narrator**, **ZoomText**, **System Access**, or **a Windows voice** (the newer OneCore ones, or the older SAPI ones). The plan named fewer; the speech library knows these, so all are offered. Narrator is reached through Windows' own notifications (the library's UIA), which is how the library speaks with it.
- **With a Windows voice:** the **voice** (Alt+V) and its **speed** from 0 to 100, 50 being its own (Alt+D). A voice this computer does not have stays chosen, so a backup restored elsewhere keeps it. A screen reader keeps its own voice and speed. **Try this voice** (Alt+E) says a sentence with what you chose, without changing anything.
- If the chosen one cannot be used (JAWS is not running, say), you are told, and the automatic choice speaks instead. The change takes effect as you press OK.
- **Braille**, off at first (the plan had it on; off keeps things as they were): **"Also show what is said on the braille display, where the screen reader can"** (Alt+B). What the program says, new messages and the review keys too, then goes through the screen reader's output, which speaks it and shows it in braille.
- Help (F1) and Control+K need nothing new: these are settings, not commands.
- Version 2.11 in the window title, the version answer, and the release.
- 1021 automatic tests, 12 of them new, with a pretend speech library, so nothing in them really speaks.

**Your checklist** (JAWS needs someone who has it)

- [x] Speech tab, Speak with (Alt+H): choose a Windows voice (the newer ones). Choose a voice (Alt+V), set the speed to 70 (Alt+D), and press Try this voice (Alt+E): you hear it.
- [x] Press OK: you hear "Speaking with OneCore", and new messages come in that voice.
- [x] Choose JAWS while JAWS is not running, OK: you hear that it could not be used, and NVDA carries on.
- [x] Back to Automatic, OK. If you have a braille display, tick "Also show what is said on the braille display" (Alt+B): new messages appear on it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item you could test passed. You confirmed braille on 8 December 2026.

## Added in 2.10: take your settings with you

- **Back up:** on the Servers tab of settings, **"Back up my settings..."** (Alt+B), or **/backup** [file], makes one zip of your settings, sounds, scripts, script variables and spelling words. If you have chat logs, it asks whether to put them in too. Saved passwords are left out, as they are locked to your Windows account, and the backup's about.txt and the spoken answer say so. It backs up the settings as last saved, not unsaved changes in the window.
- **Restore:** **"Restore settings from a backup..."** (Alt+R), or **/restore** [file], asks which backup, checks it, then asks before putting it back. The settings window closes without saving first. The backup's settings are used at once: servers, keys, scripts reloaded, spelling words read again. A server in both keeps the password saved now. Files the backup does not have are left alone. Only the files a backup can hold are taken from it, never outside your SimpleIRC folder.
- A file named after /backup or /restore without a folder is in your Documents folder.
- **Portable mode:** an empty **portable.txt** beside SimpleIRC.exe keeps everything in a **SimpleIRC-data** folder beside it. Only the built program looks for it, and the installer never makes one, so nothing changes unless you add the file.
- Help (F1) and Control+K both have it.
- Version 2.10 in the window title, the version answer, and the release. The update check compares versions as numbers, so 2.10 is newer than 2.9.
- 1009 automatic tests, 10 of them new.

**Your checklist**

- [x] Control+comma, Servers tab, "Back up my settings..." (Alt+B): save the backup. You hear how many files, and that passwords are not in it.
- [x] Change a setting, such as Speak your own messages (Speech tab), and press OK.
- [x] Type /restore and choose the backup: it asks first. Yes: you hear "Restored", and the setting is back as it was.
- [x] Control+comma, Servers tab, "Restore settings from a backup..." (Alt+R): the settings window closes and it asks which backup.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.9: bouncers (ZNC and soju)

- **New setting, off at first:** "Bouncers (ZNC, soju): play back saved messages quietly, and offer soju's networks" (Window tab, Alt+U). Everything below waits for it, so nothing changes for anyone not using a bouncer.
- **Played-back messages** are shown as history, not spoken one by one, then said as one line: "112 messages played back in #python." F9 and the review keys read them. This covers ZNC's IRCv3 playback batch and older ZNC's "Buffer Playback..." lines, which are no longer shown themselves.
- **ZNC's *status** (and its other *modules) answer as server messages, "*status: ...", not as a private conversation. Only from ZNC's own address, so someone calling themselves *status cannot pretend.
- **soju's network list** (IRCv3 soju.im/bouncer-networks): **/bouncer** lists the networks; **/bouncer add name** adds one as a server of its own, through the same bouncer, saved and connected. The plan had them appear by themselves; adding each yourself keeps your server list yours. A new box in the server window, "Bouncer network" (Alt+U), holds which network a server binds to (BOUNCER BIND). Ticking the setting takes effect at the next connect.
- **Fixed:** shortcut keys let go of their ids, so after many windows had been opened, wx could give the same id to something else and a key would stop working. They are kept now, and the log reader's Control+F too. Found because the automatic tests began to trip on it.
- Help (F1) and Control+K both have it.
- Version 2.9 in the window title, the version answer, and the release.
- 999 automatic tests, 13 of them new. Tested against a pretend ZNC and soju.

**Your checklist** (needs a bouncer)

- [x] Tick Bouncers in settings (Window tab, Alt+U) and connect to your ZNC or soju. Instead of hearing every missed message, you hear "N messages played back in" each channel. F9 reads them.
- [x] On ZNC, type /msg *status help: the answers are said as server messages, not a new conversation.
- [x] On soju, type /bouncer: you hear its networks. /bouncer add and one's name: it is added as a server and connects.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.8: tools for channel operators (Control+R)

- **Control+R, or /channelsettings** (optionally with a channel), asks the server for the channel's modes and its lists, then opens a window: **the topic**, in a box you can change if you are allowed to; **the modes** as tick boxes: invite only (Alt+I), moderated (Alt+M), no messages from outside (Alt+N), only operators change the topic (Alt+P), secret (Alt+S); **a key** (Alt+K) and **a limit on how many people** (Alt+H); and **the bans** (Alt+B), **the exceptions** (Alt+E) and **the invite list** (Alt+L), each with a Remove button. Nothing is sent until OK, and then each change goes as the MODE or TOPIC line /mode or /topic would send; the server's answer is said like any mode change. If you are not an operator there, the title says so and everything is only shown. A list the server keeps from you says so, and lists the server does not have are left out.
- **The people list's menu** gains **Kick with a reason...** (Alt+N; asks the reason) and **Ban from the channel...** (Alt+B; asks first). The existing Make operator, Give voice and Kick choices are unchanged, so Kick still does not ask.
- **/ban name** bans someone by nickname (name!*@*); a full mask such as *!*@example.com is used as it is.
- **New setting, off at first** (Window tab, Alt+O): show the menu's operator choices only in channels where you are an operator. The plan had them only for operators always; off keeps the menu as it was.
- Ban lists and the like, asked for with /mode +b, are now shown in the messages instead of nothing.
- Help (F1) and Control+K both have it.
- Version 2.8 in the window title, the version answer, and the release.
- 986 automatic tests, 15 of them new.

**Your checklist**

- [x] On Libera, join a channel of your own (/join #apple-test-yourname makes one, and you are its operator). Control+R: a window "Settings for" the channel opens on the topic.
- [x] Tick Moderated (Alt+M), press OK: you hear the mode change, "+m".
- [x] Control+R again: Moderated is ticked. Untick it, change the topic, OK: you hear both changes.
- [x] /ban nobody123, then Control+R: the ban is in the Bans list (Alt+B). Remove ban (Alt+R), OK: the ban goes.
- [x] In someone else's channel where you are not an operator, Control+R: the title says the settings are only shown.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.7: sending safely: long messages and pasted lines

- **Long messages** were already split at a space before the server's limit. New: tick **"Say how many parts a long message of yours was sent in"** (Speech tab, Alt+P) and NVDA says "Sent in 3 parts." Off at first.
- **Pasting several lines:** tick **"Ask before sending several pasted lines"** (Window tab, Alt+K). Pasting two or more lines then asks "Send 12 lines to #python?", with the lines in a list, and Send (Alt+S), Send as one line (Alt+O) and Cancel. Off at first, so pasting puts in only the first line, as before. Pasted lines are always messages, never commands, at most 100, and go out at the flood-safe pace send_pacer.py already keeps.
- **Control+Enter, or /addline,** keeps the line you typed and empties the box: "Line 1 kept." Enter sends the kept lines and what you typed, one message each; Escape throws them away. It is a new key, so it needs no setting.
- The plan's IRCv3 multiline (several lines as one message on servers that offer it) is left for later: the lines always go as separate messages.
- Help (F1) and Control+K both have it.
- Version 2.7 in the window title, the version answer, and the release.
- 971 automatic tests, 14 of them new.

**Your checklist**

- [x] In settings, Speech tab, tick "Say how many parts" (Alt+P). Type a very long message in a channel: you hear "Sent in 2 parts" (or more).
- [x] In settings, Window tab, tick "Ask before sending several pasted lines" (Alt+K). Copy three lines from Notepad and paste into the typing box: you hear "Send 3 lines to" the channel. Arrow through the lines, then Alt+S: three messages go out.
- [x] Paste again and choose Send as one line (Alt+O): one message. Paste again and press Escape: nothing is sent.
- [x] Type a line, Control+Enter: "Line 1 kept." Type another and press Enter: both are sent. Try again and press Escape instead: "1 kept line thrown away."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.6: busy channels made calm (Control+E)

- **Control+E, or /channelnoise next,** goes through three choices for the channel you are in, and says each: **all** (everyone joining, leaving and changing nickname, as before); **recent** (only people who talked there in the last 10 minutes); **none**. /channelnoise all, recent or none chooses one; /channelnoise on its own says which it is. Each channel keeps its own choice, saved like /speak's.
- **Hidden lines are still in the review buffer** (Control+Up and Down), but not in the messages, and not spoken or sounded. A quit or nickname change, which belongs to no one channel, is hidden only if every channel you share with them hides it.
- **Netsplits:** in a channel not on "all", everyone leaving at once because two servers lost touch becomes one line, "Netsplit: 43 people left, as irc.one.net and irc.two.net lost touch", said once the leaving stops, and their coming back another, "Netsplit over: 40 people came back." On "all" nothing changes, so the plan's "whatever the choice" became "on recent or none", to keep the old way the default.
- Joins and leaves were never written to the chat logs, and still are not.
- Help (F1) and Control+K both have it.
- Version 2.6 in the window title, the version answer, and the release.
- 957 automatic tests, 16 of them new.

**Your checklist**

- [x] In a busy channel on Libera, Control+E: you hear "only people who talked there in the last 10 minutes". The joins and leaves of quiet people stop.
- [x] Control+E again: none. Control+E again: all, and they come back.
- [x] With none, Control+Up: the hidden joins are there in the review buffer.
- [x] Type /channelnoise on its own: it says which choice the channel has.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.5: what you missed (Control+M)

- **Control+M, or /missed,** opens "What you missed": every mention and private message since the program started (the newest 500), newest first, each read as "bob in #python, 3 minutes ago: Apple, are you there?" or "carol, privately, just now: hi". The list's label says how many of each.
- **Enter (or Alt+G) goes there:** that server and that channel or conversation, then to that line in the messages, which is read. If the line has gone from the messages since, it says so.
- **Alt+C clears the list.** Escape closes it.
- **In the File menu too:** What you missed (Control+M).
- **Coming back:** a new setting on the Away tab, off at first, "When I am marked back, say how many mentions and private messages I missed". With it on, when auto-away or /away marks you back, NVDA says "While you were away: 3 mentions and 2 private messages. Control M to read them." Each server counts its own time away.
- Help (F1) and Control+K both have it.
- Version 2.5 in the window title, the version answer, and the release.
- 941 automatic tests, 11 of them new.

**Your checklist**

- [x] Have someone mention you and send you a private message. Control+M: both are there, newest first, with who, where and how long ago.
- [x] Arrow to the mention, Enter: you are in that channel, on that line in the messages.
- [x] Tick the Away tab setting. /away, have someone mention you, /away again: you hear "While you were away: 1 mention. Control M to read them."
- [x] Control+M, Alt+C: the list says nothing is missed.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.4: who someone is (Control+I)

- **Control+I, or /info name,** asks the server who someone is, and opens a small window, "Who is bob", once it answers. Its list (Alt+A) has one fact a line: nickname, real name, the account they are signed in with, the channels you share, the other channels they are in, how long they have been idle, whether they are away and why, whether their connection is secure, and then whether they are a server operator, their address and their server. A fact the server does not give is said as "not that the server says", rather than left out.
- **Buttons:** Talk privately (Alt+T), Ask their client (Alt+C, CTCP version), Add as a friend (Alt+F), Ignore (Alt+I), and Close (Alt+O, or Escape). Each does what it says once the window has closed, on that person's server.
- **On a name in the people list,** Control+I is about that person straight away. It is also in the list's menu (Applications key): "Show who they are in a window".
- **Anywhere else,** Control+I asks "Type their nickname" in a small box, so whatever you were typing stays in the typing box.
- **/whois and Control+Shift+W answer in the messages, as before,** unless you tick the new setting on the Window tab, off at first: "Answer /whois and Control+Shift+W in the who-is window" (Alt+W).
- Help (F1) and Control+K both have it.
- Version 2.4 in the window title, the version answer, and the release.
- 930 automatic tests, 14 of them new.

**Your checklist**

- [x] With the people list on, go to it in a busy channel, arrow to someone, Control+I: the window opens on "Nickname: ...". Arrow through the facts, then Alt+T: you are talking privately with them.
- [x] In the typing box, type a few words, then Control+I: a box asks their nickname. Type one, Enter: the window opens, and Escape leaves your words in the typing box.
- [x] Control+Shift+W and a name, Enter: the answer is in the messages as before. Tick the setting on the Window tab, and do it again: now it is the window.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.3: when your nickname is taken, and commands on connect

Everything new is in the server window (Settings, Servers tab, Edit server), and nothing changes until you fill it in.

- **Second-choice nicknames** (Alt+I), such as "Apple_, Apple2": if your nickname is in use when connecting, they are tried one after another, each said as "That nickname is taken. Trying Apple2." After them, it adds _ as before. Up to 5.
- **Ask NickServ for your nickname back** (Alt+R), a checkbox, off at first. With it on and a password saved, connecting as a second choice sends REGAIN to NickServ, and says "Someone has your nickname Apple, so you are Apple_ for now. Asked NickServ to give it back." The password is never shown.
- **Channel passwords:** the channels box takes "#secret password". /join #secret password joins it now, joins it again with the password after a drop, and once you are in asks "Remember the password for #secret on Libera?" (No is chosen at first). Yes adds it to the server's channels. Channel passwords are kept as written in the settings, not locked like your sign-in password.
- **Commands to send after connecting** (Alt+O), one per line, such as /msg ChanServ invite #private. They are sent in order once you are signed in, before your channels are joined. Only commands for the server are run (such as /msg, /mode, /join, /raw); /reconnect and /dcc are not, and a line that is not one is said as "Not sent after connecting". They come only from your settings.
- Help (F1) and the /join usage message mention channel passwords.
- **A change in how the channels box is read:** channels are separated by commas, and a word after a channel's name is now its password. Your saved channels were always written with commas, so they read the same; only typing "linux python" without a comma now means #linux with the password python.
- Version 2.3 in the window title, the version answer, and the release.
- 916 automatic tests, 18 of them new.

**Your checklist**

- [x] Edit your server: Alt+I, type a second-choice nickname, OK. Connect twice to the same network (two servers with the same address and nickname): the second says "That nickname is taken. Trying" your second choice.
- [x] In the server window, Alt+O, type /msg NickServ help, OK, then /reconnect: NickServ's help arrives before your channels are joined.
- [x] /join a channel with a password (or /join #anything pw on a channel you make with one): after joining, you are asked whether to remember it; Yes, then look at the server's channels box.
- [x] Tab through the server window: every new box and checkbox is read with its label.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.2: choosing a network, and a friendlier first start

- **The first start** asks your nickname as before, then offers a list of networks, each read with a few words about it, such as "OFTC: the network of Debian, Tor and other free software". Libera.Chat is chosen to start with. Then it offers that network's own channel, such as #oftc, to start in: Enter takes it, or clear the box for none. Escape on the list keeps Libera.Chat, in no channel, as before.
- **Six networks:** Libera.Chat, OFTC, Rizon, DALnet, EsperNet and hackint. The plan also named EFnet, IRCnet, Undernet and QuakeNet, but I tried them all today, and those four cannot be reached with a checked secure connection (their certificates do not match their address, or they have no secure port). The program only connects that way, so they are left out. The list is one small file, settings\networks.py, easy to update.
- **Settings, Servers tab: Add from the list of networks (Alt+W).** Choose one, and the server window opens with its address, port 6697, your nickname and its channel filled in, for you to check and press OK.
- **/register, or File, Register your nickname,** while connected: a window explains what registering is, then asks for your email address and a password, typed twice. They are sent to NickServ as REGISTER, never shown in the messages, and the password is saved with the server, locked as any saved password is, so you are signed in by yourself from the next time you connect. If you changed nickname since connecting, the one you registered becomes the login name. The plan said a button on the server's window; it is in the File menu instead, as registering needs the connection, which the server's window does not have.
- Help (F1) and Control+K both have /register.
- Version 2.2 in the window title, the version answer, and the release.
- 898 automatic tests, 18 of them new.

**Your checklist**

- [x] A fresh start with no settings (I make a throwaway one for you): your nickname, then choose OFTC, Enter on #oftc: you are connected to OFTC, in #oftc.
- [x] Control+comma, Servers tab, Alt+W: the list of networks. Choose Rizon: the server window has irc.rizon.net and #rizon. Escape to leave it.
- [x] Type /register while connected: NVDA reads the explanation; Tab goes to the email address. Escape closes it without sending anything.
- [x] Alt+F for the File menu: "Register your nickname" is there.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.1: find any action by name (Control+K)

The first version of the plan to 3.0. The program has about 70 keys and 50 commands, and now none of them need remembering.

- **Control+K, or /actions,** opens "Find an action": a search box (Alt+S), then the list of every action (Alt+A), 111 of them. Each is read as "Make the sound pack louder, Control+F8 (/soundvolume up)": what it does, its key if it has one, and the command to type.
- **Typing narrows the list** to actions with every word you type, in what they do, their key or their command, so "louder", "control+k" and "/join" all work. The list's label says how many match.
- **Enter does the chosen one,** from the search box or the list: the first match, until you arrow to another. Alt+D does it too, and Escape closes the window. An action that needs more, such as "Join a channel", is put in the typing box for you to finish, the same as its key.
- **Your own keys show:** a key you gave a command with /bind is read with that action, or as "Your key" if it is something not in the list. A key you took away is not said. The repeat keys and the separate windows keys are only said when they are switched on.
- **/actions and words** opens it already searched, such as /actions sound.
- **In the File menu** too: Find an action (Control+K).
- F1's help mentions Control+K near the start and at the end.
- Version 2.1 in the window title, the version answer, and the release.
- 880 automatic tests, 16 of them new. One checks that every command and every key the program comes with has an action in the list, so a new one can never be left out.

**Your checklist**

- [x] Control+K: NVDA says "Find an action" and the search box. Type "louder": the list says 1 match. Enter: the sound pack gets louder.
- [x] Control+K, type "join", Down, arrow through the join actions, Enter on "Join a channel": the typing box has /join in it.
- [x] Control+K, type "control+f": you hear which actions use Control+F keys.
- [x] Alt+F for the File menu: "Find an action" is the first item.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 2.0: an installer, and a safe update check

- **SimpleIRC-2.0-setup.exe,** made with Inno Setup, which reads well with NVDA. It first asks whether to install for everyone (Program Files; Windows asks you to allow it) or only for you (no question from Windows). Then where to install, whether to put a shortcut on the desktop (unticked at first), and at the end whether to start the program.
- **The Start menu** gets Simple IRC Client and Simple IRC Client user guide.
- **Installed apps in Windows settings** lists Simple IRC Client 2.0 to uninstall. Uninstalling asks "Also remove your settings, sounds, scripts and chat logs?", and the answer at first is No. Installing a newer version over it replaces the program and keeps everything.
- **The zip is still made,** for running without installing.
- **The update check is built, but not offered yet,** as there is nowhere for it to ask. Once a web address that holds just the latest version number (such as 2.1) is put in app_info.py, the Privacy tab gets "Tell me when a new version is out" (Alt+N), off at first. Then it asks once a day, and says a new version once; /update asks now. It only asks an https address, reads at most 200 bytes, and never downloads or runs anything. Until then, /update says there is no address.
- **Not signed,** so Windows SmartScreen may say "Windows protected your PC" the first time; More info, then Run anyway. Signing needs a certificate in your name.
- Version 2.0 in the window title, the version answer, and the release (dist\SimpleIRC-2.0, its zip, and SimpleIRC-2.0-setup.exe).
- 864 automatic tests, 17 of them new.

**Your checklist**

- [x] Run dist\SimpleIRC-2.0-setup.exe. Choose for everyone or only you, and tick the desktop shortcut. NVDA reads each page.
- [x] Start menu, Simple IRC Client: it starts, with your settings as they were.
- [x] Start menu, Simple IRC Client user guide: it opens in Notepad.
- [x] Installed apps, Simple IRC Client, Uninstall: it asks about your settings, with No first. Choose No: the program, its Start menu entries and the desktop shortcut are gone, and your settings are still there for the zip copy.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.11: sound packs, second version

You chose five of my suggestions: more sounds, hearing them before choosing, a volume for each pack, sounds for each channel, and packs as zip files.

- **Five new sounds:** your own message (sent.wav), a notice (notice.wav), an invite (invite.wav), being kicked (kicked.wav) and a file or direct chat offered to you (dcc.wav). The program makes a tone for each, and a pack can have its own.
- **Nothing sounds different until you want it to.** Each new sound plays what played for it before: a notice the message sound, an invite and an offer the private message sound, being kicked the disconnect sound, and your own message nothing. Once your pack has the file, or you choose one (`/sound notice standard`, or the Sounds tab), it plays its own. `/sound notice` says which. In /sound, own, kick and offer work as names too.
- **The Sounds tab lists every sound** (Alt+E), each read as "Join sound: same as the sound pack", and plays it as you move to it, even with sounds switched off, so you can hear a pack before choosing it. Alt+P chooses what the one you are on plays, and it plays again. Choosing a pack (Alt+C) plays one of its sounds.
- **A volume for each pack,** from 10 to 200 percent: Pack volume on the Sounds tab (Alt+V), or Control+F7 quieter and Control+F8 louder (/soundvolume down and up) for the pack in use, 10 percent at a time. /soundvolume 60 sets it. A quieter or louder copy of each sound is made once and kept in the sounds folder's .volume folder. Each pack keeps its own; louder than 100 can crackle.
- **Sounds for each channel:** Control+F6, or /channelsound next, goes through every sound, quieter (half the volume), only mentions (the mention and private message sounds), and none, for the channel or conversation you are in. /channelsound on its own says which. /speak off still silences a channel's sounds too.
- **Packs as zip files:** put Birds.zip in the sounds folder and the next time the packs are looked at (F6, /soundpack, or settings) it becomes the Birds pack, and is said. Only its WAV files are taken, each straight into the pack's folder whatever folders the zip has, so nothing is written anywhere else; at most 100 sounds, 5 megabytes each and 50 in all. A pack that is already there is never changed. The zip is left where it is.
- Version 1.11 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.11).
- 847 automatic tests, 23 of them new.

**Your checklist**

- [x] Settings, Sounds tab, Alt+E: moving down the list plays each sound. Alt+P on "Your own message sound", choose Standard: it plays, and you hear it when you send a message.
- [x] Control+F7 a few times: NVDA says the volume, and the sound is quieter. Control+F8 brings it back.
- [x] In a busy channel, Control+F6: "Sounds in #channel play at half the volume." Again: only mentions. Again: none. Again: every sound.
- [x] Zip a folder with a join.wav in it, put the zip in the sounds folder (/soundsfolder), then F6: NVDA says it was unpacked, and the pack is there.
- [x] A notice from NickServ still plays the message sound.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.10: spelling in the typing box

Misspelt words are not underlined, as that helps nobody using NVDA. Instead you ask.

- **A new checkbox on the Speech tab:** "Check spelling of what I type (Control+D in the window)", Alt+C there. Off at first.
- **Control+D, or /spell,** says the misspelt words in the typing box, such as "2 misspelt words: teh, mesage. Control D again for suggestions." It is only said, never added to the messages.
- **Control+D again,** with nothing changed, opens a small list of spellings for the word the cursor is in (or just after), or the first misspelt word if it is in none. Enter (or Alt+U) puts the chosen one in, with the cursor just after it, and says what is still misspelt, so Control+D goes straight on to the next. Escape leaves the word as it is.
- **Alt+A in that list adds the word to your own words,** kept in spelling_words.txt beside your settings, so it never counts again.
- **Never misspelt:** nicknames of everyone in the channel you are in, your conversations and you; channel names; web and email addresses; and the command at the start, such as /msg.
- **/spell some text** says the misspelt words in that text.
- It uses the spell checker built into Windows, in your Windows language (here, Australian English), so nothing new is installed. If Windows has none, Control+D says so. If spell checking is off, Control+D says where to switch it on.
- Version 1.10 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.10).
- 824 automatic tests, 25 of them new; one uses the real Windows spell checker.

**Your checklist**

- [x] Settings, Speech tab: "Check spelling of what I type" is unticked. Tick it (Alt+C), then OK.
- [x] Type "I see teh mesage" and press Control+D: NVDA says the two misspelt words.
- [x] Control+D again: a list of spellings for "mesage" (the cursor is after it). Enter on "message" puts it in, and NVDA says teh is still misspelt.
- [x] Control+D again: "the" replaces "teh".
- [x] Type a channel nickname and a web address: Control+D does not count them. Alt+A in the list on a made-up word: it is never misspelt again, even after restarting.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.9: reading the chat logs in the program

Your chat logs no longer need another program to read.

- **Control+O, or /readlog,** opens the Logs window: every log, newest first, each read as "#python on Libera, yesterday, Saturday 5 December 2026".
- **Enter (or Alt+O) opens one** in a read-only text box, which NVDA reads line by line like any document. Escape, or Alt+L, closes it and goes back to the list.
- **Control+F (or Alt+S) searches every log** for words, in any case; a line must have all of them. The results say where and when, and the line: Enter on one opens that day with the cursor on that line. Up to 500 results are listed.
- **/readlog #python** lists only that channel's logs, and /readlog bob your private conversations with bob.
- Only files inside the logs folder are ever opened. Listing reads only the file names, so a year of logs opens at once, and one log is read up to 4 megabytes.
- /logs still opens the folder. If you have no logs yet, Control+O says where to switch them on (Privacy tab).
- Version 1.9 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.9).
- 799 automatic tests, 16 of them new.

**Your checklist**

- [x] With chat logs on, Control+O lists your logs, newest first, and each line says the channel, server and day.
- [x] Enter on yesterday's log for a channel opens it; NVDA reads it line by line with the arrow keys. Escape goes back to the list.
- [x] Control+F, type a word you said: the results list where; Enter on one opens that day on that line.
- [x] /readlog and a channel's name lists only that channel's logs.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.8: going away by yourself (auto-away)

You no longer have to remember /away.

- **A new Away tab in settings** (between Friends and Scripts): "Mark me away after this many minutes without using the computer" (Alt+A), 0 for never, which it is at first; and "Away message" (Alt+M), blank for "Away from the computer".
- **Any key or mouse use, in any program, counts** as using the computer (Windows keeps track of it), not just this one.
- **Once that many minutes pass,** every connected server is sent the same AWAY line /away sends, with your message. A server that reconnects while you are away is marked again.
- **As soon as you use the computer,** you are marked back, within a few seconds.
- **Neither is spoken**: "Marked away, as you have not used the computer for 10 minutes" and "Marked back, as you are using the computer again" are only shown in the messages.
- **/away still works by hand,** and auto-away never undoes it: a server you marked away yourself is left alone until /away on its own.
- Version 1.8 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.8).
- 783 automatic tests, 11 of them new.

**Your checklist**

- [x] Settings, Away tab: the minutes say 0. Set 1, and a message, then OK.
- [x] Leave the computer alone for a minute: someone else sees you away, with your message (or /whois on yourself says so).
- [x] Press a key: within a few seconds you are back. NVDA said nothing about either; both are in the messages.
- [x] /away lunch, then leave it a minute and come back: you stay away until /away on its own.
- [x] Set the minutes back to 0: you are never marked away by yourself.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.7: resuming file transfers

A file that stops part way no longer has to start again.

- **The part received is kept** when a file stops, whether you stopped it (/dcc close) or the connection broke. NVDA says "Stopped report.pdf at 60 percent. The part is kept: if bob offers it again, it carries on from there." It is kept as report.pdf.part in your downloads folder, never under its real name until all of it is there.
- **/dcc lists it**: "report.pdf from bob, stopped at 60 percent".
- **When bob offers the same file again**, NVDA says "bob offers report.pdf again. You have 60 percent of it." Control+Shift+Y, or /dcc accept, asks bob's program to carry on from there (the mIRC RESUME and ACCEPT messages), and only the rest is sent.
- **If their program does not agree within 30 seconds**, the file starts from the beginning, and you are told.
- **A part is only used** when the name and the size both match, the same person offers it, and it is in your downloads folder. Anything else is a fresh file. If the part has changed since, it starts again under a new name.
- **/dcc close on a stopped one** deletes the part.
- **Files you send can be carried on** by the other person in the same way. A request to carry on from past the end of the file is refused.
- **Parts older than 7 days are deleted when the program starts**, and NVDA names them. Only the program's own parts are touched (each has a small .part.json note beside it), never other programs' files.
- Version 1.7 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.7).
- 772 automatic tests, 11 of them new.

**Your checklist**

- [x] Have someone send you a big file, and stop it half way with /dcc close: NVDA says the part is kept, and F12 says how far it got.
- [x] Have them send the same file again: NVDA says they offer it again and how much you have.
- [x] Control+Shift+Y carries on, and it finishes much sooner than the first time; the file opens properly.
- [x] Stop another one, then /dcc close again on it: NVDA says the part is deleted, and it is gone from the downloads folder.
- [x] Send someone a file, and have them stop and take it again: it carries on (if their program can).

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.6: notifications and the system tray

For when another program is in front. Each choice is off until you switch it on, on a new **Notifications** tab in settings (between Sounds and Friends).

- **"Show a Windows notification for mentions and private messages when the program is not in front"** (Alt+W). NVDA reads it as it appears. It says who and where, such as "Private message from bob" or "bob mentioned you in #python", never what was said.
- **"Show the message in notifications"** (Alt+M), only with the first on: then what was said is in it too. Off, nothing private shows, on the lock screen or anywhere else.
- **Choosing a notification** brings the program forward, talking in that conversation, and NVDA says where.
- **At most one notification every 5 seconds.** More in that time become one, "3 new messages", which goes to the newest when chosen.
- **"Flash the taskbar button"** (Alt+F) for the same mentions and private messages.
- **"Keep running in the system tray when the window is closed"** (Alt+K). Closing the window (Alt+F4) then hides it, and NVDA says it is still running. Messages are still spoken. Windows+B goes to the tray: Enter on the icon brings the window back, and its menu (the Applications key) has Show the window and Quit. /quit, Exit on the File menu, or Quit really closes.
- Ordinary chat, history, invites and the like never make a notification, and nothing happens while the program is in front. Speech through NVDA is unchanged.
- Version 1.6 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.6).
- 761 automatic tests, 16 of them new.

**Your checklist**

- [x] Settings, Notifications tab: four choices, all off. "Show the message" is greyed out until the first is ticked.
- [x] Tick the notification choice. With another program in front, have someone send you a private message: NVDA reads a notification saying who, not what.
- [x] Choose that notification (in the Windows notification list, Windows+N, if it has gone): the program comes forward, talking with them.
- [x] Tick "Show the message in notifications": the next one includes what was said.
- [x] Tick "Flash the taskbar button": with another program in front, a mention makes the button flash.
- [x] Tick the tray choice and press Alt+F4: NVDA says it is still running. Windows+B and the arrow keys find the icon; Enter brings the window back.
- [x] The Applications key on the tray icon gives Show the window and Quit; Quit closes the program. /quit closes it too.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.5: a friends list

You can hear when people you know come and go.

- **/notify add bob** puts bob on your friends list for the server you are on. From then on NVDA says "bob is online" and "bob went offline", with a sound of its own.
- **When you connect,** who on your list is already online is said as one line: "Friends online now: bob and carol." Nobody online says nothing.
- **F4, or /notify,** says who is online and who is not. **/notify list** says everyone on your list for this server. **/notify remove bob** takes them off.
- **The people list's menu** (the Applications key on a name) has "Tell me when they come and go", which adds them.
- Each server has its own list, kept in your settings, at most 200 names.
- Where the server offers it (MONITOR), the server tells the program the moment someone comes or goes. Elsewhere the program asks once a minute (ISON), many names to a line.
- If a server watches fewer people than your list has, you are told, and the first ones are watched.
- **A new sound, notify.wav,** in the sounds folder and in sound packs. /sound friends chooses it, like the other sounds.
- **Scripts:** on *:NOTIFY: and on *:UNOTIFY:, as in mIRC, with $nick the person.
- **A Friends tab in settings** (between Sounds and Scripts): choose a server (Alt+S), and its list (Alt+F) shows who is on it. Type a name in the box (Alt+N) and press Enter, or Alt+A, to add; Delete, or Alt+R, removes the one you are on. Removing a server on the Servers tab removes its friends too. Changes are used as soon as you press OK.
- **Two switches on the Friends tab, both on:** "Tell me when friends come online and go offline" (Alt+T); off, they are only shown, not said or heard. "Say who on the list is online when I connect" (Alt+O).
- **No settings in the main window any more.** The checkboxes under the typing box, Speak new messages and Speak your own messages, are on the Speech tab of settings now (Alt+S and Alt+W there). In the main window Alt+S and Alt+W still switch them, as keys with commands (/speech and /speakown), and you can /bind them to something else. Speak new messages is now remembered when you close the program; if it is off when the program starts, NVDA says so.
- **Settings grouped by what they are about,** in nine tabs: Servers, Speech, Window, Keys, Sounds, Friends, Scripts, Privacy and DCC.
  - **Speech** is everything spoken: new messages, your own, quiet mode, someone typing to you (was on IRCv3), links, and mention words, now last.
  - **Window** is everything shown: separate windows, the people list, channel names, times, and history when you join and echo (both were on IRCv3).
  - **Keys** is new: the review keys and the repeat keys, which were on Window.
  - **Scripts** and **Privacy** were one tab. Privacy has CTCP replies, sharing that you are typing and read markers (both were on IRCv3), and chat logs.
  - **The IRCv3 tab is gone.** Its switches say "IRCv3" in their names, so you know they only work on servers that offer them.
  - No setting changed its value, and the Alt keys are the same as before, except on Speech: Alt+T for someone typing, and Window: Alt+H for echo.
- Version 1.5 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.5).
- 745 automatic tests, 30 of them new.

**Your checklist**

- [x] /notify add and the nickname of someone online: you hear they are online within a minute (at once on most servers).
- [x] When they leave IRC, you hear "went offline", with the friends sound.
- [x] F4 says who on your list is online and who is not.
- [x] Reconnecting (/reconnect) says "Friends online now" with whoever is on.
- [x] The Applications key on a name in the people list has "Tell me when they come and go", and it adds them.
- [x] /notify remove and the name: nothing more is said about them.
- [x] Control+comma, the Friends tab: the list shows who you added. Add a name with Enter and remove one with Delete, then OK; F4 then reflects the change.
- [x] With "Tell me when friends come online and go offline" off, a friend leaving is shown in the messages but not spoken.
- [x] The main window has no checkboxes under the typing box now. Alt+S still says "New messages will not be spoken" and back, and Alt+W still switches your own messages.
- [x] Switch speech off with Alt+S, close and open the program: NVDA says new messages are not spoken. Alt+S switches them back on.
- [x] Control+comma, then Control+Tab through the tabs: Servers, Speech, Window, Keys, Sounds, Friends, Scripts, Privacy, DCC, and each tab's switches belong together.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.4: the channel list

You no longer need to know a channel's name to find it.

- **F11, or /list,** asks the server for its channels and opens the Channels window. Each reads as "#python, 1,204 people: The Python language", busiest first.
- **The search box comes first** (Alt+S). Type words, and the list keeps only channels with every word in the name or topic, as you type. Enter or Down goes to the list.
- **In the list, Enter (or Alt+J) joins** the channel you are on, and the window closes. Alt+R gets the list again from the server; Close (Alt+L), or Escape, closes without joining.
- **/list python** opens it already searched.
- **Big networks work:** Libera has tens of thousands of channels, which take a few seconds to arrive. The list's label says how many so far, the window keeps working while they come, and NVDA says when all of them have arrived. The busiest 1,000 matches are shown at once: more makes the window slow, so search to narrow it. Up to 100,000 channels are kept.
- **A list fetched in the last 10 minutes is used again**, so F11 a second time opens at once.
- Topics are cleaned up: formatting codes and the "[+nt]" modes some servers put first are taken out, and each is cut to 300 characters.
- If the server will not send its list now (some limit how often you can ask), you hear what it said.
- Searching is done on your computer, not by the server, so topics are searched too.
- Version 1.4 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.4).
- 715 automatic tests, 18 of them new.

**Your checklist**

- [x] On Libera, F11 opens the Channels window, and its label says how many have arrived; NVDA says when they all have.
- [x] Typing "python" in the search box narrows the list; Down goes to it, and each line says the channel, how many people and the topic.
- [x] Enter on a channel joins it, and the window closes.
- [x] /list rust opens it already searched for rust.
- [x] Escape closes it without joining.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.3: a name in the people list opens a private conversation

- **Double-clicking a name in the people list** opens a private conversation with them, the same as Control+Q. Your typing goes to them. Before, double-clicking did nothing.
- A single click still only chooses the name, so you can move through the list.
- **Enter can do the same, if you choose.** Settings, Window tab: "Enter on a name in the people list talks privately with them, instead of typing the name", Alt+E there. It is off, so Enter still puts the name in the typing box unless you switch it on, and it can only be switched on while the people list is.
- Version 1.3 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.3).
- 697 automatic tests, 3 of them new.

**Your checklist**

- [x] With the people list on, double-clicking someone's name opens a private conversation with them, and NVDA says so.
- [x] Settings, Window tab: Alt+E switches on the Enter choice. Then Enter on a name opens a private conversation instead of typing the name.
- [x] With the choice off again, Enter puts the name in the typing box, as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.2: file transfers and direct chats (DCC)

You can now send people files, receive files from them, and talk to them directly, without the server in between. It is off until you switch it on, because the other person learns your computer's address.

- **Switching it on:** settings has a new DCC tab, between Scripts and privacy and IRCv3. "Allow file transfers and direct chats with people (DCC)" is Alt+A there. It is never used on a server you reach through a proxy such as Tor, as that would give your real address away. While it is off, offers are noted quietly in the list and nobody is told you are there.
- **/dcc send name** offers someone a file, and a window asks which one. Control+Shift+F puts /dcc send in the typing box for you to finish. /dcc send name and a file's full path skips the window.
- **/dcc chat name** offers to talk directly. The conversation is called =bob, and goes in the list of conversations like a private one; type there to talk, and /close ends it. It keeps going if the server connection drops.
- **When someone offers you something**, NVDA says what and how big, such as "bob offers you a file: report.pdf, 2.1 megabytes", with the private message sound. Nothing is ever taken without you: Control+Shift+Y, or /dcc accept, takes it, and /dcc close turns it down. An offer not taken in 5 minutes is forgotten. Files that can run programs, such as .exe, are named as such.
- **F12, or /dcc,** lists what is going on, with a number for each, and how far each file has got. /dcc accept, /dcc close and the rest take a number or a name to choose which.
- **In a private conversation**, /dcc send and /dcc chat on their own mean the person you are talking to. The people list's menu (the Applications key) has "Send them a file" (Alt+F there) and "Chat directly" (Alt+D).
- **Received files** go in Downloads\SimpleIRC, and /downloads opens it. The name is cleaned up: no folders, nothing Windows refuses, no hidden characters that disguise what kind of file it is. A file already there is never replaced; the new one is called report (2).pdf. A file is only kept once all of it has arrived, and is marked as coming from the internet, as a browser would, so Windows warns before running it.
- **Safety:** an offer that points at your own computer or another special address, or at a port below 1024, is turned down. Scripts cannot send, accept or offer anything: /ctcp still refuses DCC. At most 3 offers are spoken in 10 seconds, so nobody can flood you with them.
- **The DCC tab** also has three boxes, each blank for the program to work it out, and each only usable with DCC on:
  - **Folder for files you receive** (Alt+F), with Browse for a folder (Alt+B). Blank is Downloads\SimpleIRC, and /downloads opens whichever it is. It must be on this computer: a folder on another computer is refused, as even looking at one makes Windows offer it your sign-in.
  - **Ports people connect to when you send** (Alt+P), such as 5000-5010. Set your router to let people in on those ports, and sending works from behind it. The first free one is used; if every one is in use, you hear so.
  - **Your internet address to give people** (Alt+I). Normally the program uses the address the server shows, or your computer's own. If you know better, type it here.
  - Anything wrong is said when you press OK, and the window stays open on the DCC tab, in the box to fix.
- **Passive offers**, from people whose programs cannot be connected to, work too: the program waits for them to connect instead.
- Version 1.2 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.2).
- 694 automatic tests, 42 of them new, including real files sent and received between two ends on this computer.

**Your checklist**

You need someone else on IRC with a program that does DCC, such as mIRC or HexChat, or a second copy of Simple IRC Client on another computer.

- [x] Settings has a DCC tab after Scripts and privacy. Alt+A there switches on "Allow file transfers and direct chats with people (DCC)", and the folder, ports and address boxes can only be used once it is on.
- [x] Browse for a folder (Alt+B) chooses a folder, and the next file you receive goes there. /downloads opens it.
- [x] Typing 80 in the ports box and pressing OK says what ports can be, and leaves you in that box.
- [x] Someone sends you a file: NVDA says who, the file's name and its size.
- [x] Control+Shift+Y takes it. NVDA says when it has arrived, and /downloads opens the folder with the file in it.
- [x] F12 while a big file is arriving says how far it has got.
- [x] Control+Shift+F, then a nickname and Enter, opens a window to choose a file, and they receive it.
- [x] /dcc chat and a nickname: once they accept, typing in =their name reaches them, and what they type is spoken.
- [x] In the people list, the Applications key menu has "Send them a file" and "Chat directly", and both work.
- [x] With the setting off again, an offer is only noted quietly in the list.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.1: asking people things (CTCP)

Since version 18 the program has answered when other people's programs ask it things, such as which client you use. Now you can ask them.

- **/version name** asks which client someone uses, and says "bob uses mIRC 7.7". Control+Shift+V puts /version in the typing box for you to finish.
- **/ping name** says how long their answer took to come back: "bob answered your ping in 0.42 seconds". Control+Shift+H puts /ping in the typing box.
- **/time name** asks the time where they are.
- **/ctcp name request** asks anything else, such as /ctcp bob clientinfo.
- In a private conversation, leave out the name to ask the person you are talking to.
- The people list's menu (the Applications key) has "Ask which client they use" (Alt+C there) and "Ping them" (Alt+P).
- **Answers you asked for are spoken**, in plain words. Answers you did not ask for, or that come more than 2 minutes later, stay quiet in the list as before, so nobody can use them to talk over you. Each question gets one spoken answer.
- Not allowed: DCC (file transfers and direct chats, which are not supported), and ACTION, which is what /me is for. Nothing hidden can ride along in a request.
- Answering is unchanged, including switching it off in settings.
- **Scripts can ask too.** The script command `ctcp nick request` asks, the same as /ctcp, one person at a time. A new event, `on *:CTCPREPLY:matchtext:`, runs when any answer arrives, with $nick who answered, $1 the request and $2- the answer, such as `on *:CTCPREPLY:VERSION*:{ echo $nick uses $2- }`. A new example.txt (made only where there is none yet) shows both, as /whatclient.
- Version 1.1 in the window title, the version answer, and the release folder (dist\SimpleIRC-1.1).
- 652 automatic tests, 15 of them new.

**Your checklist**

- [x] /version and the nickname of someone in a channel: NVDA says which client they use.
- [x] /ping and their nickname: NVDA says how many seconds it took.
- [x] Control+Shift+V and Control+Shift+H put /version and /ping in the typing box.
- [x] In the people list, the Applications key menu has "Ask which client they use" and "Ping them", and both work.
- [x] In a private conversation, /version on its own asks the person you are talking to.
- [x] A script with `alias whatclient ctcp $1 version` and `on *:CTCPREPLY:VERSION*:{ echo $nick uses $2- }`: /whatclient and a nickname shows which client they use.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 6 December 2026, and every item passed.

## Added in 1.0

The first release, after the 44 test versions. It is about being ready for other people: a single program file, a first start that asks your name, a licence, a guide, and a last review.

- **SimpleIRC.exe**, a single file that runs without Python installed. build_exe.py makes it, in a folder with the guide, the release notes and the licences, plus a zip of that folder to share. Before it finishes, it starts the new exe with --check, which loads wxPython, the speech library and secure connections without opening a window. That check caught a real problem: the speech library's compiled part was left out of the exe, so it would have been silent. It is now included by name.
- **The first start asks for your nickname**, before anything connects. Until now, everyone started as Apple, in the test channel ##apple-test. Now the nickname you choose goes on every server still using Apple, and the test channel is dropped, so you start in no channel. Press Escape, or leave it blank, and you are Guest and four digits. Your own settings already exist, so you will not be asked.
- **Your user name and real name** sent to the server come from your nickname, instead of always "apple". As Apple it sends exactly what it did before.
- **Nicknames are checked** in the server window and on the first start: letters, digits and _ - [ ] \ ` ^ { } |, not starting with a digit or a dash, at most 30 characters. A wrong one gets a sentence saying what is allowed, instead of the server refusing it later.
- **A security review of versions 41 to 44.** A server could make the program remember ever more: the newest message time and read marker for every place, everyone said to be typing, and everyone away. Each now keeps at most 1000 places or people (forgetting the longest unchanged), the away list stops at 20,000, and someone who quits is forgotten as away. Sound packs and short links were already safe: sound files are only ever looked for inside the sounds folder, and short links only change what is spoken.
- **The occasional failed check.** The commit check once failed for no clear reason. Running every test 64 times found one run that crashed inside wxPython itself, with no failed test and no message, then 40 more runs with no crash at all. That is too rare to track down by guessing, so check.py now runs the tests with Python's fault handler on: if it ever happens again, it names the test and the line.
- **Python versions:** every test passes on Python 3.13, 3.14 and 3.15. Python 3.12 was never tried, so 3.13 is now the oldest the source code says it supports.
- **MIT licence** (LICENSE.txt), and THIRD-PARTY-NOTICES.txt for Python, wxPython, the Prism speech library and the rest. The exe comes with each one's full licence in a licenses folder.
- **USER-GUIDE.txt**, written for NVDA: headings in capitals, every common key, and what to do when something goes wrong. **RELEASE-NOTES.txt**, one page on what the program does and what is new.
- The version is now 1.0: the window title, the CTCP version reply and pyproject.toml.
- 637 automatic tests, 14 of them new.

**Your checklist**

- [x] Run dist\SimpleIRC-1.0\SimpleIRC.exe on a computer, or a Windows account, that has never had Simple IRC Client. It asks for a nickname, and NVDA reads the question.
- [x] Type a nickname starting with a digit: it says what is allowed and asks again. Then a good one: it connects to Libera.Chat with that nickname, in no channel.
- [x] Speech works in the exe: new messages are spoken.
- [x] Your own copy, run as usual, does not ask for a nickname and keeps all your settings.
- [x] USER-GUIDE.txt reads well with NVDA.
- [x] Still never tried on a real network: unplug or switch off Wi-Fi while connected, then switch it back on. It should reconnect and rejoin by itself (version 13).
- [x] Still never tried on a real network: on irc.ergo.chat (port 6697), with history and typing switched on in settings on the IRCv3 tab, F9 fetches recent messages, and someone typing to you privately is said.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 44: links said short

A web address no longer has to be read out in full. Switch on "Say links as just their site" on the Speech tab of settings (Alt+L there), and "look at https://www.example.com/news/2026/12/story?id=4471" is said as "look at link to example.com".

- Only speech changes. The message list, Control+L, copying and opening all keep the whole address.
- Repeating a message (Control+1 to 9) and stepping through the review buffer say it short too.
- A site whose name uses letters that only look like ordinary ones, as a fake paypal.com might, is said in plain letters with a warning: "link to xn--..., a site name in unusual letters".
- It is off until you switch it on.
- 623 automatic tests, 6 of them new.

**Your checklist**

- [x] With it on, someone posting a long link is said as "link to" and the site.
- [x] The message list still shows the whole address, and Control+L still copies and opens it.
- [x] With it off, links are read in full as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 43: settings in tabs

The settings window had grown long, so it is now in six tabs. Every setting is still there, and works as before. Control+Tab and Control+Shift+Tab, or Control+Page Down and Control+Page Up, go to the next and previous tab. It opens on Servers, with the server list ready.

- **Servers:** the list of servers, with Add, Edit and Remove.
- **Speech:** other words that count as mentions, quiet mode, and speaking your own messages.
- **Window:** separate windows, speaking only the one you are in, the people list, the channel name on every message, times on messages, the review buffer and its keys, and the repeat keys.
- **Sounds:** sounds on or off, the sound pack, and the join and leave sounds.
- **Scripts and privacy:** scripts, scripts asking before raw lines, CTCP replies, and chat logs.
- **IRCv3:** the five IRCv3 choices. They had a window of their own (Alt+F) only because the settings window had run out of Alt keys. That window is gone; they are on this tab instead.

**Alt keys only reach the tab you are on**, the way Windows' own settings pages work, so each tab has its own. Most keep the letter they had; a few changed, on the Window tab: Alt+C for the channel name on every message, and Alt+T for times on messages (Alt+T on the Scripts and privacy tab is still CTCP replies).

- 617 automatic tests, 1 of them new: it checks the tabs, their order, and which tab each setting is on. The Alt key check now goes tab by tab.

**Your checklist**

- [x] Control+comma opens settings on the Servers tab, in the server list, and NVDA says the tab.
- [x] Control+Tab goes through all six tabs and back round, and each one reads sensibly.
- [x] On the Window tab, Alt+T goes to times on messages; on the Scripts and privacy tab, Alt+T goes to CTCP replies. Each Alt key only goes somewhere on the tab you are on.
- [x] Changing something on any tab and pressing OK keeps it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 42: IRCv3

Servers that speak IRCv3, a newer version of the IRC protocol, are now asked what they can do every time you connect, not only when signing in. Servers without it connect as they always did.

**On its own, with nothing to switch on:**

- **The right times.** Each line shows the time the server sent it. This matters most for history, and for bouncers that replay what you missed. Chat logs use those times too.
- **Every rank.** Someone who is both an operator and voiced keeps their voice when the operator rank is taken away.
- **Who is away.** The people list says "away" after anyone who is.
- **No false leaving.** When someone's address changes, it no longer looks like they left and came back.
- **Abilities can come and go** while you are connected, if the server adds or removes them.
- **`/caps`** says which IRCv3 abilities are switched on for the server you are talking to.
- **F9, or `/history`,** asks the server for the latest messages where you are talking, on servers that keep history. `/history 20` asks for 20.

**In settings, under IRCv3 features (Alt+F), each off until you switch it on:**

- **Fetch history when you join a channel.** It is shown but not spoken, plays no sounds, runs no scripts and answers nothing, then you hear how many earlier messages there were. After a reconnect, only messages newer than what you already have are asked for.
- **Show your messages as the server sends them back.** What you see is exactly what everyone else got, and messages you send from your other devices show up here too.
- **Say when someone is typing to you privately.** Said once each time they start.
- **Let people see when you are typing to them.** Slash commands are never shared.
- **Share where you have read up to with your other devices.** A channel you read on your phone no longer counts as unread here, and the other way round.

The settings window had run out of Alt keys, which is why these five are in a window of their own.

- 616 automatic tests, 38 of them new. Ten ways of breaking it on purpose are all caught. release_check.py's pretend server now speaks IRCv3, with history and echoed messages (31 checks).

**Your checklist**

Libera.Chat supports most of this, but not history or typing. A server running Ergo, such as ergo.chat, supports all of it.

- [x] Connecting, signing in and joining work as before, and `/caps` names the abilities switched on.
- [x] With the people list on, someone who is away has "away" after their name.
- [x] In settings, IRCv3 features (Alt+F) opens a window with five checkboxes, and NVDA reads it sensibly.
- [x] On a server with history, F9 shows recent messages without reading them all out, then says how many there were.
- [x] Optional: with showing your messages as the server sends them back switched on, each message you send appears once.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 41: sound packs

Choose your own sounds, and swap them whenever you like. Nothing changes until you do: the sounds are the same as before, and the Standard pack is the files already in your sounds folder. This is a first, simple version of sound packs: how they work may change later.

- **A sound pack is a folder** inside the sounds folder, holding WAV files named after the sounds: message, mention, private, join, leave, connect and disconnect, each ending in .wav. A pack needs only the sounds you want to change; the rest play the standard ones. The folder's name is the pack's name.
- **Swapping is easy:** put a new file in, or take one out, and it plays the next time. No restart or reload.
- **F6, or `/soundpack next`,** goes to the next pack, says its name and plays one of its sounds. `/soundpack` on its own lists the packs, and `/soundpack name` or `/soundpack standard` chooses one.
- **F7, or `/sound join next`,** goes through the sounds for someone joining: the sound pack's, each other pack, then off. **F8, or `/sound leave next`,** does the same for someone leaving, quitting or being kicked. Each change is said and the new sound plays.
- **`/sound`** on its own says what every sound plays. `/sound join` says one and plays it. `/sound join off`, `/sound join standard`, `/sound join` and a pack's name, or `/sound join pack` to follow the sound pack again. Part and quit mean the leave sound. The other sounds, such as `/sound message off`, work the same way.
- **The settings window** has the sound pack, and the sounds for joining and leaving, under the sounds checkbox: Alt+C, Alt+J and Alt+U.
- **`/soundsfolder`** opens the sounds folder.
- If a pack is taken away, its sounds play the standard ones and `/sound` says why; your choice is kept in case it comes back. A pack's name can only be a folder in the sounds folder, never a path somewhere else.
- 578 automatic tests, 23 of them new. Seven ways of breaking it on purpose were all caught, and release_check.py now runs the sound commands too (27 checks).

**Your checklist**

Windows has sounds you can borrow, in C:\Windows\Media.

- [x] `/soundsfolder` opens the sounds folder. Make a folder in it called Test, and copy a WAV file from C:\Windows\Media into it, renamed join.wav.
- [x] F6 says "Sound pack: Test." and plays that sound. When someone joins a channel, you hear it. F6 again goes back to Standard.
- [x] F8 goes through the leave sounds, ending at off; with it off, nobody leaving makes a sound.
- [x] In settings (Control+comma), the sound pack and the join and leave sounds read sensibly with NVDA, and what you choose there is kept.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 40: checked for release

A check of the whole program before a release: is it safe, is anything broken, and does every piece still reach the next. Nothing you use changes, apart from two small fixes and clearer help.

- **Security review.** These were already right, and each now has a test so it cannot quietly stop working:
  - Your password goes only to your own server, inside the sign-in. It is never in the connection log or the window, even if a server repeats it back.
  - Every connection is secure, and the server must prove who it is. There is no way to switch that off.
  - Conversations with services, such as NickServ, are never in chat logs.
  - A channel or server name, which comes from other people, can never choose where a chat log is written.
  - Scripts can only use their own commands. They cannot change your keys or settings, or allow themselves to send raw lines. Their kick, mode, topic, invite and whois always send that kind of line and nothing else.
- **Fixed:** if the script variables file was damaged, the connection log recorded what was in it, which could be private. Now it only says it was damaged.
- **Fixed:** `/load` with a hidden character in the name stopped with an error, instead of saying the script could not be read.
- **Help:** `/help` now names `/links`, `/unload` and `/reload` in full.
- **The libraries the program needs are pinned** to the versions tested with NVDA: wxPython 4.3 and prismatoid 0.18. Bug-fix releases are allowed, but not new feature versions.
- **Broken code:** every program command was given every kind of junk, in the real window, with no errors. The deliberate-breakage check from version 34 was run on versions 35 to 39: 15 breakages, all caught by a test once one gap was filled (old key handlers being let go after `/bind`).
- **Wiring:** a test checks that every setting can be changed, in the settings window or by a command, and that every command is in `/help`.
- **release_check.py**, new in the project folder: it starts the real program against a pretend server, runs every command, presses every shortcut through the window's own handlers, and checks what reached the server, the settings file and the chat logs. All 25 checks passed. It never touches your own settings, presses no keys on your computer, and opens no web pages or folders.
- **Installing and upgrading:** tests for the first run on a new computer, and for settings files from the one-server versions, from before passwords were locked, from before the newer settings, from a newer version, and damaged ones.
- 555 automatic tests, 27 of them new.

**Your checklist**

- [x] The program starts and connects as before, and your keys work.
- [x] `/help` mentions slash links, slash unload and slash reload.
- [x] Optional: `.venv\Scripts\python release_check.py` shows a window for a few seconds, then says 25 of 25 checks passed.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 39: a hotkey for just about everything

Most commands now have a key, so there is less typing. Keys for commands that only tell you something run straight away. Keys for commands that need a name or some text, or that change something, put the command in the typing box for you: add the rest and press Enter. So a slip of the finger never sends anything.

- **Run straight away:**
  - F1 is `/help`.
  - F5 is `/reload`, for scripts.
  - Control+Shift+T says the topic.
  - Control+Shift+S lists your servers.
  - Control+Shift+L lists your channels.
  - Control+Shift+O opens the newest link.
  - Control+Shift+B is the new `/speak next`, which goes from all to mentions to off, and back to all, in the channel you are in.
- **Put in the typing box:**
  - Control+Shift+J `/join`, P `/part`, M `/msg`, E `/me`, Q `/query`, X `/close`
  - Control+Shift+W `/whois`, N `/nick`, A `/away`, I `/invite`, K `/kick`
  - Control+Shift+G `/ignore`, U `/unignore`, R `/reconnect`, D `/disconnect`

  Anything you had already typed stays, after the command, so typing `bob` and then Control+Shift+W gives `/whois bob`.
- **With separate windows on,** Alt+0 lists them (`/windows`).
- **Your choice of keys:**
  - `/keys` lists every key and its command, one line each, for Control+Up to go through.
  - `/keys` and a key, such as `/keys F1`, says what that one does.
  - `/bind key /command` gives a key a command, such as `/bind Control+Shift+H /msg nickserv ...`. Three dots at the end mean "put it in the typing box" instead of "run it". A script's alias works too.
  - `/unbind key` makes a key do nothing.
  - `/keys reset` puts them all back as they came.
  - Your keys are saved in settings.
- **Keys left clear:** `/bind` refuses keys that would get in the way:
  - keys typing needs: letters on their own, Shift and a letter, and Control+A, C, V, X, Z and Y;
  - Alt and a letter, which belong to the boxes and menus;
  - the people list's Control+Q and P;
  - Control+comma (settings), Alt+F4 and F10;
  - every Control+Alt key, which NVDA and other programs use.

  It says why, and asks you to choose another.
- Tested with 20 new automatic tests: how keys are written, every key it comes with being one that is safe to use, `/bind`, `/unbind` and `/keys reset`, and the typing box keys. Giving `/join` the people list's Control+Q on purpose made three tests fail. A real run against a pretend server checked the keys, `/bind` and the settings file, with no errors.

**Your checklist** (all passed)

- [x] Control+Shift+J puts `/join ` in the typing box, and NVDA says it.
- [x] F1 reads the help, and Control+Shift+T says the topic.
- [x] `/bind Control+Shift+H /msg nickserv ...` then Control+Shift+H gives `/msg nickserv `, and the key is still there after restarting.
- [x] `/keys reset` puts Control+Shift+H back to doing nothing.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 38: every hotkey is also a command

The rule now: anything a key does, a command you can type does too. Each shortcut simply runs its command, as if you had typed it, so the two can never differ, and a test refuses any key added without one. Scripts can use the commands too.

- **New commands for keys that had none:**
  - `/repeat` 1 to 9 is Control+1 to 9, and `/repeat mention` is Control+0.
  - `/nextserver` and `/previousserver` are Control+Page Down and Page Up.
  - `/people` is Control+N: the window listing who is in the channel. (`/names` still says it instead.)
  - `/jump` is Control+J.
  - `/find` on its own is Control+F, asking what to find. `/find text` still searches straight away.
  - `/findnext` and `/findprevious` are F3 and Shift+F3.
  - `/when` is Control+T.
  - `/window next` and `/window previous` are Control+Tab and Control+Shift+Tab; `/window` and a number is Alt and that number.
  - `/speech`, `/speech on` and `/speech off` are Alt+S, the "Speak new messages" checkbox.
  - `/scriptsfolder` is the File menu's "Open scripts folder".
- **The menus follow the rule too.** Each File menu item runs its command (`/settings`, `/scriptsfolder`, `/logs`, `/quit`), and each choice in the people list's menu runs `/query`, `/whois`, `/mode` or `/kick`. Control+P puts `/msg` and the name in the typing box.
- Keys that only move you through what is in front of you, such as the review arrows, and Up, Down and Tab in the typing box, stay keys only.
- `/help` says the rule, and names each key's command.
- Tested with 8 new automatic tests: every shortcut, menu item and people list choice must run a command the program knows, keys can only be made in one place, and each new command works. Breaking the rule on purpose, by giving Control+T a command that does not exist, made the test fail.

**Your checklist** (all passed)

- [x] Your keys work as in version 37.
- [x] `/repeat 1`, `/when` and `/jump` do what Control+1, Control+T and Control+J do.
- [x] `/speech off` silences new messages, saying so, and `/speech on` brings them back.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 37: hotkeys for talking to someone privately

- **Control+Q** in the people list talks privately with the person you are on: a conversation with them opens, and your typing goes there, the same as `/query name`.
- **Control+P** in the people list starts a private message to them: `/msg` and their name go in the typing box, ready for you to type and press Enter. You stay in the channel. Anything you had already typed becomes the message.
- The people list's menu has the new "Send a private message" too, and shows both hotkeys next to their choices, so NVDA reads them.
- **The Control+N window** has a new button, "Send a private message" (Alt+M), which does the same as Control+P.
- Letters on their own still jump to a name in the list, as in any list.
- Tested with 5 new automatic tests in the real window, built hidden: both hotkeys, the message being sent with you staying in the channel, what you had typed becoming the message, other keys being left alone, and the Control+N window's new button.

**Your checklist** (all passed)

- [x] In the people list, Control+Q on someone opens a private conversation with them.
- [x] Control+P on someone puts "/msg" and their name in the typing box, and Enter sends it while you stay in the channel.
- [x] In the Control+N window, Alt+M does the same as Control+P.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 36: a people list beside the messages, if you want it

Control+N has always shown who is in a channel, in a window you open and close. Now, if you choose, the list can stay beside the messages all the time, for the channel you are in. It is off unless you switch it on, like separate windows.

- **The people list.** Switch on "Show the people in the channel you are in, beside the messages" in settings (Alt+I). Alt+P goes to it. Each person reads like the Control+N window, "alice, operator", with operators first, and its label says the channel and how many people, such as "People in #python, 12 people".
- **It follows you.** It shows the channel you are typing to, or with separate windows on, the channel window you are in, and changes as soon as you go somewhere else. In a private conversation or a status window it says you are not in a channel.
- **It keeps up, but does not move you.** People joining, leaving, changing nickname and changing rank are checked every second. While you are in the list it stays still, so you are not moved off the person you are on; it catches up once you leave it.
- **What you can do with someone:** Enter puts their name in the typing box. The Applications key, or Shift+F10, gives a menu: talk privately, who is this, insert the name, make or remove an operator, give or take voice, and kick from the channel. The rank and kick choices only work if you are an operator, and the server says so if you are not.
- Tested with 12 new automatic tests in the real window, built hidden: who is shown, keeping up, staying still while you read, Enter, every menu choice, a private conversation, separate windows, and labels and Alt keys. And for real: connected to a test server, the list showed the channel's people with their ranks, someone joining appeared within a second, and "Who is this?" asked the server about the person chosen.

**Your checklist** (all passed)

- [x] With the people list off, the program works as in version 35.
- [x] Switch on the people list in settings. Alt+P goes to it, and NVDA reads its label and each person with their rank.
- [x] Enter on a person puts their name in the typing box.
- [x] The Applications key opens the menu, and "Who is this?" says who they are.
- [x] With separate windows on as well, each channel's window shows its own people.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 35: separate windows, if you want them

Until now every message went into one list. Now you can choose, in settings, to have separate windows (buffers), as other IRC programs do. It is off unless you switch it on, so nothing changes for anyone who likes the single list.

- **Separate windows.** Switch on "Separate windows (buffers) for each server, channel and conversation" in settings (Alt+B). Each server then has a status window, for connecting, server notices and the like, and each channel and private conversation has its own window. All messages, the single list as it has always been, stays first, so you can still read everything together.
- **The Windows list** (Alt+N) appears above the messages, naming each window and how many new messages and mentions it has, such as "#python, 3 new, 1 mention". Arrowing to a window shows it at once; Enter takes you to the typing box.
- **Moving between windows:** Control+Tab and Control+Shift+Tab go to the next and previous window, Alt+1 to Alt+9 go straight to one, and `/window` with a name or number goes to one. Each says the window's name and how many lines it has. `/windows` lists them all.
- **The window you are in is where you type.** Going to a channel or conversation any other way, such as `/channel`, `/query`, Control+J or Control+Page Down, takes you to its window, unless you are reading All messages. A reply that belongs to no channel, such as `/whois`, appears in the window you are in. Text typed in a status window is not sent anywhere: you are told, and it stays in the typing box.
- **Closing:** `/close` closes the window you are in. For a private conversation, that ends it too. A channel you are still in asks you to `/part` first, and a status window stays open.
- **Hearing only where you are, if you choose:** "With separate windows, speak only the one you are in, and mentions" (Alt+Y) keeps other windows quiet, except for messages that mention you and private messages. Off unless you switch it on; until then speech is exactly as before.
- Finding (Control+F, F3) and Control+T work in the window you are in. The review keys and repeat keys still cover everything, as before. Switching separate windows on shows what came before, because every line is kept in its window from the start.
- Tested with 26 new automatic tests in the real window, built hidden: every command with separate windows on, the Windows list, the keys, speech, closing, and labels and Alt keys. And for real: the program connected to a test server, and the windows filled from the network as messages arrived.

**Your checklist** (all passed)

- [x] With separate windows off, the program works exactly as in version 34.
- [x] Switch on separate windows in settings. Alt+N goes to the Windows list, and NVDA reads each window as you arrow through it.
- [x] Choosing a channel's window shows only that channel, and what you type goes there.
- [x] Control+Tab and Alt+1 to 9 move between windows and say where you are.
- [x] A message in another channel shows as new in the Windows list, and `/close` in a private conversation closes it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 34: tests that do the audits

The checks that audits used to do by hand now run every time the code is checked, and before every commit. Each one goes through every piece in turn, so something added later is covered without anyone remembering to write a test for it.

- **The real window, built hidden.** Every typed command runs with nine kinds of argument, from nothing to emoji. Every keyboard shortcut and menu item must reach something, and the ones that open a window are answered and followed through: Control+L copies a link, Control+N puts a name in the typing box. The review keys must speak, Up and Down must bring back what you typed, and Tab must finish a name. Nothing may raise or write an error to the log.
- **Every window a screen reader user meets.** In the main window, settings, a server's window, the links list and the people list, each box must have a label just before it that names it. Every label, checkbox and button must have an Alt key, and no Alt key may be used twice in one window. In settings, every checkbox must change exactly one setting, every on/off setting must have a checkbox, and pressing OK must keep every setting. A server's window must keep every detail of a server, and every problem it can report must point at a box that exists.
- **Awkward input everywhere.** About 23,500 inputs each run: every server event with every number of odd parameters, from every kind of sender, both signed in and still signing in. Then every server command in every state, every script command and function, every script event, and every setting and server detail in a damaged settings file. Random server lines, scripts and settings files are thrown in as well, always the same ones, so a failure happens again the same way. What is sent must never contain a line break, so one command can never become two.
- **Checked by breaking things on purpose.** I broke the program 13 ways, one at a time: an unbound menu item, a mis-wired shortcut, a checkbox not read back, a box not read back, a repeated Alt key, a box with no label, a crashing command, a missing check on a server line, and others. The new tests caught 12. The one they missed changed no behaviour.
- **Three small bugs they found, now fixed:**
  - A script passing only spaces to a server command, such as `join` followed by a space, crashed that command. Now it is treated as no argument, and you hear how to use the command.
  - A number too big to hold, such as `1e999`, given to `$left`, `$int`, a timer and similar, made an error appear in the program's log. Now the script is told it is not a number, like other script mistakes.
  - The NUL character, which a script's `$chr(0)` can produce, was sent to the server. IRC does not allow it, and some servers cut the line short there. Now it is left out.
- The tests take about 3 seconds more. Nothing else about the program changed.

**Your checklist** (all passed)

- [x] The program starts, connects and chats as in version 33.
- [x] A script with `alias big echo -a $int(1e999)` says "Script error in big.mrc line 1: $int needs a number" when you type `/big`, and NVDA reads it.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 33: privacy extras

- **Connect through Tor or another proxy.** Each server's settings have a new box, "Proxy, blank for none" (Alt+X). Type `tor` for Tor running on this computer (port 9050), or `socks5://127.0.0.1:9150` for Tor Browser's own, or a SOCKS5 or web proxy such as `socks5://host:port` or `http://host:port`. The connecting message says which, for example "Connecting to irc.libera.chat, through Tor...".
- **Nothing leaks around the proxy.** The server's name is handed to the proxy to look up, never looked up on this computer. The connection is still made secure all the way to the server and its certificate is still checked, so the proxy cannot read your messages or password.
- **Problems are said plainly:** a proxy written wrongly is refused when you press OK, with the box focused; if Tor is not running you hear "Tor did not answer... Check that Tor is running."; and a proxy that refuses says why. Proxies that need a login are not supported, so no proxy password is ever saved.
- **Scripts ask before sending raw lines.** A line a script sends with `raw` or `quote` goes to the server as it is, and can do anything your connection can. Now the first time each script tries, you are asked, and shown the line. Yes is remembered for that script; No blocks its raw lines until the program restarts. Ordinary script commands, such as msg, mode or kick, do not ask.
- **`/scriptraw`** lists the scripts you allowed, and **`/scriptraw forget name`** takes it back. Settings has "Scripts must ask before sending lines straight to the server" (Alt+H), on by default.
- Tested with 31 new automatic tests, and for real: the program's own connecting code went through a working SOCKS proxy and a web proxy on this computer to a secure test server, with the certificate checked, and the proxies were handed the server's name, not a looked-up address; with `tor` set and no Tor running, the message above was heard. In the real window, a script's raw line asked once, then was sent, and `/scriptraw` listed and forgot it.

**Your checklist** (all passed)

- [x] The server window reads the new proxy box with NVDA, and Alt+X goes to it.
- [x] Typing `socks5://127.0.0.1` (no port) and pressing OK says to put the port at the end, and leaves you in the proxy box.
- [x] With the proxy set to `tor` and Tor not running, connecting says "Tor did not answer" and to check that Tor is running. (If you have Tor, or Tor Browser with `socks5://127.0.0.1:9150`, connecting works through it.)
- [x] A script with `alias rawtest raw PING :hello` asks you when you type `/rawtest`, and NVDA reads the question.
- [x] `/scriptraw` lists the script after you say Yes, and `/scriptraw forget` and its name makes it ask again.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 32: finding things again

- **Search the messages.** **Control+F** asks what to find and goes to the newest line before where you are that has it, moving you to the message list and reading the line. **F3** finds the next older match and **Shift+F3** the next newer one. When it reaches the end it starts again from the other end and says so. Capitals do not matter. **`/find text`** does the same as Control+F.
- **When did that arrive?** **Control+T** says when the line you are on arrived, and how long ago, for example "Arrived at 14:05:32, 3 minutes ago." That is the line chosen in the message list if you are there, or else the line you last stepped to with Control and the arrow keys, or else the newest line.
- **The time on each line,** if you want it: settings has "Show the time on each message" (Alt+G). The time goes in front of the line in the message list, but is never spoken. Off by default.
- **Chat logs,** if you want them: settings has "Keep chat logs" (Alt+K). Off by default. Each channel and private conversation gets one text file a day in the logs folder inside your SimpleIRC folder, for example `logs\Libera\#python 2026-12-05.txt`, with the time on each line. Messages, actions, channel notices, topic changes and your own messages are kept; joins and leaves are not. Conversations with services such as NickServ are never logged, as what you send them can be a password. If a log cannot be written, you hear that once.
- **`/logs`**, or **Open chat logs folder** in the File menu, opens the logs folder.
- Tested with 20 new automatic tests, and in the real window: the times on each line, `/find` with F3 and Shift+F3 landing on the right line with the message list focused, Control+T, `/logs`, and the log files each channel and conversation produced.

**Your checklist** (all passed)

- [x] Control+F, then type a word someone said: you land on that line in the message list and NVDA reads it. F3 and Shift+F3 move to the other matches.
- [x] Control+T in the typing box says when the newest line arrived; in the message list it says when the chosen line did.
- [x] With "Show the time on each message" ticked, new lines show the time in the list, but NVDA does not speak it when they arrive.
- [x] With "Keep chat logs" ticked, chat in a channel, then type `/logs`: the folder opens, and the channel's file for today has the messages.
- [x] `/msg NickServ` something, then check that the logs folder has no NickServ file.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 31: choosing what you hear

- **Your own mention words.** Settings has a new box, "Other words that count as mentions" (Alt+N). Put in words separated by commas, such as your real name or a project you follow. A message with one of them counts as a mention, just like your nickname: it plays the mention sound, is spoken in quiet mode, and Control+0 repeats it. Only whole words count, and capitals do not matter.
- **Choose what is spoken in each channel or conversation.** Type **`/speak mentions`** in a busy channel to hear only messages that mention you there, **`/speak off`** to hear nothing from it, and **`/speak all`** to hear everything again. **`/speak`** on its own says which it is. Messages are still shown and counted as unread either way; only the speech and sounds stop. The choice is saved, for that channel on that server, and private conversations work the same way. What you do yourself, such as joining or leaving, is still spoken.
- **Control+J reads what you missed.** It now says the new messages as well as how many, for example "Now talking in #python. It had 2 new: bob: hello. eve: anyone here?". When there were more than 5, it reads the latest 5 and says so.
- Tested with 18 new automatic tests, and in the real window: `/speak` with each choice, saved and read back from the settings file, and the new settings box with NVDA's name for it.

**Your checklist** (all passed)

- [x] In settings, Alt+N goes to the new mention words box and NVDA reads its label.
- [x] With a word in that box, a message containing it plays the mention sound and is spoken in quiet mode.
- [x] `/speak mentions` in a busy channel silences ordinary messages there but still speaks one that mentions you; other channels are unaffected.
- [x] `/speak off`, then `/speak` on its own, says "Nothing in ... is spoken."; after restarting the program it is still off, and `/speak all` brings speech back.
- [x] Have someone send two messages in another channel: Control+J takes you there and reads them.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 30: signing in with a certificate

- **Sign in without sending a password.** Each server's settings have a new box, "Certificate file for signing in without a password" (Alt+F), with a Browse button (Alt+B). The file holds your certificate and its private key. Once your account knows the certificate, the program signs you in with it by itself, and no password is sent at all (SASL EXTERNAL, often called CertFP).
- **Your password still works as a back-up.** If you have both, the certificate is tried first. If the server does not accept it (for example, before you have added it to your account), you hear that, and the password is used instead.
- **Problems are said plainly:** a file that is missing, does not hold both a certificate and its key, or has a key locked with a password is refused when you press OK in the server window, and again when connecting if the file has moved since.
- **`/fingerprint`** puts your certificate's fingerprints in the message list and copies the SHA-512 one, for networks that ask you to register it.
- **A wrong label is fixed.** The server window still said the password was "saved as plain text"; since version 23 it has been locked to your Windows account, and the label now says so.
- Left out on purpose: strict transport security (STS). It stops a program falling back to an insecure connection, and this program only ever connects securely, so it would protect nothing. The warning when a server does not support signing in was already there.
- Tested with 16 new automatic tests, using throwaway certificates kept with the tests, and for real against a secure server on this computer that asks for a certificate and checks its fingerprint: a registered certificate signs in; an unregistered one falls back to the password; without a password you hear the certificate may not be added yet; and a missing file is explained.

**Making a certificate and adding it to Libera.Chat** (OpenSSL comes with Git for Windows):

1. In PowerShell: `& "C:\Program Files\Git\usr\bin\openssl.exe" req -x509 -newkey rsa:4096 -sha256 -days 1096 -nodes -keyout libera.pem -out libera.pem -subj "/CN=Apple"`. This makes libera.pem in the current folder. Keep it private: it is like a password.
2. In Simple IRC, edit your Libera server, choose libera.pem as its certificate file, and keep your password there too for now.
3. Reconnect. You are signed in with your password, as the certificate is not known yet.
4. Type `/msg NickServ CERT ADD`. From the next connection on, the certificate signs you in.

**Your checklist** (all passed)

- [x] The server window reads the new certificate box and Browse button well with NVDA, and the password label says it is locked to your Windows account.
- [x] Choosing a file that is not a certificate gives a clear message when you press OK.
- [x] With a certificate on Libera.Chat, steps 1 to 4 above end with "Signed in with your certificate." when you reconnect.
- [x] `/fingerprint` says the fingerprints are in the message list.
- [x] Connecting with just a password works as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 29: clearer security

- **Certificate problems in plain words.** When a server's security certificate is not right, the program has always refused to connect, but you heard OpenSSL's own text, such as "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed". Now you hear what is wrong: the certificate has expired, is not valid yet (check your computer's clock), is for a different name (check the address), is self-signed, or is not from an authority your computer trusts. It also says the connection was refused to keep your password and messages safe.
- **A port that is not secure** (often 6667) now says so, and that secure IRC is usually on port 6697, instead of "wrong version number".
- **You can stop telling people which client you use.** Other IRC programs can ask yours which client and version you use, and your time (CTCP requests). A new checkbox in settings, "Tell people who ask which client you use, and your time" (Alt+T), turns the answers off. It is on by default, as before. When it is off, you still see that someone asked.
- **No chat text in the connection log.** If a line from the server could not be handled, the log kept a copy of the whole line, which could be someone's message. Now it records only the kind of line and its length.
- Tested with 10 new automatic tests, and against real certificates made for the test: a valid one connects, and an expired one, one for another name, a self-signed one and a port that is not secure each give the right message.

**Your checklist** (all passed)

- [x] In settings, Alt+T reaches the new checkbox, and NVDA reads it.
- [x] With it off, have someone ask your version (in many clients, /ctcp Apple version): you hear nothing and they get no answer; the message list says they asked.
- [x] Everything connects as before.
- [x] Optional: edit a server's port to 6667 and connect. You hear that it is not a secure port. Put it back afterwards.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 28: everyday basics

The things most IRC users expect, which were missing.

- **Who is in a channel.** **Control+N** opens the names list for the channel you are talking in, operators first. Each name is read first, then its rank as a word ("carol, voice"), so typing a letter jumps to a name. Enter puts the name in the typing box; there are also buttons to talk privately and to ask who they are. **`/names`** says the list instead. The list follows joins, leaves, kicks, quits, nickname changes and operator changes.
- **Private conversations.** **`/query name`** (or `/query name message`) talks privately with someone: what you type goes to them. When someone sends you a private message, a conversation with them opens by itself. `/channel` switches between channels and conversations, `/channels` lists both, and **`/close`** ends a conversation. If you reconnect, you carry on in the same conversation.
- **Unread messages.** **Control+U** (or **`/unread`**) says which channels and conversations have new messages and how many mention you. **Control+J** goes to the first, mentions first, switching server if needed.
- **Typing help.** In the typing box, **Up** and **Down** bring back what you typed before (the last 100 lines, forgotten when you close the program). **Tab** finishes the name of someone in the channel, and pressing it again goes on to the next match; NVDA says the name. Tab still moves to the next control when there is nothing to finish, and Shift+Tab always moves back.
- **New commands:** `/topic` (and `/topic text` to change it), `/whois name` (the reply is read as one message), `/away reason` and `/away` on its own to come back, `/notice name message`, `/invite name`, `/mode` (and `/mode +o name`), and `/raw` or `/quote` to send a line to the server as it is.
- **Now shown:** topic changes, mode changes, someone being away when you message them (spoken only when their away message is new), and the replies to the commands above.
- Tested with 28 new automatic tests, and in the real window against a test server: every new command, the names list, Control+U and Control+J with a real unread message, and Up, Down and Tab in the typing box. That found two bugs, both fixed before release: on servers that use ! as a rank, names with it were dropped from the list; and Tab could bring back an old name after the box had been changed another way.

**Your checklist** (all passed)

- [x] Control+N in a channel: the list reads well with NVDA, and Enter puts the name in the typing box.
- [x] Type the start of someone's name and press Tab: NVDA says the name. Tab again goes on to the next one. Tab in an empty box still moves to the next control.
- [x] Up and Down in the typing box bring back what you typed.
- [x] `/query name hello`, then type a reply: it goes to them. `/close` brings you back to the channel.
- [x] Have someone message you in another channel: Control+U says so, and Control+J takes you there.
- [x] `/whois`, `/topic` and `/away` each give a clear spoken reply.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 27: a fix from a second audit

A second audit threw tens of thousands of random and hostile inputs at everything that reads outside data (lines from the server, typed commands, scripts, and the settings file), then read the connecting, reconnecting and message code by hand. It found one bug.

- **Text with half a character in it is now sent, not lost.** A broken paste, or a script using `$chr(55296)`, can produce half of a character, which cannot be sent. Sent with a script's `/raw`, the whole line was silently lost; sent as a message, you heard a confusing script error. Now any such half character is sent as ?, and the rest of the line goes as normal.
- **`$chr` refuses the numbers 55296 to 57343,** which are only halves of a character, and says so, like other script mistakes.
- Tested with two new automatic tests, both seen failing before the fix.
- Nothing else was found. Server lines, typed commands and the settings file survived every random input, and every setting came out valid.

**Your checklist** (all passed)

- [x] Chatting, `/me` and `/msg` work as in version 26.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 26: fixes from an audit

An audit of versions 22 to 25 found three gaps. Nothing else was broken: every command and shortcut was driven in the real window, and all the checks passed.

- **The flood guard now has a limit.** It held back any number of lines, so a script gone wrong could queue thousands, taking hours to send. Now at most 100 lines wait, about three minutes' worth. Past that the rest are not sent, and NVDA says so once and suggests /timers off.
- **`/ignore` with a server's name is refused.** `/ignore irc.libera.chat` would have hidden the server's own notices, which should never be hidden. The program now says that is a server, and a server is never ignored even if its name gets onto the list another way.
- **`/ignore bob!*@*`** (the way some other IRC programs write it) used to be accepted but never matched anyone. It now asks for just the nickname.
- Tested with two new automatic tests, and a deliberate breakage check proving the limit's test catches a missing limit.

**Your checklist** (all passed)

- [x] `/ignore irc.libera.chat` says it is a server, and `/ignore bob!*@*` asks for just the nickname.
- [x] `/ignore` and `/unignore` with a plain name still work as in version 25.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 25: an ignore list

- **`/ignore name`** stops someone who is spamming or bothering you. Nothing they send is shown or spoken: channel messages, private messages, actions, notices and invites. Scripts do not see their messages, and the program does not answer their CTCP requests (like asking which client you use).
- **`/unignore name`** lets them back. **`/ignore`** on its own says who you are ignoring.
- Your list is saved, and works on every server.
- Names match the way IRC servers compare them, so capital letters do not matter. A name copied from the names list with @ or + in front works too.
- You still hear when an ignored person joins or leaves, so you know who is in the channel. If they change their nickname, the new one is not ignored, so ignore that one too.
- You cannot ignore yourself, and the server's own notices are never hidden.
- Tested with 12 new automatic tests: every kind of message from an ignored person is hidden, other people are not affected, the commands, and saving the list.

**Your checklist** (all passed)

- [x] `/ignore name` for someone in a channel: NVDA confirms, and their next messages are neither shown nor spoken.
- [x] Other people's messages still come through as normal.
- [x] `/ignore` on its own reads the list.
- [x] `/unignore name`: their messages come through again.
- [x] Close and start the program again: the list is remembered.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 24: three more safety layers

- **Flood guard.** Servers cut off anyone who sends too many lines too fast, and a big paste or a script gone wrong could do that. Now up to 5 lines go straight away (fewer in the first few seconds after connecting, since signing in and joining use some), then one every 2 seconds, always in order. If 5 or more lines are waiting, NVDA says "Sending slowly so the server does not cut you off", and the list says when they have all gone. Answering the server, its "are you there?", and saying goodbye never wait. Signing in is not slowed down. If you disconnect while lines are waiting, you are told how many were not sent.
- **Hidden characters are taken out** of everything people send, nicknames included. These are characters you cannot see: zero-width spaces, marks that flip text right to left (which can make a file called "photo" then "gnp.exe" show as "photo.exe.png"), invisible tag characters, and stray control characters. They can be used to fake a name, hide a word from a mention, or make NVDA read nonsense. Ordinary letters in any language, accents and emoji are left alone.
- **Lookalike links are warned about.** Some letters from other alphabets look exactly like ordinary ones, so a fake "paypal.com" can be spelt with a Russian a. When you open a link like that, a warning first gives its real address (starting xn--) and asks whether to open it anyway, with No as the default. Copying such a link says the real address too. Ordinary links open as before. Real sites in other languages, such as a German one with an umlaut, get the warning too, so read the address and decide.
- Found while adding the flood guard: the program's own "are you there?" check could have waited behind a long paste, so a healthy connection could be taken for a dead one. It never waits now.
- Tested with 16 new automatic tests: 8 for the flood guard against a fake server and with a pretend clock, 3 for hidden characters, and 5 for lookalike links.

**Your checklist** (all passed)

- [x] Paste 10 or more lines into the typing box and press Enter: NVDA says "Sending slowly...", the lines arrive in order a couple of seconds apart, and you are not cut off.
- [x] Typing normally feels exactly as before: no delay.
- [x] Open a lookalike link (ask someone to post https://pаypal.com, or paste it yourself): a "Lookalike address" warning comes up with the real address, and No is the default.
- [x] Ordinary links still open straight away from Control+L.
- [x] Chat in general reads as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 23: saved passwords are locked

- Server passwords used to be saved as plain text in settings.json, so anyone who could open that file could read them. They are now locked by Windows before they are saved.
- Only you, signed in to Windows on this computer, can unlock them. A copy of settings.json taken to another computer, or opened by another Windows account, does not give the password away. There is no new password to remember.
- Nothing changes when you use the program: you type your password in the settings window as before, and signing in works the same.
- A password saved by an earlier version is locked as soon as this version starts.
- If a saved password cannot be unlocked, for example after copying your settings to a new computer, the program tells you when it starts, and you type the password again in the settings window.
- One thing to know: if you go back to an older version after this, it cannot read the locked password, so you would need to type it again there.
- Tested with six new automatic tests: the password is never in the file as plain text, old plain passwords are locked, a password locked elsewhere is dropped with a message, and damaged values are ignored.

**Your checklist** (all passed)

- [x] Start the program: it connects and signs in to your server as before.
- [x] Open settings.json in the SimpleIRC folder (in AppData, Roaming): your password is not in it; there is a long "password_locked" value starting "dpapi:" instead.
- [x] Change the password in the settings window, press OK, restart: you still sign in.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 22: quiet mode and your own messages

- A new setting in the settings window (Control+comma), under "Speak your own messages": **"Quiet mode also silences your own messages"**, Alt+A.
- It is off to start with, so nothing changes from version 21: with quiet mode on, your own messages are still spoken if "Speak your own messages" is on.
- Tick it, and quiet mode silences your own messages too, the same as ordinary chat. Turn quiet mode off and they are spoken again.
- It only matters when both quiet mode and "Speak your own messages" are on. Your choice is saved.
- Tested with two new automatic tests, and the settings-window test now checks this setting is handed back too.

**Your checklist** (all passed)

- [x] In the settings window, Alt+A ticks "Quiet mode also silences your own messages", and NVDA reads it.
- [x] With quiet mode and "Speak your own messages" on, and the new box off, your messages are still spoken.
- [x] With the new box ticked, your messages are silent in quiet mode, but a mention from someone else is still spoken.
- [x] Turn quiet mode off: your messages are spoken again.
- [x] Close and start the program again: the box is remembered.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 21: speaking your own messages

- You can now have your own messages spoken as you send them: what you type in the channel, `/msg`, and `/me`. It is off to start with, so nothing changes unless you turn it on.
- Three ways to turn it on or off, and all three stay in step:
  - **Alt+W** ticks the new "Speak your own messages" checkbox in the main window, under "Speak new messages". NVDA reads whether it is checked.
  - **`/speakown`** switches it, and says which way it went. `/speakown on` and `/speakown off` set it either way.
  - The same checkbox is in the settings window (Control+comma), also Alt+W there.
- Your choice is saved, so it is the same next time you start the program.
- Your own messages are spoken with no sound, and they are not counted as chat, so Control+Left and Right, Control+1 to 9 and Control+0 still only bring up other people's messages.
- "Speak new messages" (Alt+S) still silences everything, your own messages included.
- Messages that a script sends for you are not spoken, so an auto-reply script does not talk over you. Its echo command can still speak.
- Found while adding it: pressing OK in the settings window built the settings from only the boxes it shows, so any setting it did not show was reset. It now starts from your current settings, and a test checks that pressing OK keeps every setting.
- Tested with nine new automatic tests, including one that flips every setting and checks the settings window hands them all back.

**Your checklist** (all passed)

- [x] With "Speak your own messages" off (the start), sending a message is silent, as in version 20.
- [x] Alt+W ticks the box, NVDA says it is checked, and your next message is read as "You: ..." with no sound.
- [x] `/speakown` says "Your own messages will not be spoken." and the box is unticked; `/speakown` again turns it back on.
- [x] `/msg name text` and `/me action` are spoken too when it is on.
- [x] Close and start the program again: the choice is remembered.
- [x] In the settings window the box matches, and changing it there changes the main window's box after OK.
- [x] With Alt+S (Speak new messages) off, nothing is spoken, your own messages included.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 5 December 2026, and every item passed.

## Added in test version 20: rebuilt inside, and the problems a fresh review found

This version is mostly about the inside of the program: the code was modernised in steps, with tests written first so nothing you rely on would change by accident. Then a fresh review read every file looking for problems, and they were fixed. Your settings, sounds, scripts and keys all carry over.

**What you will notice**

- **Colour and bold codes are no longer read out.** NVDA used to read things like "04,01" in coloured messages from bots and some people. Colour, bold, italic, underline and the other codes are now taken out of everything shown and spoken: chat, actions, notices, topics and kick reasons. Scripts still see the text exactly as it was sent.
- **Mentions only count your nickname as a whole word.** With the nickname Apple, "apple: hi" and "hi Apple!" are mentions, but "pineapple" and "apples" are not, so ordinary chat no longer plays the mention sound or slips past quiet mode.
- **You hear why a server shut you out.** If the server refuses you, for example because of a ban, it now says "The server closed the connection:" and the reason, instead of "Could not reach the server". If it throws you out after you have signed in, you hear "Disconnected. The server said:" and the reason. If it hangs up before you are signed in, it says so.
- **Your nickname is the one the server gave you.** Some servers shorten a nickname that is too long, and the program now uses the one the server says. If such a server says your nickname is taken, it tries a number on the end (Appl2) instead of adding _ for ever. If a nickname is not allowed at all, you get a guest nickname so you can still get in and change it.
- **Long messages are sent in full.** A message too long for one IRC line was cut off by the server, while your own screen showed all of it. It is now sent as several lines, split between words.
- **Script timers can be stopped.** Type `/timers` to hear how many are running, and `/timers off` to stop them all. Unloading or reloading a script now stops its timers too; before, they carried on.
- **Timers keep working after /disconnect and /connect.** They used to stay with the old, closed connection.
- **The Messages list stops growing at 5,000 lines.** The oldest 1,000 go all at once, and the line you are on stays chosen. The review keys (Control+Up and Down) were already limited and are unchanged.
- **Damaged files are kept, not lost.** If settings.json is damaged, the default settings are used, you are told, and the damaged file is kept as settings.broken.json, so your servers can still be found in it. Script variables now get the same care (script_vars.broken.json). Before, a damaged file was silently replaced the next time anything was saved.
- **Saving cannot leave a half-written file.** Settings and script variables are written to a temporary file first, which then replaces the old one, so if the computer stops in the middle, the old file is still whole.
- **Bold and colour codes in chat no longer break scripts.** A script that repeated someone's message turned their bold and colour codes into % and $ signs, and in a timer someone's text could even run as part of the script. Both are fixed.
- **Your goodbye reaches the server.** Closing the window or disconnecting sometimes lost the QUIT message on Windows. It now waits up to three seconds for the goodbye to go through.
- **/help** now mentions /timers off, and that /help says it all again.

**Fixed so they cannot happen**

- One badly formed line from a server used to stop that server's connection for good. It is now skipped and noted.
- `/nick` with a nickname someone else has renamed you to Apple_. You now keep your nickname and are told it is taken.
- Asking to reconnect while the program was still connecting was lost. It now stops that attempt and starts again with your new settings.
- A script can no longer freeze the program or run out of memory: huge `$str` counts, wildcard patterns typed in chat, very deep `$calc` sums, and timer waits too long for Windows are all handled. A script that hits an unexpected problem is stopped and reported, and other scripts carry on.
- A script can no longer be made to play a sound from another computer (a network path), which could have sent your Windows sign-in details to that computer.
- A script's join, part and nick now count towards the same speed limit as everything else a script sends, and join and part take one channel at a time, so text from chat cannot make you leave every channel.

**Under the hood**

- The program is now a Python package in src\simple_irc, in five folders: protocol, network, ui, scripting and settings. Run it as before with `python main.py`. It needs Python 3.12 or newer.
- All servers share one background network thread (asyncio) instead of one thread each.
- The connection log's older half is now called connection.log.1 instead of connection.log.old.
- 253 automatic tests cover reading IRC, every server event, commands, signing in, scripts, settings, links, and connecting against a fake IRC server, plus checks that every part is joined up. `python check.py` runs them along with the style and type checks.
- Checked by running the real window against a fake IRC server, and by recording exactly what it handed to the speech library and which sounds it played, scene by scene. That found one more gap, now fixed: being thrown out after signing in did not say why.

**Your checklist**

Things only you can check, because they need NVDA, your ears, your keyboard or a real server. You worked through all of them with NVDA, and every one passed:

- [x] A coloured or bold message (many bots use them) is read without numbers or odd symbols.
- [x] A message with your nickname as a word plays the mention sound. One where it is only inside a longer word, like "pineapple" for Apple, plays the ordinary message sound.
- [x] With quiet mode on, ordinary chat stays quiet but a mention is still spoken.
- [x] Control+1 repeats the newest message, and Control+0 the last mention.
- [x] A very long message arrives whole for someone else in the channel, as two or more lines.
- [x] On a real server such as Libera.Chat: connecting, signing in with your password, and joining a channel that needs you signed in.
- [x] Changing nickname with /nick, including to one that is taken.
- [x] Closing the window: other people see your goodbye (quit) message.
- [x] `/timers` and `/timers off` with a script that uses a timer.
- [x] After a long session the Messages list still moves quickly, and your place in it stays put when old lines are removed.
- [x] Control+L, then Enter, copies the link; Control+Shift+C copies the newest.
- [x] Everything from version 19 you rely on still sounds and works the same.

- Status: you confirmed it worked. You tested the whole checklist above with NVDA on 5 December 2026, including connecting and signing in on a real server, and every item passed.

## Added in test version 19: bringing up, copying and opening links

- Every web address that other people post is now remembered, newest first, up to 200. That covers channel messages, private messages, actions, notices from people, and channel topics. A link that comes up again moves to the top with its newest sender, so the list stays short. Your own messages, server notices, and CTCP requests are not collected.
- **Control+L** opens a Links window. Each entry reads who posted it, where, and when, then the address, for example "bob in #python, 13:59: https://example.com". With several servers, the server's name comes first. The newest is already selected. **Copy link** is the default button, so pressing Enter copies it. There is also an Open in browser button and a Close button.
- **Control+Shift+C** copies the newest link straight away, without opening anything, and says which site it was.
- New commands: `/links` (same as Control+L), `/copylink 2` to copy the second newest, and `/openlink 2` to open it. With no number they use the newest. A bad number says how many links there are.
- Opening a link is always your choice, never automatic. Only ordinary http and https web pages are ever opened. It says which site it is opening, which helps spot a link that is not what it claims to be.
- The link finder handles things that trip simple versions up: a full stop or comma or exclamation mark after a link is not part of it, brackets around a link are left off, but brackets that are part of the address (such as a Wikipedia page) are kept, bold and colour codes are ignored, and addresses starting www. get https:// added. Email addresses, file names, and ftp, file, and javascript addresses are not treated as links.
- Tested with 24 tricky links, links from real servers, the clipboard being busy, the copy and open commands, and the Links window run through a stand-in for the window system.
- Known limits: a link needs to start with http://, https://, or www. A bare address like example.com is not recognised, because that would catch ordinary words. The list is only kept while the program is running. The real clipboard and the real window could not be tried here, so those are for you to check.
- Status: not yet confirmed on your machine.

## Added in test version 18: signing in, CTCP replies, and a text fix

This version came from asking why the program does its own networking and not use an existing IRC library. Version 2 chose that because it needed nothing extra to install, but the choice was never put to you, and some things a library would do were missing. This version adds the ones that matter most, and fixes a bug found while looking.

- **Signing in to your account (SASL).** Each server can now have a login name and a password. When it connects, the program signs in first, and only then joins your channels, so channels that need you to be signed in will let you in. A server with no password connects exactly as before.
- If a server offers no sign in, or refuses it, or you type the wrong password, you hear why, and you still connect as a guest. If a server never answers, it gives up after 20 seconds and carries on. It signs in again every time it reconnects.
- The password is stored as plain text in your settings file, the same way mIRC did, and the box in the settings window hides what you type. It is never shown in lists, spoken, written to the connection log, or readable by scripts. Only save it on a computer you trust.
- If you change a password on a server that is connected, you are told it will be used the next time it connects, and you are not disconnected.
- **CTCP replies.** When someone asks which client you use, or pings you, it now answers (version, ping, time, and client details), a few times at most in any ten seconds so nobody can use you to flood a server. These appear quietly in the list, are never spoken, and do not count as chat, so scripts are not triggered by them. Unknown requests, including file offers, are noted and never acted on.
- **Text fix.** A letter with an accent, or an emoji, could be broken into two question-mark symbols if it was split between two network packets. Text is now put back together before it is read. Text from older programs that is not UTF-8 is read correctly too, so "café" no longer arrives with a broken letter.
- Found by testing: the fake-server test for signing in covers a normal server, a server whose capability list arrives in two parts, one with no sign in, one that only offers a kind we cannot do, one that refuses, one that rejects the password, an old server that does not know the command, and a broken server that never answers. It also checks passwords of different lengths, including exactly the length that needs a special extra message.
- Two new files, sasl_login.py and ctcp.py. Existing settings files from versions 16 and 17 load fine.
- Status: not yet confirmed on your machine, and signing in has not been tried against a real server such as Libera.Chat. That is the one to try first.

## Added in test version 17: several servers at once

- You can now be connected to more than one IRC server at the same time. Each server has its own nickname, its own channels, its own current channel, and its own automatic reconnecting. A problem with one server never affects another.
- In settings (Control+comma), the four server boxes became a Servers list with Add, Edit, and Remove. Each server has a name, an address, a port, a nickname, the channels to join, and a "connect when the program starts" choice.
- Your old settings carry over: the single server you had becomes the first one in the list, named from its address (irc.oftc.net becomes Oftc).
- Typing and commands such as /join, /part, and /nick go to the server you are on. New commands: `/servers` lists them and whether each is connected, `/server name` switches (the start of the name is enough), `/connect` and `/disconnect` start and stop one, and `/reconnect` applies to the server you are on.
- Control+Page Down and Control+Page Up go to the next and previous server, and say where you are now.
- With more than one server, every message starts with that server's name, for example "Libera, linux, bob: hello". With one server nothing changes, so it sounds exactly as before. Control+1 to 9, the review buffer, and the sounds all work across servers.
- A mention is judged by the nickname you have on the server it came from.
- Changes in settings take effect straight away: a new server connects, a removed one is disconnected with a goodbye, and changing a server's address reconnects it.
- Scripts know which server an event came from. A script's replies go back to that same server, a timer keeps sending to the server it was started on, and there is a new `$network` identifier that gives the server's name. `$me` and `$server` follow the server too.
- The connection log now puts the server's name on every line.
- Under the hood, everything that belongs to one server moved into a new ServerConnection class, so the main window only keeps a list of them. Four new files: server_connection.py, connection_commands.py, servers_support.py, and server_dialog.py. The README lists them.
- Found and fixed during testing: a migrated server was being named after the default server (Libera) instead of its own address.
- Tested against two and then three fake IRC servers at once, covering labels, switching, one server dropping or going silent while another stays healthy, disconnecting and reconnecting, adding and removing servers while running, and scripts and timers across servers. The settings windows and the main window were run through a stand-in for the window system.
- Status: not yet confirmed on your machine. The real window itself could not be run here, so how the new Servers list and Add and Edit windows sound with NVDA is for you to check.

## Added in test version 16: the code split into separate files

- The program was one file of about 2,600 lines. It is now 19 smaller files, each with one job, so it is easier to find and change things. A README.txt in the folder lists what each file does.
- Nothing about how the program works changed. The only differences are that speech, sounds, and the window title each now live in their own file.
- The version number is now kept in one place (app_info.py) instead of being typed into the window title by hand.
- It now comes as a folder (in a zip file) instead of a single file. Run it with `python main.py`.
- Your settings, sounds, and scripts are in the same place as before, so nothing needs moving.
- Checked by comparing all 175 functions with the original: none were lost or duplicated, and exactly six differ, which are the speech, sound, and title spots. Then every earlier test was re-run against the new files, and the original and the split version produced identical results.
- Status: not yet confirmed on your machine.

## Added in test version 15: mIRC-style extension scripts

- Runs a useful part of the mIRC scripting language from .mrc files in the scripts folder inside SimpleIRC.
- Supported: aliases (your own commands), events (text, action, notice, join, part, kick, invite, quit, nick, connect, disconnect, start, and input), if, elseif, else, while, % variables that are remembered between sessions, about 40 $identifiers, timers, and common commands such as msg, me, notice, join, part, kick, mode, and echo.
- Two additions for screen reader users: `speak` to have NVDA say something, and `splay` to play a sound.
- Safety: there are no commands to run programs or read and write files. Chat text from other people is never run as script. Sending is limited to 8 messages per 5 seconds, and runaway loops are stopped.
- Not supported yet: variable names built with `[ $+ [ ... ] ]`, `goto`, user lists such as `$nick(#chan, 1)`, menus, dialogs, and file commands. Unsupported things are reported with the line number, not silently skipped.
- Commands: /scripts, /load, /unload, /reload. A File menu item opens the scripts folder. A settings checkbox turns scripts off completely.
- A switched-off example.txt is created in the scripts folder. Rename it to example.mrc to try it.
- Found and fixed during testing: switches with numbers, like `set -u60`, were not understood, and indirect variable names failed silently instead of giving an error.
- Status: not yet confirmed on your machine.

## Added in test version 14: kicks and joining

- When someone else is kicked, it announces who was kicked, by whom, and why.
- When you are kicked, it says so with the falling sound, removes the channel from your list, and moves you to another channel if you were typing there. It does not rejoin by itself.
- If a join fails, it says why in plain words: invite only, banned, wrong key, channel full, and so on.
- Invitations are announced, with a reminder of the /join command.
- New commands: /kick name reason, and /join channel key for channels with a password.
- Status: not yet confirmed on your machine.

## Added in test version 13: noticing a dead connection

- Fixes the problem you reported with reconnecting. When Wi-Fi drops, the connection does not close, it just goes silent, and versions 11 and 12 waited five minutes before noticing. My tests had only used a server that hung up politely, so I missed this.
- Now it checks every 10 seconds, asks the server "are you there?" after 45 quiet seconds, and treats the connection as dead after 90.
- A line in the list gives the reason for a disconnect, such as "no reply from the server for 90 seconds".
- A connection log (connection.log, in the SimpleIRC folder) records every connection attempt, error, and disconnect, so problems can be diagnosed.
- Tested against a server that goes completely silent without closing. A healthy but quiet server is not wrongly dropped.
- Status: not yet confirmed on your machine with a real Wi-Fi drop.

## Added in test version 12: sounds and quiet mode

- Short tones for each event: a tick for a channel message, two rising notes for a mention, beep-beep-high for a private message, a step up for a join, a step down for a leave, three rising notes for connecting, and three falling notes for disconnecting.
- The sounds are created automatically in a sounds folder inside SimpleIRC. If you put your own WAV files there with the same names, they are never overwritten.
- Two new settings: Play sounds, and Quiet mode. Quiet mode speaks only mentions, private messages, and important notices. Ordinary chat and other people's joins still make their sound but stay silent.
- Status: not yet confirmed on your machine.

## Added in test version 11: automatic reconnecting

- If the connection drops, it reconnects by itself, waiting 5, 10, 20, and up to 60 seconds between tries.
- It rejoins your channels and puts you back in the one you were typing to.
- /reconnect connects again straight away.
- If you type while disconnected, it says so, instead of pretending the message was sent.
- Settings changes now apply immediately: a new nickname is sent at once, channels are joined or left live, and a new server reconnects.
- Bugs found and fixed by my own testing before you saw it: a crash when requesting a reconnect (a timing clash between two parts of the program), the wrong channel being restored after a drop, and the client forgetting its channels after a failed attempt.
- Status: you reported it did not work in a real Wi-Fi test. See version 13.

## Added in test version 10: channel labels and server settings

- When you are in more than one channel, each message gets the channel name in front, such as "linux, bob: hello".
- An option to always show the channel name, even with one channel.
- New commands: /channel name to switch which channel you type to, and /channels to list your channels.
- The settings window gained Server, Port, Nickname, and Channels to join, with checks on what you type.
- At this stage, those changes only took effect the next time you started the program.
- Status: not yet confirmed on your machine.

## Added in test version 9: the settings window

- Control+comma, or Alt then File then Settings, or /settings, opens a settings window.
- Switches for the review buffer, the chat-only arrow keys, and the repeat shortcuts.
- Settings are remembered between sessions. They are saved in a file in the SimpleIRC folder inside AppData, and a damaged file safely falls back to the defaults.
- A menu bar was added for the first time.
- The review buffer keeps recording while switched off, so turning it back on still has your history.
- Status: you confirmed it worked.

## Added in test version 8: the hidden review buffer

- A hidden record of everything the client prints, up to 2,000 lines, which does not touch the visible list.
- Control+Up and Control+Down step back and forward through every line.
- Control+Left and Control+Right step through only messages from other people.
- It says "Oldest" or "End of messages" at the ends.
- Trade-off: Control+Left and Control+Right no longer jump by word in the typing box. Version 9 added a way to switch this off.
- Status: not yet confirmed on your machine.

## Added in test version 7: repeating messages

- Control+1 repeats the newest message from someone else, Control+2 the one before, and so on up to Control+9.
- Control+0 repeats the last message that mentioned you, or the last private message.
- These work from anywhere in the window, and even if automatic speech is switched off.
- Status: not yet confirmed on your machine.

## Added in test version 6: typed commands

- Added /join, /part, /nick, /msg, /me, /quit, and /help.
- It now keeps track of which channel you are typing to, and notices when your nickname changes.
- Status: not yet confirmed on your machine.

## Added in test version 5: notices and server messages

- Notices from people and services such as NickServ are now spoken. (They were being added silently.)
- Notices from the server itself go in the list but stay quiet, because there is a burst of them when you connect.
- Private messages now say "Private message from".
- The channel topic is spoken when you join.
- Server error replies, such as "No such channel", are now spoken.
- Status: not yet confirmed on your machine.

## Added in test version 4: no more silent failures

- The window title now shows the version number, so you can tell which file is running.
- Speech is tested when the program starts, and it says out loud whether speech is ready.
- Speech errors are now shown in the list instead of being hidden.
- Status: you confirmed it worked.

## The speech test program (speech_test.py)

- A small separate program made to find out why version 3 was silent.
- Reports step by step whether the speech library loads and finds NVDA.
- Status: you ran it, and it worked and reported NVDA as the speech backend.

## Added in test version 3: speech through NVDA

- Uses the Prism speech library (installed as `prismatoid`) so new messages are spoken by NVDA as they arrive.
- Adds a "Speak new messages" checkbox, reached with Alt+S.
- Your own messages are added to the list but not spoken.
- Your reading place in the list never moves when new lines arrive.
- Status: on your computer it connected but did not speak. The cause was unclear, because this version hid speech errors.

## Added in test version 2: connecting to IRC

- Connects to Libera.Chat securely, as the nickname Apple, and joins ##apple-test.
- Shows channel messages, joins, leaves, quits, actions, and notices in the list.
- Answers the server's ping checks so it stays connected.
- If the nickname is taken, tries Apple_ instead.
- Says goodbye to the server when you close the window.
- Status: you confirmed it worked.

## Added in test version 1: a test window

- A window with a list of messages and a box to type in.
- Alt+M goes to the message list, and Alt+T goes to the typing box.
- Anything you typed was added to the list, to prove NVDA could read it and go back over earlier lines.
- No internet connection yet.
- Status: you confirmed it worked, including Tab and Shift+Tab.
