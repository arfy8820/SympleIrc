# Simple IRC Client: change log

Written 2 December 2026, covering everything from version 1 up to version 19. Version 20 added 5 December 2026, versions 21 to 44, release 1.0 and version 1.1 the same day.

This list goes from oldest to newest. Each version says what changed, and whether you have confirmed it working on your own computer. Where it says "not yet confirmed", it passed my tests, but I could not run it on your machine, so only you can say if it really works.

## Versions

Simple IRC Client is an accessible IRC client for Windows, built for NVDA users. It is written in Python, using wxPython so that NVDA can read its controls. It was built in small steps, and each version is a complete file you can run.

Versions 1 to 8.9 are in CHANGELOG-ARCHIVE.md, word for word. They are all confirmed, and nothing there needs changing, so it is kept out of the way of the newer versions.

### Version 9.0: fake channels left out of the channel list

You found that the channel list on one server showed only 5 channels, all "Fake channel for confusing spambots". Some servers send made-up channels to a new connection, and the real list only after it has been connected a while.

- The channel list (F11) leaves those out and says how many, with a reminder to press Refresh from the server in a minute or two. A list of only fake channels is asked for again next time, not used again.

**Your checklist**

- [x] Connect to that server and press F11 at once: you hear how many fake channels were left out. After a minute or two, Refresh from the server (Alt+R) brings the real list.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

### Version 9.1: security fixes from GitHub issues 1 to 11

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

### Version 9.2: one key for a channel's speech, off and on

You asked for keys to turn speech off and on for each channel. Control+Shift+B already went through everything, mentions and nothing; going back from nothing took two presses.

- **Control+Shift+9**, or `/speak toggle`, turns speech in the channel you are in off, and pressed again puts it back how it was (everything, mentions or friends). Saved per channel, like /speak.

**Your checklist**

- [x] In a busy channel, press Control+Shift+9: you hear that nothing there is spoken, and new messages are silent.
- [x] Press Control+Shift+9 again: speech comes back as it was.
- [x] In another channel, nothing has changed.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

### Version 9.3: security fixes from GitHub issues 16 to 18

You asked me to fix the new issues 16, 17 and 18. Each was checked against the code, and each was real. Fixing 17 turned up a worse mistake of mine from 9.1.

- **Link titles** (#17): the check that keeps titles off your own computer and home network never actually ran in 9.1, because Python replaced it on each connection; the test only checked it on its own. It runs now, and a test fetches from this computer to prove it is refused. The 8 second limit now covers a site's slow first reply too: its connection is cut when time is up.
- **File transfers** (#16): a computer on your own network can take a file you offered only when the person seems to be on it too: the server sees them at a private address or at the same address as you, or the server itself is on your network.
- **Remember what I typed** (#18): every way a line reaches Up and Down (Enter, Control+Enter, Escape clearing, /usethis) now goes through one check, and a test stops a new way being added without it.

**Your checklist**

- [x] With "Remember what I typed" on, in a NickServ window type a line, press Control+Enter, type another and press Enter. Close the program: neither is in settings.json.
- [x] With link titles on, someone posts a normal web link: its title is still said.
- [x] Send a file to someone: it still arrives.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

### Version 9.4: closing the channel list no longer crashes

You found that opening the channel list with its key and closing it with Escape crashed the whole program. I made it happen again in a test: the search timer could go off after the window was gone, and touching the list that was no longer there damaged the program's memory (Windows code 0xc0000374), with no message in the log.

- **The channel list** (F11): both its timers now belong to the window and are stopped before it closes, whether by Escape, Close or joining; and they do nothing once it is closing. 20 rounds of opening and closing it while the list arrives no longer crash.

**Your checklist**

- [x] Press F11, wait a moment, and press Escape: the program keeps running.
- [x] Press F11, type a few letters in the search box, and press Escape at once: the program keeps running.
- [x] Press F11, choose a channel and press Enter: you join it, as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

### Version 9.5: a choice of how often the typing click says the name

You asked why a name such as arfy was said again and again. It was the typing click (Speech tab, Alt+1), which you have on: it says the name each time someone starts typing, and their program says they have stopped whenever they pause or send a message, so a busy person's name comes back nearly every message. You asked for a choice.

- **"Say the name with the typing click"** (Speech tab, Alt+9): every time (as before, and the default), at most once a minute for each person, or never, only the click. The click itself is not changed.

**Your checklist**

- [x] With the typing click on, choose "At most once a minute for each person" (Alt+9): someone typing several messages is named once, and you still hear the click each time.
- [x] Choose "Never, only the click": you hear only the click.
- [x] Choose "Every time": it is as before.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 12 December 2026, and every item passed.

### Version 9.6: the help in a window, line by line

You asked for an easier way to read /help with NVDA. It was read aloud as one paragraph of about 25,000 characters, with no way to move back, skip or search.

- **/help window** shows the help in a window: one sentence a line, read with the arrow keys; a search box (Alt+S) keeps only the lines with every word you type, and the list's label says how many match; Copy (Alt+C) copies the line you are on; Escape closes it. It is also in the actions list (Control+K).
- **"F1 and /help open the help in a window"** (Window tab, Alt+4), off at first: F1 and /help open the window instead of reading it all aloud. Without it, the spoken help ends by mentioning /help window.

**Your checklist**

- [x] Type /help window: the list comes up, and the arrow keys read one sentence at a time.
- [x] Press Alt+S and type "mention": only lines about mentions are left, and Alt+H says how many.
- [x] Press Escape: you are back in the typing box.
- [x] Tick "F1 and /help open the help in a window" (Window tab, Alt+4), and press F1: the window opens.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

### Version 9.7: /motd

You asked for a command that passes /motd straight to the server.

- **/motd** sends MOTD to the server, and the message of the day it sends back is shown and spoken, line by line, ending with "That is the end of the message of the day." /motd and a server's address asks that server. It is in /help, the actions list (Control+K) and the user guide.
- When connecting, the message of the day is still left out, as before. Asking again does not count as connecting, so the friends list is not checked again.
- /raw and /quote, which already sent any line to the server as it is, were missing from the user guide; they are there now.

**Your checklist**

- [x] Type /motd: you hear the server's message of the day, then that it has ended.
- [x] Your friends are not announced again afterwards.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

### Version 9.8: the separate windows as tabs

You asked for tabs for window management. Separate windows (Window tab, Alt+B) already gave each server, channel and private chat its own window, chosen from a list; you asked for real tabs as well.

- **"Show the separate windows as tabs instead of a list"** (Window tab, Alt+5), off at first: the Windows list becomes a row of tabs, which NVDA reads as tabs, with the same names and counts of new messages and mentions. Alt+N goes to them, Left and Right choose a window, Enter goes to the typing box, and Control+Tab and Alt+1 to 9 work as before and move the tabs with them. The tabs' pages are empty and Tab never stops on them. It needs separate windows, and is greyed out in settings without them.

**Your checklist**

- [x] Tick Separate windows (Alt+B) and the new tabs choice (Alt+5) on the Window tab, and press OK: Alt+N reads a tab, such as "All messages, tab, 1 of 4".
- [x] Press Right: the next window is shown, and its tab is read.
- [x] Press Control+Tab in the typing box, then Alt+N: the tab has moved too.
- [x] Untick the tabs choice: the Windows list is back.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

### Version 9.9: Control+F4 closes a tab

You asked for Control+F4 to close tabs.

- **Control+F4, or /closewindow**, closes the window you are in, with separate windows on, tabs or list. A channel you are still in is left first, and its window closes once the server says you have left. A private conversation is ended. All messages and a server's status window stay open, and say so. Without separate windows, it says how to turn them on. It is in /help, the actions list (Control+K), /keys and the user guide, and can be changed with /bind like any key.
- Leaving a channel another way, such as /part, still keeps its window, as before.

**Your checklist**

- [x] With separate windows on, go to a channel's tab and press Control+F4: you hear that you left it, and the tab is gone.
- [x] In a private conversation's tab, press Control+F4: it is closed.
- [x] On All messages, press Control+F4: you hear "All messages stays open."

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

### Version 9.10: your channel and server in the title bar

You asked for the title bar to say Simple IRC, its version, your channel and your server. It already said "Simple IRC Client version" and the number.

- **"The title bar also says your channel and server"** (Window tab, Alt+6), off at first: the title bar becomes, for example, "Simple IRC Client version 9.10, #python, Libera", or "bob, private" in a private conversation, or only the server before you join a channel. It follows you as you move, and changes only when what it says changes. Off, the title bar is as before.
- **"Moving to a window says its name without how many lines it has"** (Window tab, Alt+7), off at first: you asked to remove the line count, such as "12 lines", said when you move to a window with Control+Tab, Alt+1 to 9 or /window. Ticked, you hear only the window's name. It needs separate windows.

**Your checklist**

- [x] Tick the new choice on the Window tab (Alt+6) and press OK, then press NVDA+T: you hear the version, your channel and the server.
- [x] Go to another channel or a private conversation and press NVDA+T again: it has changed.
- [x] Untick it: NVDA+T says only the program and its version.
- [x] Tick "Moving to a window says its name without how many lines it has" (Alt+7), then press Control+Tab: you hear the window's name with no "lines".

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

### Version 9.11: tabs on their own

You asked for tabs to work even with separate windows off.

- **The tabs choice works on its own**, renamed "Windows as tabs, for each server, channel and conversation" (Window tab, Alt+5). Ticking it turns separate windows on, with Control+Tab, Alt+1 to 9, Control+F4 and the rest, whether "Separate windows" (Alt+B) is ticked or not. It is no longer greyed out, and the choices that need separate windows (hearing only the window you are in, leaving out the line count) are usable when either is ticked. With both unticked, there is one message list, as before.

**Your checklist**

- [x] Untick "Separate windows" (Alt+B), tick the tabs choice (Alt+5) and press OK: Alt+N reads a tab, and Control+Tab moves between windows.
- [x] Untick both: one message list, as before, and no tabs.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

### Version 9.12: copying in What you missed, conversations and logs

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

### Version 9.13: the documents as Markdown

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

### Version 9.14: a locked build, and GitHub's protections

You asked for jextern's two issues to be fixed, and said yes to each part.

- **Issue 19, the build's lock file:** requirements-build.txt holds the exact version and SHA-256 checksum of every package in a release build: wxPython, prismatoid, PyInstaller and the eight they need. They are the versions you build with now. pip refuses any file that differs from them, and build_exe.py stops before building if a different version is installed. requirements-build.in lists the packages chosen by hand; the lock file is made from it with pip-tools, installed in .venv for this. The README says how to install for a build and how to change a version. Two new tests check the lock file and that the build stops on a different version.
- **Issue 15, GitHub's settings for SympleIrc:** private vulnerability reporting is on, so SECURITY.md's "Report a vulnerability" button is there. The main branch cannot be deleted or force-pushed. Version tags (v and a number) cannot be moved or deleted. Published releases are immutable: their files cannot be swapped. Normal pushes, new tags and new releases work as before.

**Your checklist**

- [x] On the SympleIrc page on GitHub, the Security tab has a "Report a vulnerability" button.
- [x] Building 9.14 works (build_exe.py), and the next push and publish work as usual.
- [x] /whatsnew says what is new in 9.14.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 13 December 2026, and every item passed.

### Version 9.15: the cursor and notifications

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

### Version 9.16: channels that never hear you go away

- **Never announce it in these channels** (Away tab, Alt+C, empty at first): with "Tell my channels when I go away" on, the channels you name here, separated by spaces, such as #idlerpg, never get the away or back message. Every other channel still does. Capitals do not matter.

**Your checklist**

- [x] On the Away tab, Alt+C reaches the new box, and it is empty at first.
- [x] With announcing on and #idlerpg in the box: /away test, then /away. Nothing is posted in #idlerpg, and your other channels get both messages.
- [x] Close and open settings again: the box still has #idlerpg.
- [x] /whatsnew says what is new in 9.16.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 14 December 2026, and every item passed.

### Version 9.17: rejoin every channel after a restart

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

### Version 9.18: announce away in one channel only

- **Announce it only in the channel I am in and the channels below** (Away tab, Alt+O, off at first): with "Tell my channels when I go away" on, the away and back messages go only to the channel you are typing in, not to every channel. Some servers, such as blufudge, disconnect you for the same line in every channel at once, as if it were /amsg.
- **Also announce it in these channels** (Away tab, Alt+E, empty at first): with Alt+O on, the channels named here, separated by spaces, hear it too, if you are in them. In a private conversation, only these get it. "Never announce it in these channels" still wins.

**Your checklist**

- [x] On the Away tab, Alt+O and Alt+E reach the new choice and box. Alt+O is off and the box is empty at first.
- [x] With Alt+N and Alt+O both on, in a channel: /away test, then /away. Only that channel gets the two messages, and you stay connected.
- [x] With Alt+O on, put a second channel you are in into the Alt+E box. In a channel: /away test, then /away. Both channels get the messages, and your other channels do not.
- [x] With Alt+O on and the Alt+E box empty, in a private conversation: /away test, then /away. No channel gets a message.
- [x] /whatsnew says what is new in 9.18.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 14 December 2026, and every item passed.

### Version 9.19: first steps on Linux, with Orca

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

### Version 9.20: macOS support, from arfy8820

- **macOS, with VoiceOver**, from arfy8820's pull request 21, merged on 14 December 2026. It runs as SimpleIRC.app, keeps saved passwords in the Mac's keychain, and uses Mac keys such as Command. arfy8820 tested it on a Mac. The build is `build_macos.py`.
- **On Windows, two changes on the Notifications tab:** "Read the FastPlay window for playback reporting" (Alt+W, off at first) lets /nowplaying read FastPlay's window. The desktop notification choice is now Alt+D, where it was Alt+W.
- Before merging, check.py passed on Windows (1,865 tests, pyright on Windows and as if on Linux), and the Windows release built and passed its own check.

**Your checklist**

On Windows, with NVDA:

- [x] Messages are spoken, and the keys work as before.
- [x] On the Notifications tab, Alt+D is the desktop notification choice and Alt+W the FastPlay choice, off at first.
- [x] With the FastPlay choice on and FastPlay playing, /nowplaying says the song.

- Status: you confirmed it worked. You tested the Windows side with NVDA on 14 December 2026, and every item passed. The Mac side was tested by arfy8820.

### Version 9.21: fonts for parts of the window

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

### Version 9.22: text size keys

- **Control+Shift+Up and Control+Shift+Down** make the text of the message list, people list, typing box and windows list bigger or smaller, 2 points at a time, and say the new size. Fonts chosen with /fonts get bigger too.
- **/textsize bigger, smaller and normal** do the same; /textsize on its own says the size. All three are in the File menu.
- Your own key choices (/bind) can now use Control+Shift+Up and Down too. Other arrow keys stay free for reading and typing.

**Your checklist**

- [x] Control+Shift+Up says the new size, and the text looks bigger. Control+Shift+Down makes it smaller again.
- [x] /textsize normal says "Text size normal", and /textsize says the size.
- [x] The File menu has "Text bigger (Control+Shift+Up)", "Text smaller (Control+Shift+Down)" and "Text normal size".
- [x] Close and open the program: the size is kept.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

### Version 9.23: sounds as words

- **Show each sound as words in a status bar at the bottom of the window** (Sounds tab, Alt+W, off at first): for people who cannot hear the sounds. Each sound is also written there, such as "Sound: a mention of you, #python, 14:02", even with sounds off. Nothing is spoken; NVDA+End reads it.

**Your checklist**

- [x] On the Sounds tab, Alt+W reaches the new choice, and it is off at first.
- [x] With it on, have someone mention you, then press NVDA+End. NVDA reads "Sound: a mention of you", the channel and the time.
- [x] With it off again, the status bar goes away.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

### Version 9.24: your own colours

- **Colours of the text** (Window tab, Alt+9): usual colours, white on black, yellow on black, green on black, black on white, or black on yellow, for the message list, people list, typing box and windows list.
- **/textcolours** says the colours and the choices; /textcolours next goes to the next (also in the File menu), /textcolours yellow on black chooses one, and /textcolours usual puts them back.

**Your checklist**

- [x] On the Window tab, Alt+9 reaches "Colours of the text", and it says usual colours at first.
- [x] /textcolours next says "The text is now in white on black". The File menu's "Next colours for the text" does the same.
- [x] /textcolours usual puts the usual colours back.
- [x] /whatsnew says what is new in 9.22, 9.23 and 9.24.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

### Version 9.25: Control+K in sections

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

### Version 9.26: a tidier settings window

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

### Version 9.27: leave out All messages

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

### Version 9.28: the cursor stays in the typing box with tabs

- With separate windows shown as tabs, changing the tab used to move the cursor onto the tabs, on Windows. That happened when you switched windows, and when a new channel or private chat opened. Now the cursor goes back where it was, such as the typing box.
- If you are on the tabs yourself, moving along them with the arrow keys works as before.

**Your checklist**

- [x] Set separate windows to "Yes, as tabs" and connect. While you type, have someone send you a private message: you stay in the typing box.
- [x] Switch windows with Control+Tab or Alt+1 to 9: you land in the typing box, not on the tabs.
- [x] Tab to the tabs and move along them with the arrow keys: you stay on the tabs.
- [x] /whatsnew says what is new in 9.28.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

### Version 9.29: which sounds keep their own choice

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

### Version 9.30: a command for sounds as words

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

### Version 9.31: quick operator commands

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

### Version 9.32: joins and leaves for every channel

- **"Joins, leaves and nickname changes in every channel"** (Speech details tab, Alt+9): all of them (as before), only people who talked in the last 10 minutes, or none.
- A channel where you pressed Control+E keeps its own choice. Control+E can now also choose "all" for one channel when the rest hide them.

**Your checklist**

- [x] Speech details tab: Alt+9 reaches the new choice, on "All of them".
- [x] Set it to None and press OK: joins and leaves no longer show in your channels.
- [x] In one channel, Control+E until it says it shows everyone: that channel shows them again, the others still do not.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

### Version 9.33: hide joins, leaves, quits or nickname changes

- **"Always hide these, in every channel"** (Speech details tab, Alt+3), a list with a checkbox for each: joins, leaves, quits and nickname changes. None are ticked at first.
- A ticked kind is hidden in every channel, whatever Control+E says. Hidden lines are still there with Control+Up and Down.

**Your checklist**

- [x] Speech details tab: Alt+3 reaches the list; Space ticks Quits.
- [x] After OK, someone quitting is not shown or spoken, but joins still are.
- [x] Control+Up still finds the hidden quit.
- [x] /whatsnew says what is new in 9.31, 9.32 and 9.33.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

### Version 9.34: the cursor stays in the typing box with tabs, again

- 9.28 brought the cursor back when Windows moved it onto the Windows tabs. But Windows often puts it on the tab's empty page instead, which 9.28 missed, so you still landed in the tab list. Now it comes back from there too.

**Your checklist**

- [x] With separate windows as tabs, switch windows with Control+Tab or Alt+1 to 9: you land in the typing box.
- [x] While you type, have someone send you a private message: you stay in the typing box.
- [x] Tab to the tabs and arrow along them: you stay on the tabs.
- [x] /whatsnew says what is new in 9.34.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 15 December 2026, and every item passed.

### Version 9.35: what the audit found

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

### Version 9.36: make your own certificate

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

### Version 9.37: /update can offer to download and install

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

### Version 9.38: updating never closes the program too soon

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

### Version 9.39: updating on macOS, from arfy8820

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

### Version 9.40: stable and development versions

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

### Version 9.41: Enter in the people list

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

### Version 9.42: stay in your usual channel, and copy any line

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

### Version 9.41.2: how long the computer has been on

A development version, to go into the stable version 9.42 with the changes above.

- **/pcuptime** says only how long the computer has been on, such as "The computer has been on for 3 days and 4 hours." /pc still says that with the memory and free space.
- Two tests of Enter and Tab no longer fail when you hold Control, such as to quieten NVDA, while they run.

**Your checklist**

- [x] /pcuptime says how long the computer has been on, and nothing else.
- [x] /pc still says the time, the memory and the free space.
- [x] Control+K: searching for "computer" finds /pcuptime.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

### Version 9.41.3: development versions in a new place

A development version, to go into the stable version 9.42 with the changes above.

GitHub does not let a published release be replaced, or its tag used again. The plan from 9.40, one release called "development" replaced each time, could not work: 9.41.1 was deleted to make room for 9.41.2, and GitHub refused 9.41.2. 9.41.2 was never published.

- **Each development version is now its own release on GitHub**, with its own tag, such as v9.41.3. Older ones stay.
- **The program looks through GitHub's list of releases** for the newest development version. Stable versions are looked for as before.
- Copies from 9.40 to 9.41.2 look in the old place, so anyone who wants development versions has to get this one by hand, once.

**Your checklist**

- [x] After 9.41.3 is published: in 9.41.3, /update development says you have the newest version, 9.41.3.
- [x] /update stable says yours is newer than the newest one out, 9.41.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

### Version 9.42.1: what time it is for someone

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

### Version 9.42.2: birthdays

Part of the stable version 9.43.

- **/birthday bob 3 march** saves a birthday. **Control+Shift+Enter**, or /birthday, says them all, the next one first. /birthday bob says one, and /birthday bob off forgets it.
- On the day, you hear "Today is bob's birthday." each time the program starts, or just after midnight if it is running. It waits for your quiet hours to end. Nothing is ever sent.

**Your checklist**

- [x] /birthday, a name and a date, then Control+Shift+Enter: you hear it, and how many days until then.
- [x] /birthday, a name and today's date, then close and open the program: you hear that it is their birthday.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

### Version 9.42.3: counting votes

Part of the stable version 9.43.

- **/poll tea, coffee** counts votes in the channel you are in. You ask the question yourself. A message that names just one choice, or is only its number, is a vote. Each person has one vote, their newest; your own messages are not counted.
- **Control+S**, or /poll, says the score. /poll send sends it to the channel, and /poll stop ends it. Nothing else is sent.

**Your checklist**

- [x] In a channel, /poll tea, coffee. After someone says "tea", Control+S says tea 1.
- [x] /poll send puts the score in the channel, and /poll stop ends it.
- [x] Control+K: searching for "poll", "birthday" and "what time" finds the new actions.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

### Version 9.43: their time, birthdays and votes

The stable version, made on 16 December 2026. It has versions 9.42.1 to 9.42.3 above, with nothing else changed.

- Status: you confirmed everything in it, as versions 9.42.1 to 9.42.3, with NVDA on 16 December 2026.

### Version 9.43.1: security fixes from a review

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

### Version 9.44: security fixes from a review

The stable version, made on 16 December 2026. It has version 9.43.1 above, with nothing else changed.

- Status: you confirmed everything in it, as version 9.43.1, with NVDA on 16 December 2026.

### Version 9.44.1: your Claude usage, for people who ask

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

### Version 9.44.2: asking other people for their Claude usage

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

### Version 9.45: your Claude usage, and other people's

The stable version, made on 16 December 2026. It has versions 9.44.1 and 9.44.2 above, with nothing else changed.

- Status: you confirmed everything in it, as versions 9.44.1 and 9.44.2, with NVDA on 16 December 2026.

### Version 9.45.1: telling people where to get plain-usage

Part of the stable version 9.46. You asked for a way people can get plain-usage from IRC.

- **/claudeusage link** says in the channel you are in where plain-usage is, and the line that installs it.
- **!plainusage**: someone who types it, in a channel you are in or to you privately, gets the same in a notice only they see, once a minute at most. Off until you turn it on, with /claudeusage link on or on the Privacy tab (Alt+P). It is apart from !usage, so you can have either one.
- All three are in the actions list (Control+K).

**Your checklist**

- [x] /claudeusage link in a channel: the GitHub address and the install line are sent there.
- [x] /claudeusage link on, then someone types !plainusage: they get them, and the message list says they asked.
- [x] /claudeusage link off: !plainusage is not answered any more.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

### Version 9.46: telling people where to get plain-usage

The stable version, made on 16 December 2026. It has version 9.45.1 above, with nothing else changed.

- Status: you confirmed everything in it, as version 9.45.1, with NVDA on 16 December 2026.

### Version 9.46.1: /claude usage with a space, and shuffle on, off or status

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

### Version 9.46.2: sharing a server with a friend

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

### Version 9.47: sharing a server with a friend

The stable version, made on 16 December 2026. It has versions 9.46.1 and 9.46.2 above, with nothing else changed in the program. The source code also has arfy8820's script for building the Mac releases.

- Status: you confirmed everything in it, as versions 9.46.1 and 9.46.2, with NVDA on 16 December 2026.

### Version 9.47.1: fixes from checking all the code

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

### Version 9.47.2: media controls in the actions list

Part of the stable version 9.48. You asked for a section for media controls in the actions list (Control+K).

- **Media controls** is a new section, between Speech and Sounds. It has play or pause, next, back, where you are in the song, forward, rewind, shuffle, repeat, the computer's volume, the sleep timer, what is playing, and the last songs.
- These were in Tools and fun before, mixed with other things. The commands and keys are the same.

**Your checklist**

- [x] Press Control+K, then Down to the list. Press M until you reach Media controls, which says it has 22 actions.
- [x] Press Right arrow to open it, then Down. The first is play or pause, with its key.
- [x] With Spotify open, press Enter on play or pause. Your music plays or pauses.
- [x] Press Control+K and type shuffle. The matches are under Media controls.

- Status: you confirmed it worked. You tested the checklist above with NVDA on 16 December 2026, and every item passed.

### Version 9.48: media controls, and fixes from checking all the code

The stable version, made on 16 December 2026. It has versions 9.47.1 and 9.47.2 above, with nothing else changed.

- Status: you confirmed everything in it, as versions 9.47.1 and 9.47.2, with NVDA on 16 December 2026.

### Version 9.48.1: bot messages and notices in a hidden buffer of their own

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

### Version 9.48.2: bot messages are only in the bot buffer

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

### Version 9.49: six reading buffers, and copy and paste on Control+1 to 0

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

### Version 9.49.1: a Buffers tab in Settings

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

### Version 9.49.2: no more taking Windows for granted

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

## Version 9.49.3: spelling on Linux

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

## Version 9.49.4: buffer keys that really go off, and three small faults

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

## Version 9.49.5: no false speech errors with Orca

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

## Version 9.50: send a link to what you are playing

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

## Version 9.51: an easier way to install on Linux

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

## Version 9.52: saving server passwords on Linux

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

## Version 9.53: going away by yourself on Linux

The second of the Linux ideas.

- **New on Linux: the Away tab's "Mark me away after this many minutes without using the computer"** (Alt+A there). It works on GNOME, which says how long the computer has been unused, on Wayland and X11 alike, and on other desktops running X11, through the X screen saver extension. KDE on Wayland gives no reliable answer, so there it never marks you away, and the box's label says where it works.
- **New on Linux: "Mark me away when I lock the computer, and back when I unlock it"** (Alt+L there). It asks logind, which GNOME, KDE and most desktops tell when they lock, and also the desktop's screen saver, so the screen saver coming on counts as locked.
- Both stay off at first, as on Windows and macOS, and work the same way: you are marked away within 5 seconds, and back as soon as you use the computer or unlock it. A server you marked away yourself with /away is left alone.
- The desktop is asked over D-Bus, through GLib, which every Linux desktop has, so nothing new is installed. It only asks; it never starts anything on the desktop.
- The Away tab no longer says "not on Linux yet".
- **Orca says the People list's name once** (thanks to jextern, who reported it on issue 25 after testing 9.51 with Orca): it said "People in #test, 2 people", then "People" again. Now a list whose words before it already start with its name is given those words as its name, and the People list's name follows its words as you move between channels. The eight Orca tests all pass, with test 6 now checking that the Away tab says where going away works.
- **Talking privately from the People list goes to the typing box** (a bug Lisa found): Enter (when chosen on the Window tab), Control+Q or a double-click opened the private chat but left you in the People list, which is empty for a private chat, so the next Enter said "Choose someone in the people list first". Now you land in the typing box, as Control+P already did. This is on every system.

**Your checklist**

- [x] On Windows, after updating to 9.53, with "Mark me away when I lock the computer" ticked, Windows+L still marks you away and unlocking marks you back.
- [x] With the people list on and "Enter on a name in the people list talks privately with them" ticked (Window tab, Alt+E), go to the People list with Alt+P, arrow to someone and press Enter. NVDA should land you in the typing box. Type hello and press Enter: it goes to them, with no "Choose someone in the people list first".

- Status: confirmed by you with NVDA on Windows, 18 December 2026. On Linux it was checked here in Docker; not yet on a real GNOME desktop.

## Version 9.54: now playing and media keys on Linux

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

## Version 9.55: /volume and /wifi on Linux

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

## Version 9.56: /update installs on Linux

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

## Version 9.57: a Linux download for ARM computers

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

## Version 9.58: windows too tall for a small Linux screen

Storm asked for Linux fixes, thank you. Adding a server by hand already worked on Linux from the keyboard, with the same boxes as on Windows, but not with a mouse on a smaller screen.

- **Fixed on Linux:** on a screen 768 dots high, such as many laptops have, the window for adding or editing a server was too tall, so OK and Cancel were squashed to nothing at the bottom. Now the boxes scroll, following the keys, and both buttons stay on show.
- **Fixed on Linux:** Settings had the same fault. The last boxes of the Speech details and Window tabs were cut off, and on a screen 600 dots high, of the Typing and IRCv3 features tabs too.
- **Fixed on Linux, running from the source code:** the program now sets the oldest secure connection it accepts, TLS 1.2, itself. It was left to Python, and the Python that comes with some Linuxes, such as Ubuntu 26.04, sets no limit. The downloads, Windows and macOS already needed TLS 1.2. A stricter limit is kept.
- A window that fits the screen is exactly as before, so this is not a setting. Nothing changes on Windows or macOS.

**Your checklist**

On Windows, only that nothing changed:

- [x] Press Control+comma, then Alt+D. NVDA reads the Add server window as before, and Tab goes through the boxes to OK and Cancel. Press Escape twice to leave.

- Status: confirmed by you with NVDA on Windows, 19 December 2026. The Linux fixes were checked here on small pretend screens, with Orca; not yet on a real Linux laptop.

## Version 9.60: server and buffer switch together

When separate windows are on, switching servers now shows that server's
current channel or status window. The Control+1 to 9 repeat keys now read that
channel, and Control+0 repeats its latest mention. Thanks to Lisa for asking
for this.

**Your checklist**

- [x] Switch to one server's channel, then press Control+Page Down. NVDA should
  read the other server's current channel or status window, and its messages.
  Press Control+Page Up and check that you return to the first server's buffer.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Version 9.59: your own server the first time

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

## Version 9.68.1: the most serious faults two audits found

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

## Version 9.68: /makecertificate made by the cryptography package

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

## Version 9.67: safer backup restore, and one loop for channel settings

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

## Version 9.66: one list of Windows device names, and tidier message commands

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

## Version 9.65: people in a private chat

When the People list is on, a private chat now shows you and the person you are
messaging. You can use the list's private-message shortcuts there, and
channel-only operator actions are hidden.

**Your checklist**

- [x] Turn on the People list in Settings, then open a private chat. NVDA should
  read you and the other person's name in the list.
- [x] Choose the other person and press Control+P. The typing box should offer
  `/msg` and their name. Channel operator actions should not appear in the list's menu.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Version 9.64: keys that GNOME lets through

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

## Version 9.63: a neutral default nickname

New server profiles now start with Guest instead of Apple. Your saved nicknames
are kept. The first time setup still asks you to choose your own nickname.

**Your checklist**

- [x] Press Control+comma, then Alt+D. NVDA should read Guest in the nickname
  box for a new server. Your existing server nicknames should stay the same.
- [x] Close the window with Escape.

- Status: confirmed by you with NVDA on Windows, 22 December 2026.

## Version 9.62: Alt+N works with tabs on Linux

Thanks to jextern for reporting the freeze when windows are shown as tabs, and
for giving us the exact keys that caused it. On Linux, Alt+N and Alt+T now
directly focus the visible Windows pane and typing box. The same keys still work
with the Windows pane shown as a list.

- [ ] With Separate windows set to Yes, as tabs, press Alt+N, then Alt+T. Type
  hello and press Enter. The text should go to the current channel.
- [ ] Try the same keys with Separate windows set to Yes, as a list.

- Status: Linux only, so nothing for you to try on Windows. Confirmed by jextern with Orca 50.3 on Linux, 20 December 2026, with windows as a list and as tabs. Not yet tried by a person with Cthulhu.

## Version 9.61: GTK accessibility for Orca and Cthulhu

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

## Where things stand

- **Confirmed by you:** versions 1, 2, 4, 9, and 20 to 44, and releases 1.0 to 9.50 and 9.52 to 9.60 and 9.63 to 9.68.1, braille included. Version 20's checklist also covered parts of earlier versions: signing in on a real server (version 18), the Control+L and Control+Shift+C link keys (version 19), quiet mode (version 12), the repeat keys (version 7), and everything you rely on from version 19.
- **Reported broken:** version 11's reconnecting, which version 13 was written to fix. Your release 1.0 check confirmed it now reconnects after a real Wi-Fi drop.
- **Updating on a Mac, version 9.39:** not tried on a Mac yet since it was joined with 9.38.
- **Linux, version 9.19:** since 9.49.2 all the tests, windows included, have been run on a real Linux with a pretend screen. jextern heard 9.49.1 with Orca, and five of the six things on the 9.19 checklist worked fully. For 9.50 Orca 50.3 itself was run here on Ubuntu: messages, the main lists, Control+K, settings, the friends list and the sounds window are all read with their names. Not tried with Orca yet: windows shown as tabs, and braille.
- **Everything else** passed my own tests but is not yet confirmed on your machine. Version 16 behaves identically to version 15 in every test I could run, and with a single server version 17 does too.
- **Real servers:** my own network testing used a fake IRC server I built. Your version 20 check was the first on a real server, and connecting, signing in and joining worked there. Your release 1.0 check added reconnecting after a real Wi-Fi drop, and IRCv3 history and typing on irc.ergo.chat.
- **Sounds, speech, and keyboard shortcuts** can only be checked by you, since I cannot hear them or press the keys. For versions 20 to 44 and releases 1.0 to 9.50 and 9.52 to 9.60 and 9.63 to 9.68.1 you have, braille included.

## Quick reference for version 9.68.1

### Keys

- Alt+M: message list. Alt+T: typing box. Alt+S: speak new messages on or off.
- Alt+W: speak your own messages on or off.
- Control+1 to 9: repeat the latest messages in the buffer you are in. Control+0:
  repeat the latest mention in the active server's channel. If you choose, twice
  copies and three times puts it in the typing box.
- Control+Up and Control+Down: step through everything printed, or the buffer you are in if you choose.
- Alt+Shift+Left and Alt+Shift+Right: step through messages in the buffer you are in (Control+Left and Right jump by word).
- Alt+Shift+Home and End: the oldest or newest message. Control+Shift+Page Up and Down: messages that name you. Alt+Shift+F1 and F2: messages with links. Control+Shift+F1 and F2: messages from friends. Control+Shift+F3: since you last spoke. Control+Shift+F4 and F5: operators' messages. Shift+F5 and F6: 10 back or on. Shift+F7 and F8: first messages. Alt+F1 and F2: your own. Alt+F5 and F6: actions. Alt+F7 and F8: long messages. Alt+F11 and F12: after a quiet. Control+F1 and F3: messages to the sender. Alt+F9: join the channel it names. Control+F9: its words to the typing box. Shift+F9: their name. Shift+F4: what it answers. Control+Shift+F11: the answer to it. Control+Shift+1 and 2: two people's conversation. Control+Shift+3: its link to the typing box. Control+Shift+4: the last talker's name. Control+Shift+5: a message about this program. Control+Shift+6: key help. Control+Shift+7: the emoji list. Alt+F3 and Alt+Shift+F3: questions to you. Control+F5: those not answered. Shift+F1: who spoke since here. Shift+F12: your note for the sender. Alt+Shift+0: what time it is for the sender. Alt+Shift+F5 and F6: questions. Alt+Shift+F7 and F8: back or on to where someone else starts talking. Alt+Shift+H: where you are reading.
- Alt+Shift+X and J: mark the message you are reading, and go back to it. Alt+Shift+Y: answer it. Alt+Shift+E: copy it. Alt+Shift+U: open its link. Alt+Shift+V: about whoever sent it. Alt+Shift+F9: talk privately with them. Alt+Shift+F11: pass it on.
- Alt+Shift+G: read on to the newest. /ago 10m: the first message from 10 minutes ago; /ago at 14:00 from then. Alt+Shift+Z: back to where you were before a jump. Alt+Shift+Enter: go to its channel.
- Control+Shift+Enter: the birthdays you saved. Control+S: the score of your poll. Alt+Shift+F12: your Claude usage.
- Control+comma: settings, in tabs: Control+Tab and Control+Shift+Tab for the next and previous tab.
  Speech tab, Alt+S: speak new messages (all, quiet mode, or none). Alt+W: speak your own messages. Alt+A: quiet mode also silences your own messages. Alt+P: say how many parts. Alt+1: when someone starts typing (nothing, a click and their name here, or in every channel). Alt+9: how often the name is said. Alt+N: other words that count as mentions. Alt+Y: words and names said another way. Alt+H: speak with. Alt+V: voice. Alt+D: speed. Alt+B: braille.
  Speech details tab, Alt+4: a channel wakes up. Alt+5: new messages when you move. Alt+6: a channel's name only when it changes. Alt+J: how many people when joining. Alt+M: a channel's topic when moving to it. Alt+2: your note when they join. Alt+Z: a name only once. Alt+7: emoji said by name. Alt+8: capitals said in ordinary letters. Alt+K: /me without the star. Alt+X: long runs of a letter shorter. Alt+L: say links as just their site. Alt+F: say formatting.
  Window tab, Alt+B: separate windows (no, yes, or yes as tabs). Alt+A: leave out All messages. Alt+Y: speak only the window you are in. Alt+I: the people list. Alt+E: Enter in the people list. Alt+1: notes in the people list. Alt+O: operator choices. Alt+9: colours of the text. Alt+0: Control+K as one long list. Alt+4: help in a window. Alt+7: window names without line counts. Alt+6: the title bar. Alt+C: the channel name on every message. Alt+T: times. Alt+F: fetch history when joining. Alt+K: ask about pasted lines. Alt+W: the who-is window.
  Starting and closing tab, Alt+2: ask before closing with something not sent. Alt+3: start in the channel or private chat you closed in. Alt+8: join every channel you closed in again. Alt+V: keep reminders and /tell messages. Alt+X: keep half-typed text for each channel. Alt+0: remember what you typed. Alt+U: bouncers.
  IRCv3 features tab, Alt+H: echo. Alt+T: say when someone is typing to you. Alt+R: replies and reactions to you count as mentions. Alt+1: say people signing in and out. Alt+I: say invites to other people. Alt+O: say (bot) after bots. Alt+U: which channel a private message is about. Alt+M: long and pasted messages as one. Alt+2: replies. Alt+A: reactions. Alt+D: deleting messages. Alt+S: the server's warnings and notes. Alt+L: follow renamed channels. Alt+G: register the server's own way. Alt+N: /setname. Alt+P: profiles.
  Sounds tab, Alt+O: sounds on or off. Alt+W: each sound as words in a status bar.
  Reading keys tab, Alt+R: everything printed, with Control+Up and Down. Alt+Y: Alt+Shift+Y answers in the message's own channel. Alt+F: the message list follows the reading keys. Alt+W: say how many came while you read back. Alt+G: they say how long ago. Alt+O: they skip very short messages. Alt+D: quiet while reading back. Alt+J: Control+J to the first unread. Alt+X: the reading keys say the number. Alt+Q: they skip hushed people. Alt+3: they say long quiets. Alt+6: skip /hidewords messages. Alt+5: Enter in an empty box reads on.
  Buffers tab, Alt+K: which keys read the buffer you are in. Alt+M: your own messages in the buffers. Alt+V: bots and services only in their buffers. Alt+U: do not speak them. Alt+N: who counts as a bot. Alt+B: Control+1 to 0 twice copies, three times pastes.
  Typing tab, Alt+T: typing history for each channel. Alt+C: Tab finishes commands. Alt+N: Tab finishes channel names. Alt+7: Tab finishes words people used. Alt+E: Escape empties the typing box. Alt+A: warn when you address someone not there. Alt+M: suggest the closest command when you mistype one. Alt+S: ask about a forgotten slash. Alt+U: put a refused message back. Alt+V: ask before a message in several parts. Alt+I: Shift+Enter sends an action. Alt+Z: ask before sending in a big channel. Alt+2: ask before sending the same thing twice. Alt+4: Control+Backspace deletes a word. Alt+8: :smile: codes become emoji. Alt+9: wait before sending (3 seconds, or /sendwait), so Escape can take it back. Alt+1: start messages with a capital letter. Alt+0: check spelling.
  Away tab, Alt+A minutes without using the computer before you are marked away (0 for never), Alt+M the away message, Alt+N tell your channels when you go away (no, every channel, or only the channel you are in), Alt+E other channels that hear it too, Alt+C channels that never hear you go away, Alt+R answer private messages once while away, Alt+T marked back when you talk after /away, Alt+L marked away while the computer is locked.
  Notifications tab, Alt+D a desktop notification for mentions and private messages, Alt+W read the FastPlay window for /nowplaying, Alt+M with the message in it, Alt+N choosing one does not bring the program in front, Alt+Y the cursor to the typing box when you come back,
  Alt+F flash the taskbar button, Alt+K keep running in the system tray when the window is closed.
  Friends tab, Alt+S the server, Alt+F its friends list, Alt+N a name to add, Alt+A add, Alt+R remove,
  Alt+T say friends coming and going, Alt+O say who is on when you connect.
  Scripts tab, Alt+X: scripts on or off. Alt+H: scripts must ask before sending raw lines.
  Privacy tab, Alt+T: tell people who ask which client you use (CTCP replies). Alt+U: tell people who type !usage your Claude usage. Alt+P: tell people who type !plainusage where to get that mod. Alt+L: let people see you typing. Alt+W: say the title of web pages people link to.
  Alt+R: share read markers. Alt+K: keep chat logs. Alt+O: lock commands and channel passwords.
  DCC tab, Alt+A: allow file transfers and direct chats. Alt+F the folder for received files,
  Alt+P the ports people connect to, Alt+I your internet address.
  In a server's window, Alt+X: its proxy (blank, tor, socks5://host:port or http://host:port). Alt+J: stay in your usual channel when its commands join another.
- Alt+comma: say in the channel what you are playing, with a link.
- Control+L: list of links. Control+Shift+C: copy the newest link.
- Control+Shift+Up and Control+Shift+Down: text bigger or smaller.
- Control+Page Down and Control+Page Up: next and previous server.
- Control+N: who is in the channel. Control+U: what is unread. Control+J: go there and hear what you missed.
- Control+F: find in the messages. F3 and Shift+F3: the next older and newer match. Control+T: when the line you are on arrived.
- In the typing box: Up and Down for what you typed before, Tab to finish a name.
- With separate windows on (settings, Window tab, Alt+B): Alt+N the Windows list, Control+Tab and Control+Shift+Tab the next and previous window, Alt+1 to 9 straight to one.
- Control+K: find any action by name, and do it.
- Control+I: who someone is, in a window (on the people list, the name you are on).
- Alt+Home and Alt+End: the reading buffer before, or the next (Chat, Mentions, Private messages, Services, Bots, Members). Alt+Shift+Left and Right: read in it.
- Control+M: what you missed: mentions and private messages, newest first.
- Control+E: this channel's joins and leaves: all, people who talked recently, or none.
- Control+Enter: keep this line and type the next; Enter sends them all, Escape throws them away.
- Control+R: the channel's settings: topic, modes, bans.
- Control+B: start or end bold in what you type.
- Control+G: a colour for what you type next.
- F1: help. F5: reload scripts. Control+Shift+T: the topic. Control+Shift+S: servers. Control+Shift+L: channels. Control+Shift+O: open the newest link. Control+Shift+B: speak all, mentions or off. Control+Shift+9: this channel silent, or back on.
- F6: the next sound pack. F7: the next join sound. F8: the next leave sound.
- Control+F7 and Control+F8: the pack quieter and louder. Control+F6: the sounds in this channel.
- F9: ask the server for the latest messages where you are talking (IRCv3 history).
- F2: reply to the message you are on, or the newest here. Shift+F2: react to it, or take your reaction back. Control+F2: its conversation, with every reply. Control+Shift+Delete: delete your message. In the message list, the Applications key gives a menu of these. (Each needs its box ticked on the Window tab.)
- Control+F11: save the message you are on, or the newest. Shift+F11: your saved messages, to copy, add a note to (Alt+N), find in (Alt+F) or remove.
- Control+Shift+F6: words that count as mentions in this channel only (/channelwords).
- Control+F12: someone's profile: pronouns, status and the like (needs "Show people's profiles" ticked on the Window tab).
- F12: file transfers and direct chats. Control+Shift+Y: take what you were offered.
- F11: the server's channel list, to search and join.
- F4: who on your friends list is online.
- Control+O: read your chat logs; Control+F there searches every log.
- Control+D: the misspelt words you have typed; again for spellings of the one you are on.
- Into the typing box to finish: Control+Shift+J join, P part, M msg, E me, Q query, X close, W whois, N nick, A away, I invite, K kick, G ignore, U unignore, R reconnect, D disconnect, V version, H ping, F send a file.
- /keys lists every key. /bind and /unbind change them, and /keys reset puts them back.
- With the people list on (settings, Window tab, Alt+I): Alt+P the people list. Enter puts a name in the typing box (or talks privately, if you choose that on the Window tab, Alt+E), Control+Q or a double-click talks privately, Control+P starts a private message; the Applications key gives a menu of what you can do with them, including "Tell me when they come and go".

### Commands

Every key above has a command that does the same; these are the ones for keys:

- /buffer [back, next, earlier, later, or a buffer's name]: the reading buffers. /buffer mine [on or off]: your own messages in them. /buffer keys [usual, updown, leftright, numbers, all or none]: which keys read them
- /repeat 1 to 9, /repeat mention, /repeat copy 1, /repeat paste 1, /nextserver, /previousserver, /people, /jump, /when
- /find (on its own asks), /findnext, /findprevious, /speech [on or off], /scriptsfolder
- /window next, /window previous, /window number
- /keys [key or reset], /bind key /command (end with ... to put it in the typing box), /unbind key
- /speak next
- /soundpack next, /sound join next, /sound leave next
- /history
- /dcc, /dcc accept, /dcc send name
- /list
- /notify

- /join channel [password], /part [#channel reason], /channel name, /channels
- /nick name, /msg name text, /me action, /kick [#channel] name reason
- /reconnect, /quit, /settings [a tab's name, such as buffers], /help, /speakown [on or off]
- /ignore name, /unignore name, and /ignore on its own to list them
- /names, /query name [message], /close, /unread
- /info name: who someone is, in a window
- /bots [on, off, quiet, aloud, add or remove a name]: bots and services only in their own reading buffers
- /missed: the mentions and private messages you missed
- /channelnoise [all|recent|none|next]: which joins and leaves this channel shows
- /addline: keep the line you typed, to send with the next ones
- /channelsettings [#channel]: the channel's topic, modes and bans in a window
- /ban name: ban someone from the channel you are in
- /bouncer [add name]: the networks on a soju bouncer, or add one as a server
- /backup [file]: back up your settings, sounds, scripts and spelling words
- /restore [file]: put a backup back, after asking
- /bold: start or end bold in what you type
- /colour [name|off]: a colour for what you type next
- /topic [text], /whois name, /away [reason], /notice name text, /invite name [channel], /mode [changes]
- /version name, /ping name, /time name, /ctcp name request: ask someone, and hear the answer
- /list [words]: the channel list, already searched for the words
- /dcc send name [file], /dcc chat name, /dcc accept [number or name], /dcc close [number or name]
  (on a file that stopped part way, /dcc close deletes the part; /dcc accept on the same file offered again carries on)
- /downloads: open the folder received files go in
- /notify add name, /notify remove name, /notify list: your friends list for this server
- /raw line, or /quote line
- /fingerprint: your certificate's fingerprints, for signing in without a password
- /speak all, /speak mentions, /speak off: what is spoken in this channel or conversation; /speak alone says which
- /find text: search the messages. /logs: open the chat logs folder
- /readlog [channel]: read your chat logs in the program, or only one channel's
- /spell [text]: the misspelt words in the typing box, or in that text
- /update: whether a new version is out, once this copy has an address to ask
- /actions [words]: find any action by name
- /fonts: choose the font and size of the message list, people list, typing box and windows list
- /textsize bigger, smaller or normal (Control+Shift+Up and Down): the size of that text
- /textcolours next, usual, or a choice such as yellow on black: the colours of that text
- /register: register your nickname with NickServ, or the server itself if you ticked that, and save the password. /verify code: finish registering with the server's code
- /windows, /window name or number, /close: separate windows, if you switched them on
- /servers, /server name, /connect [name], /disconnect [name]
- /links, /copylink [n], /openlink [n]
- /scripts, /load name, /unload name, /reload, /timers, /timers off
- /scriptraw: scripts allowed to send raw lines. /scriptraw forget name: make one ask again
- /soundpack [name, standard or next], /soundsfolder
- /soundvolume [up, down or 10 to 200]: the volume of the pack in use
- /channelsound [all, quiet, mentions, off or next]: the sounds in this channel
- /caps: which IRCv3 abilities are switched on. /history [how many]: recent messages from the server
- /reply [text], /reply off: reply to a message. /react [reaction]: react to one. /unreact [reaction]: take it back. /thread: a message and its replies. /deletemessage [reason]: delete yours
- /pcuptime: how long the computer has been on.
- /theirtime [name] [city, hours from UTC, or off]: what time it is for someone. /theirtime this: for whoever sent the message you are on
- /birthday [name] [date or off]: birthdays, said on the day
- /poll [choices with commas, send or stop]: count votes in the channel
- /claudeusage [on, off, send, ask, link, link on, link off or a name]: your Claude usage, whether people can ask with !usage, and asking for theirs; /claude usage, with a space, is the same
- /sharelink [server or #channel]: copy a link to this server and channel, for a friend
- /addserver [link or address]: add a server from a link you copied, after you check it
- /copyline: copy the line you are on in the message list (Control+C there).
- /savemessage: save the message you are on. /saved: your saved messages
- /profile name: someone's profile. /myprofile [key words]: say, set or clear yours (pronouns, status, name, homepage)
- /setname words: change your real name while connected
- /sayas word = how to say it, /sayas remove word, /sayas: words and names said another way
- /remind time words, /later time message, /reminders [cancel number or all]: reminders, and sending later
- /channelwords [words | remove word | off]: this channel's own mention words
- /sound [sound] [pack name, standard, off, pack or next]: /sound alone says every sound

### Files, all inside the SimpleIRC folder in AppData (not the program folder)

- settings.json: your settings, including your list of servers
- settings.broken.json: a copy of a damaged settings file, if there ever was one
- connection.log: what happened on the network (the older part is in connection.log.1)
- sounds: the sound files, which you can replace; each folder in it is a sound pack
- scripts: your .mrc scripts, plus example.txt
- logs: your chat logs, if you switched them on in settings
- script_vars.json: variables remembered by scripts (a damaged one is kept as script_vars.broken.json)
- saved_messages.json: the messages you saved with Control+F11
- Files you receive go in Downloads\SimpleIRC instead, so they are easy to find.
