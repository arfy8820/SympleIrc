# Plan: from 2.0 to a complete, simple IRC client (3.0)

Written 6 December 2026, after every version up to 2.0 was confirmed. Simple IRC Client already does the everyday things well: talking, many servers, speech you can tune, sounds, links, logs, friends, DCC, scripts and an installer. What follows fills in what people expect from a full IRC client, while keeping it easy: each addition should make the program simpler to use, not only bigger.

Twelve versions, in the order I would make them, and then 3.0. Each is made, tested and committed the same way as before, with a checklist in CHANGELOG.md for you to try with NVDA and "mark as past".

The same rules hold for every version:

- **Hotkeys over typing**: everything common gets a key.
- **Every key has a command**, enforced by test_keys.
- **New behaviour is off by default**, unless it only adds something that did nothing before.
- **Safety first**: nothing from a server or another person can make the program open, run or send anything on its own.
- **No new dependencies** unless a version says otherwise and you agree first.

Keys proposed below are free today: Control+K, Control+M, Control+E, Control+R, Control+I, Control+G and Control+B. F2 and Control+Shift+Z stay free for your own /bind choices.

---

Plans for versions 1.4 to 8.9, and the order they were made in, are in PLAN-ARCHIVE.md, word for word. They are all done.

---

## Version 9.0: fake channels left out of the channel list

**Done**, 12 December 2026, as one release (9.0), and confirmed by you with NVDA. You reported the channel list showing only fake channels.

**What you get:**
- 9.0: the channel list leaves out fake channels made to stop spam bots, says how many, and reminds you to refresh later.

**Your checklist:** in the CHANGELOG, version 9.0.

---

## Version 9.1: security fixes from GitHub issues 1 to 11

**Done**, 12 December 2026, as one release (9.1), and confirmed by you with NVDA. You asked me to review and fix the issues on GitHub.

**What you get:** fixes for backups, kept typing, link titles, signing in, file transfers and scripts (issues 1 to 11).

**Left for you:** issue 12 (signing, building on GitHub, immutable releases, and whether to install for the current user by default) and issue 13 (turning on private vulnerability reporting) need your GitHub account or a decision.

**Your checklist:** in the CHANGELOG, version 9.1.

---

## Version 9.2: one key for a channel's speech, off and on

**Done**, 12 December 2026, as one release (9.2), and confirmed by you with NVDA. You asked for keys to turn speech off and on per channel.

**What you get:** Control+Shift+9, or /speak toggle, turns the channel you are in silent, or back as it was.

**Your checklist:** in the CHANGELOG, version 9.2.

---

## Version 9.3: security fixes from GitHub issues 16 to 18

**Done**, 12 December 2026, as one release (9.3), and confirmed by you with NVDA. You asked me to fix the new issues 16, 17 and 18.

**What you get:** link titles really kept off your home network and stopped on time; files you offer safe on shared Wi-Fi; nothing typed to NickServ kept, however it was sent.

**Left for you:** issue 15 (GitHub settings) and issue 19 (a lock file, which needs pip-tools installed) wait for your OK. Pull request 14 (Mac support) waits for your decision.

**Your checklist:** in the CHANGELOG, version 9.3.

---

## Version 9.4: closing the channel list no longer crashes

**Done**, 12 December 2026, as one release (9.4), and confirmed by you with NVDA. You found that Escape on the channel list crashed the program.

**What you get:** the channel list's timers stop before the window closes, so Escape no longer crashes it.

**Your checklist:** in the CHANGELOG, version 9.4.

---

## Version 9.5: a choice of how often the typing click says the name

**Done**, 12 December 2026, as one release (9.5), and confirmed by you with NVDA. You asked why a name was said again and again, and for a choice.

**What you get:** "Say the name with the typing click" (Speech tab, Alt+9): every time, at most once a minute for each person, or never.

**Your checklist:** in the CHANGELOG, version 9.5.

---

## Version 9.6: the help in a window, line by line

**Done**, 13 December 2026, as one release (9.6), and confirmed by you with NVDA. You asked for an easier way to read /help with NVDA.

**What you get:** /help window, one sentence a line with search and Copy; and "F1 and /help open the help in a window" (Window tab, Alt+4, off at first).

**Your checklist:** in the CHANGELOG, version 9.6.

---

## Version 9.7: /motd

**Done**, 13 December 2026, as one release (9.7), and confirmed by you with NVDA. You asked for a command that passes /motd to the server.

**What you get:** /motd, which asks the server for its message of the day and reads it out.

**Your checklist:** in the CHANGELOG, version 9.7.

---

## Version 9.8: the separate windows as tabs

**Done**, 13 December 2026, as one release (9.8), and confirmed by you with NVDA. You asked for tabs for window management.

**What you get:** "Show the separate windows as tabs instead of a list" (Window tab, Alt+5, off at first).

**Your checklist:** in the CHANGELOG, version 9.8.

---

## Version 9.9: Control+F4 closes a tab

**Done**, 13 December 2026, as one release (9.9), and confirmed by you with NVDA. You asked for Control+F4 to close tabs.

**What you get:** Control+F4, or /closewindow, closes the window or tab you are in.

**Your checklist:** in the CHANGELOG, version 9.9.

---

## Version 9.10: your channel and server in the title bar

**Done**, 13 December 2026, as one release (9.10), and confirmed by you with NVDA. You asked for the title bar to say the version, your channel and the server.

**What you get:** "The title bar also says your channel and server" (Window tab, Alt+6, off at first), and "Moving to a window says its name without how many lines it has" (Alt+7, off at first).

**Your checklist:** in the CHANGELOG, version 9.10.

---

## Version 9.11: tabs on their own

**Done**, 13 December 2026, as one release (9.11), and confirmed by you with NVDA. You asked for tabs to work even with separate windows off.

**What you get:** the tabs choice (Window tab, Alt+5) turns separate windows on by itself.

**Your checklist:** in the CHANGELOG, version 9.11.

---

## Version 9.12: copying in What you missed, conversations and logs

**Done**, 13 December 2026, as one release (9.12), and confirmed by you with NVDA. You asked for copying and easier reading in What you missed, then in the conversation window and the chat log lists.

**What you get:** in those windows, Alt+P and Control+C copy, and Alt+T reads the line in full.

**Your checklist:** in the CHANGELOG, version 9.12.

---

## Version 9.13: the documents as Markdown

**Done**, 13 December 2026, as one release (9.13), and confirmed by you with NVDA. You asked for every .txt document to be Markdown, for good.

**What you get:** USER-GUIDE.md, RELEASE-NOTES.md, README.md, THIRD-PARTY-NOTICES.md and LICENSE.md.

**Your checklist:** in the CHANGELOG, version 9.13.

---

## Version 9.14: a locked build, and GitHub's protections

**Done**, 13 December 2026, as one release (9.14), and confirmed by you with NVDA. From jextern's issues 15 and 19, at your yes. Nothing in the program changes.

**What you get:** requirements-build.txt, the build's lock file, and four protections on GitHub.

**Your checklist:** in the CHANGELOG, version 9.14.

---

## Version 9.15: the cursor and notifications

**Done**, 14 December 2026, as one release (9.15), and confirmed by you with NVDA. Once, typing meant for Discord went into Simple IRC: most likely a notification was chosen, which brings the program forward with the cursor in the typing box. You asked for a choice about that, and for the cursor to go to the typing box by itself.

**What you get:** two choices on the Notifications tab of settings, both off at first: Alt+N, choosing a notification does not bring the program in front; Alt+Y, put the cursor in the typing box.

**Your checklist:** in the CHANGELOG, version 9.15.

---

## Version 9.16: channels that never hear you go away

**Done**, 14 December 2026, as one release (9.16), and confirmed by you with NVDA. You asked for channels such as #idlerpg to be left out when /away tells your channels.

**What you get:** "Never announce it in these channels" on the Away tab of settings, Alt+C, empty at first.

**Your checklist:** in the CHANGELOG, version 9.16.

---

## Version 9.17: rejoin every channel after a restart

**Done**, 14 December 2026, as one release (9.17), and confirmed by you with NVDA. You asked to be able to choose to join every channel again after closing the program, such as to install an update. Before this, a new start joined only each server's saved channels, plus the one you were in if Alt+3 was on, so channels joined by hand were lost.

**What you get:** "When the program starts, join again every channel I was in when I closed it" on the Window tab of settings, Alt+8, off at first.

**Your checklist:** in the CHANGELOG, version 9.17.

---

## Version 9.18: announce away in one channel only

**Done**, 14 December 2026, as one release (9.18), and confirmed by you with NVDA. The blufudge server disconnected you five times with "Attempted to global message (/amsg or /ame)", because telling your channels you went away sends the same line to every channel at once. You asked for a choice to announce it only in the channel you are in, and in channels you list.

**What you get:** on the Away tab of settings, "Announce it only in the channel I am in and the channels below", Alt+O, off at first, and "Also announce it in these channels", Alt+E, empty at first.

**Your checklist:** in the CHANGELOG, version 9.18.

---

## Version 9.19: first steps on Linux, with Orca

**Done on Windows**, 14 December 2026: you confirmed with NVDA that Windows works as before. Not yet tried on Linux. Your checklist is in the CHANGELOG, version 9.19.

**Planned:** You asked for Simple IRC to work with the Orca screen reader, which means running on Linux. Today it runs on Windows only. Nothing changes for Windows: every Linux part sits behind a "this is Linux" check, so the Windows program behaves exactly as before.

**How it would be built.** The same way as the Mac pull request from arfy8820 (number 21, still open): each Linux part is behind a `sys.platform == "linux"` check, which pyright understands, and the bits that differ by system live in small helpers, such as one that opens a folder. If that pull request is merged first, Linux uses its helpers; if not, they are made the same way so the two fit together.

**What would work on Linux, probably without much change:**

- Connecting, channels, messages, settings, logs, scripts, DCC: plain Python, nothing Windows in them.
- The window. wxPython on Linux uses GTK, and GTK tells Orca about text boxes, lists, buttons and menus. How well Orca reads each window is only known once tried.
- Speech. The speech library already supports Linux in the version we use (prismatoid 0.18.4): it can speak through Orca (Orca 49 or later) or through Speech Dispatcher, the usual Linux voices. Speech settings would offer "Automatic", "Orca" and "Speech Dispatcher" on Linux instead of the Windows choices. Whether braille goes through Orca is not known until tried.
- Notifications. wxPython shows them through the Linux desktop's own notifications.

**What needs small changes:**

- Where files are kept: a SimpleIRC folder inside your home's .config folder, the Linux custom, instead of AppData.
- Sounds: Windows plays them itself. On Linux the program would play the same sound files with paplay or aplay, programs most Linux desktops already have.
- Opening a folder (sounds, scripts, logs, downloads): xdg-open instead of Windows Explorer.
- Saved passwords: Windows locks them to your account. Linux has no such lock in the program yet, so at first it would not save a server password, and say so. Locking them later needs your choice.

**What would not work at first, and says "not on Linux yet" instead:**

- Going away when the computer is idle or locked. Each Linux desktop tells this differently; GNOME first, later.
- What's playing and the media keys commands. Linux players have their own standard (MPRIS); later.
- Battery and volume, the Windows spell checker, and the system tray (GNOME has no tray at all).

**New dependencies:** none for the program itself. But there is one catch to decide with you: wxPython has no ready-made Linux download on the usual Python site. It either builds itself on the Linux computer (slow, needs extra system packages) or comes from wxPython's own site, which has ready-made versions for Ubuntu and Fedora. You chose, on 14 December 2026: build it with pip, as the guide says, after installing the GTK 3 development packages.

**Not in this version:** an installer or single-file program for Linux. build_exe.py and installer.iss are for Windows. At first you run it from the source code, with a few typed commands written in the guide.

**Hotkeys:** Orca uses Insert or Caps Lock as its own key, and GNOME takes some Alt and Super keys. A few of the program's keys may clash; the first tries will show which.

**What can't be checked here:** this computer runs Windows, so nothing Linux can be run or heard here. The tests and pyright can check the Linux code is written correctly (pyright can be told to check as if on Linux), but whether it speaks and reads well needs someone on Linux with Orca.

**A first small version to try:** it starts on Linux, speaks with Orca, keeps its settings in the .config folder, plays sounds, connects to a server and joins a channel. Everything else that is Windows only says "not on Linux yet" and does no harm.

**Your checklist, once built:** on Windows with NVDA, that everything works as before. On Linux with Orca:

- The program starts, and Orca reads the window, the message list and the input box.
- Messages are spoken; Speech settings offer Automatic, Orca and Speech Dispatcher.
- A sound plays when a message comes in.
- Connect to a server, join a channel, send a message.
- /nowplaying and idle away say they are not on Linux yet.

---

## Version 9.20: macOS support, from arfy8820

**Done**, 14 December 2026, and confirmed by you with NVDA on Windows. arfy8820's pull request 21 adds macOS with VoiceOver. It passed every check on Windows and built the Windows release before it was merged.

**What you get on Windows:** everything as before, plus "Read the FastPlay window for playback reporting" on the Notifications tab, Alt+W, off at first. The desktop notification choice moved from Alt+W to Alt+D.

**Your checklist:** in the CHANGELOG, version 9.20.

---

## Version 9.21: fonts for parts of the window

**Done**, 15 December 2026, as one release (9.21), and confirmed by you with NVDA. You asked to be able to change the fonts of parts of the window, such as the people list.

**What you get:** /fonts, or Fonts in the File menu, a window listing the message list, the people list, the typing box and the windows list, each with "Choose font" (Alt+C) and "Default" (Alt+D). Nothing changes until you choose a font.

**Your checklist:** in the CHANGELOG, version 9.21.

---

## Versions 9.22 to 9.24: more ways to see and hear

**Done**, 15 December 2026, as one release (9.24), and confirmed by you with NVDA. You asked for all three new access ideas: quick text size keys, sounds as words, and your own colours.

**What you get:**

- 9.22: Control+Shift+Up and Down, or /textsize, make the text bigger or smaller.
- 9.23: "Show each sound as words in a status bar" on the Sounds tab, Alt+W, off at first.
- 9.24: "Colours of the text" on the Window tab, Alt+9, or /textcolours, usual colours at first.

**Your checklists:** in the CHANGELOG, versions 9.22, 9.23 and 9.24.

---

## Versions 9.25 and 9.26: a tidier Control+K and settings window

**Done**, 15 December 2026, as one release (9.26), and confirmed by you with NVDA. You asked to tidy the settings window, with choice boxes where checkboxes go together, and to put Control+K's actions in sections you can open and close. You chose both parts, and sections as the usual look with the long list as a choice.

**What you get:**

- 9.25: Control+K in 15 sections, such as Channels and People and nicknames. Searching still shows only the matches. "Show Control+K's actions as one long list" (Window tab, Alt+0), off at first, keeps the old list.
- 9.26: the Speech, Window and Keys tabs split into eight smaller tabs, and six pairs of checkboxes made into choice boxes. Your saved settings stay as they were.

**Your checklists:** in the CHANGELOG, versions 9.25 and 9.26.

---

## Version 9.27: leave out All messages

**Done**, 15 December 2026, and confirmed by you with NVDA. You asked whether the All messages window could go. It is the only list with separate windows off, so it stays, but "With separate windows, leave out All messages" (Window tab, Alt+A), off at first, takes it out of the list, the tabs, Control+Tab and Alt+1 to 9.

**Your checklist:** in the CHANGELOG, version 9.27.

---

## Version 9.28: the cursor stays in the typing box with tabs

**Done**, 15 December 2026, and confirmed by you with NVDA. You found that with separate windows as tabs, the cursor kept landing on the tabs instead of the typing box. On Windows, changing the tab moves the cursor onto the tabs by itself; now it goes back where you were.

**Your checklist:** in the CHANGELOG, version 9.28.

---

## Version 9.29: which sounds keep their own choice

**Done**, 15 December 2026, and confirmed by you with NVDA. People leaving still beeped after you imported a pack, because that sound had its own choice, Standard. "Tell me which sounds keep their own choice when I change the sound pack" (Sounds tab, Alt+T), off at first, names them whenever you change pack.

**Your checklist:** in the CHANGELOG, version 9.29.

---

## Version 9.30: a command for sounds as words

**Done**, 15 December 2026, and confirmed by you with NVDA. You asked for a command for sounds as words, to find out where a beep comes from. /soundwords, Control+Shift+8, or the File menu turns it on or off.

**Your checklist:** in the CHANGELOG, version 9.30.

---

## Versions 9.31 to 9.33: tools for operators, and joins and leaves

**Done**, 15 December 2026, and confirmed by you with NVDA. You asked to add everything missing for operators and for joins, parts and quits.

- 9.31: /op, /deop, /voice, /devoice, /unban, /kickban, /quiet and /unquiet.
- 9.32: "Joins, leaves and nickname changes in every channel" (Speech details tab, Alt+9); Control+E still chooses for one channel.
- 9.33: "Always hide these, in every channel" (Alt+3): joins, leaves, quits and nickname changes, each on its own.

**Your checklists:** in the CHANGELOG, versions 9.31, 9.32 and 9.33.

---

## Version 9.34: the cursor stays in the typing box with tabs, again

**Done**, 15 December 2026, and confirmed by you with NVDA. You found the cursor still landed in the tab list. Windows puts it on the tab's empty page, not always on the tabs, and 9.28 only checked the tabs. Now both are checked.

**Your checklist:** in the CHANGELOG, version 9.34.

---

## Version 9.35: what the audit found

**Done**, 15 December 2026, and confirmed by you with NVDA. You asked for an audit of all the code. No security problems or broken code. Scripts are really off at first now, as the documents said; the release check runs again; the guide lists the commands and keys it missed; the tests never beep.

**Your checklist:** in the CHANGELOG, version 9.35.

---

## Version 9.36: make your own certificate

**Done**, 15 December 2026, and confirmed by you with NVDA. /makecertificate makes a certificate in plain Python (no new package) and sets the server you are on to use it, so NickServ signs you in with no password saved.

**Your checklist:** in the CHANGELOG, version 9.36.

---

## Version 9.37: /update can offer to download and install

**Done**, 15 December 2026, and confirmed by you with NVDA. A Privacy tab choice, off at first: when /update finds a new version, it asks whether to download the installer, checks it against the release's checksums, saves it in your downloads folder, then asks whether to update now: yes runs the installer with no screens, replacing what changed, and the program starts again after.

**Your checklist:** in the CHANGELOG, version 9.37.

---

## Version 9.38: updating never closes the program too soon

**Done**, 15 December 2026, and confirmed by you with NVDA, including updating from 9.38 to 9.40. Found while checking pull request 24. "Update now" asks about anything not sent yet before it starts the installer, and the program closes only once Windows has allowed the update. If it is not allowed, the program stays open and says so.

**Your checklist:** in the CHANGELOG, version 9.38.

---

## Version 9.39: updating on macOS, from arfy8820

**Done**, 15 December 2026, and confirmed by you with NVDA on Windows. Updating on a Mac has not been tried yet. arfy8820's pull request 24 lets /update download and install the Mac version. Mac copies look for new versions on arfy8820's GitHub page, which you chose; Windows and Linux copies still use yours.

**Your checklist:** in the CHANGELOG, version 9.39.

---

## Version 9.40: stable and development versions

**Done**, 15 December 2026, and confirmed by you with NVDA. A Privacy tab choice, off at first, looks for development versions as well as stable ones. /update stable and /update development choose for one check. Development versions go in one GitHub pre-release with the tag "development".

**Your checklist:** in the CHANGELOG, version 9.40.

---

## Version 9.41: Enter in the people list

**Done**, 15 December 2026, and confirmed by you with NVDA. Windows kept Enter for itself, so it did nothing in the people list, the Windows list and the tabs. They now ask Windows for it (list_keys.py), and Tab moves on as before.

**Your checklist:** in the CHANGELOG, version 9.41.

---

## Version 9.42: stay in your usual channel, and copy any line

**Done**, 16 December 2026, and confirmed by you with NVDA. Out first as development version 9.41.1, then in stable 9.42 on 16 December 2026, with 9.41.2 and 9.41.3 below. A choice in each server's window, off at first, so a /join among the commands sent after connecting no longer puts its channel in front. Also, Control+C in the message list, its menu, and /copyline copy the line you are on, whatever it is. The server's window also asks before saving two commands on one line.

**Your checklist:** in the CHANGELOG, version 9.42.

---

## Version 9.41.2: how long the computer has been on

**Done**, 16 December 2026, and confirmed by you with NVDA. A development version, to go into stable 9.42: /pcuptime says only how long the computer has been on.

**Your checklist:** in the CHANGELOG, version 9.41.2.

---

## Version 9.41.3: development versions in a new place

**Done**, 16 December 2026, and confirmed by you with NVDA. GitHub never lets a published release be replaced, so each development version is now its own pre-release with its own tag, and the program finds the newest in GitHub's list of releases.

**Your checklist:** in the CHANGELOG, version 9.41.3.

---

## Version 9.43: their time, birthdays and votes

**Done**, 16 December 2026, and confirmed by you with NVDA. Made as 9.42.1 to 9.42.3, and together the stable version 9.43. You chose them from a list of ideas. The fourth idea, someone's earlier nicknames, was left out: /nicks already says them.

- 9.42.1: /theirtime (Alt+Shift+0 for the message you are on) says what time it is for someone.
- 9.42.2: /birthday (Control+Shift+Enter) keeps birthdays, and says them on the day.
- 9.42.3: /poll (Control+S for the score) counts votes in a channel.

**Your checklist:** in the CHANGELOG, versions 9.42.1 to 9.42.3.

---

## Version 9.44: security fixes from a review

**Done**, 16 December 2026, and confirmed by you with NVDA. Made as 9.43.1, and now the stable version 9.44: link titles can no longer freeze the program, a restored backup cannot send a password another way, folders on other computers are refused however they are written, and Windows' own programs are started by their whole path. An audit then added: certificate files on other computers are refused, /poll counts on after /connect, /theirtime knows South Korea and New Delhi as places, and hidden messages' link titles are not said.

**Your checklist:** in the CHANGELOG, version 9.43.1.

---

## Version 9.44.1: your Claude usage, for people who ask

**Done**, 16 December 2026, and confirmed by you with NVDA. Part of the stable version 9.45. You asked for a way people can request your Claude usage: !usage is answered with a notice, off until you choose it, as the away reply is. /claudeusage (Alt+Shift+F12) says it to you. The figures come from a file the plain-usage mod saves.

**Your checklist:** in the CHANGELOG, version 9.44.1.

---

## Version 9.44.2: asking other people for their Claude usage

**Done**, 16 December 2026, and confirmed by you with NVDA. Part of the stable version 9.45. /claudeusage bob asks one person privately, and /claudeusage ask asks the channel. /claudeusage send has your name, and when each allowance resets.

**Your checklist:** in the CHANGELOG, version 9.44.2.

---

## Version 9.45.1: telling people where to get plain-usage

**Done**, 16 December 2026, and confirmed by you with NVDA. Part of the stable version 9.46. /claudeusage link says it in the channel, and !plainusage is answered with a notice, off until you choose it.

**Your checklist:** in the CHANGELOG, version 9.45.1.

---

## Version 9.46.1: /claude usage with a space, and shuffle on, off or status

**Done**, 16 December 2026, and confirmed by you with NVDA. Part of the stable version 9.47. /claude usage send, typed with a space, now does the same as /claudeusage send. /media shuffle on, off and status set shuffle or say how it is set, read back from the player and put in the message list.

**Your checklist:** in the CHANGELOG, version 9.46.1.

---

## Version 9.46.2: sharing a server with a friend

**Done**, 16 December 2026, and confirmed by you with NVDA. Part of the stable version 9.47. From Fudge's suggestion. /sharelink copies an IRC link to the server and channel you are in, without your nickname or passwords. /addserver opens the Add server window filled in from a link you copied; nothing is added until you press OK. Both are in the File menu.

**Your checklist:** in the CHANGELOG, version 9.46.2.

---

## Version 9.47.1: fixes from checking all the code

**Done**, 16 December 2026, and confirmed by you with NVDA. Part of the stable version 9.48. A check of all the code, old and new, for bugs, wiring and security, with each problem it found fixed and tested. Mac and Linux parts were not tried on those computers.

**Your checklist:** in the CHANGELOG, version 9.47.1.

---

## Version 9.47.2: media controls in the actions list

**Done**, 16 December 2026, and confirmed by you with NVDA. Part of the stable version 9.48. The actions list (Control+K) has a Media controls section, with the player, volume, sleep timer and what is playing, taken out of Tools and fun.

**Your checklist:** in the CHANGELOG, version 9.47.2.

---

## Version 9.48.1: bot messages and notices in a hidden buffer of their own

**Done**, 17 December 2026, and confirmed by you with NVDA. A test version. /bots on, off at first, keeps bot messages and notices out of the reading keys; Alt+Page Up and Alt+Page Down read them.

**Your checklist:** in the CHANGELOG, version 9.48.1.

---

## Version 9.48.2: bot messages are only in the bot buffer

**Done**, 17 December 2026, and replaced by version 9.49, which does this too and which you confirmed. A test version. While /bots is on, new bot messages and notices are in no other buffer, list or window.

**Your checklist:** in the CHANGELOG, version 9.48.2.

---

## Version 9.49: six reading buffers, and copy and paste on Control+1 to 0

**Done**, 17 December 2026, and confirmed by you with NVDA. Chat, Mentions, Private messages, Services, Bots and Members replace the old buffers. Alt+Home and Alt+End move between them, and Alt+Shift+Left and Right read. Your own messages in them, and copy and paste with Control+1 to 0, are off at first.

**Your checklist:** in the CHANGELOG, version 9.49.

---

## Version 9.49.1: a Buffers tab in Settings

**Done**, 17 December 2026, and confirmed by you with NVDA. The settings for the reading buffers move from the Reading keys tab to a Buffers tab of their own, and /settings buffers opens it. Any other tab's name works too, and Control+K has a Settings tabs section with all sixteen. One choice box on the new tab, and /buffer keys, picks which keys read the buffer you are in: Up and Down, Left and Right, the number row, all three, or none.

**Your checklist:** in the CHANGELOG, version 9.49.1.

---

## Version 9.49.2: no more taking Windows for granted

**Done**, 17 December 2026, and confirmed by you with NVDA. The tests no longer use Windows paths or expect Windows, and what the program says names the system it is on. On Linux, /battery, /pc, /pcuptime and /morse work, and sound packs are found whatever their capitals. The whole program was then tested on a real Linux, window and all, and what that found was fixed: the typing box losing half-typed text, and lists and boxes without names for Orca.

**Your checklist:** in the CHANGELOG, version 9.49.2.

---

## Version 9.49.3: spelling on Linux

**Done**, and confirmed by you on 17 December 2026. Control+D and /spell use Enchant on Linux, with the dictionary for your language. Also fixed, from a check of the code: places after an emoji in the typing box, and a Downloads folder that was moved or has another name.

**Your checklist:** in the CHANGELOG, version 9.49.3.

---

## Version 9.49.4: buffer keys that really go off, and three small faults

**Done**, and confirmed by you on 17 December 2026. From a check of all the code: the cursor's place in the warning about two commands on one line, long file names in other alphabets on Linux and Mac, and a sum with no answer in /calc. Choosing only some keys to read the buffer now switches Control+Up and Down off too. A server's window warns about a command in Channels to join, such as #idlerpg/msg.

**Your checklist:** in the CHANGELOG, version 9.49.4.

---

## Version 9.49.5: no false speech errors with Orca

**Done**, and confirmed by you on 17 December 2026 on Windows; Orca still to be confirmed. From issue 25, jextern's test with Orca on 9.49.1: a speech error line no longer follows every message when Orca did speak, and Tab no longer stops on an empty place behind the window tabs on Linux. A real speech error still shows. Also arfy's pull request 26: places after an emoji are right on a Mac too. And Control+1 to 9 read your own messages when they are in the buffers.

**Your checklist:** in the CHANGELOG, version 9.49.5.

---

## Version 9.50: send a link to what you are playing

**Done**, and confirmed by you with NVDA on Windows on 17 December 2026. You asked for a key that gives the channel a link to what you are playing. Alt+comma, or /nowplaying link, sends the song and its page when the browser shows one, or a YouTube search for it when the player gives no link. Also, the first run with the real Orca, on Ubuntu: the lists now have their names, and Alt+M and Alt+N go into them.

**Your checklist:** in the CHANGELOG, version 9.50.

---

## Version 9.51: an easier way to install on Linux

**Made**, 18 December 2026, not yet confirmed. You asked for the first of four Linux ideas: an easier way to install. A download with everything inside, installed by `sh install.sh` with no administrator password, into the applications menu and as the command simple-irc. build_linux.py builds it inside Debian 12, in Docker.

**Left for later, if Linux users ask:** saving server passwords, now playing and media keys, going away when idle, and /update installing on Linux.

**Your checklist:** in the CHANGELOG, version 9.51.

---

## Version 9.52: saving server passwords on Linux

**Done**, and confirmed by you with NVDA on Windows on 18 December 2026; checked here with a real GNOME Keyring on Linux. The first of six Linux versions you asked for ("all of them"): 9.52 passwords, 9.53 going away when idle or locked, 9.54 now playing and media keys, 9.55 /volume and /wifi, 9.56 /update installing, 9.57 a download for ARM computers. The system tray is left out.

A Privacy tab box, Linux only and off at first, saves server passwords locked with a key kept in the desktop's keyring, through libsecret and ctypes: nothing new to install.

**Your checklist:** in the CHANGELOG, version 9.52.

---

## Version 9.53: going away by yourself on Linux

**Done**, and confirmed by you with NVDA on Windows on 18 December 2026. The second of the six Linux versions. linux_idle.py asks the desktop over D-Bus, through GLib with ctypes: GNOME's idle monitor, or the X screen saver extension on X11, for how long the computer has been unused; logind's LockedHint or the screen saver for locked. KDE on Wayland has no reliable idle time, so only locking works there. Tested here in Docker with a pretend X11 screen and a real D-Bus; not yet with GNOME itself. Also from jextern on issue 25: Orca said "People" twice for the People list; now once.

**Your checklist:** in the CHANGELOG, version 9.53.

---

## Version 9.54: now playing and media keys on Linux

**Done**, and confirmed by you with NVDA on Windows on 18 December 2026. The third of the six Linux versions. linux_media.py asks players over MPRIS, through the D-Bus helper in linux_idle.py (which now reads lists, dictionaries and text, and sends numbers and variants), and writes the answers as the same lines the Windows script prints, so now_playing.py reads them on every system. /nowplaying, /media, the sleep timer and "Tell me when the song playing changes" all work. Tested with a pretend player on a real D-Bus in Docker; not yet with a real player.

**Your checklist:** in the CHANGELOG, version 9.54.

---

## Version 9.55: /volume and /wifi on Linux

**Done**, and confirmed by you with NVDA on Windows on 18 December 2026. The fourth of the six Linux versions. linux_volume_wifi.py asks wpctl (PipeWire) or pactl (PulseAudio) for /volume, and nmcli (NetworkManager) for /wifi, in English, and says plainly when one is missing or the sound system is not running. battery_volume.py and pc_flip_wifi.py use it on Linux. Tested with pretend tools everywhere, and on Linux in Docker for the messages; not yet with real PipeWire or NetworkManager.

**Your checklist:** in the CHANGELOG, version 9.55.

---

## Version 9.56: /update installs on Linux

**Done**, and confirmed by you with NVDA on Windows on 18 December 2026. The fifth of the six Linux versions. With the download offer ticked, /update downloads this computer's .tar.gz, checks it, and linux_update.py unpacks it beside the program and runs its install.sh once the program has closed, then starts it again. Only copies installed with install.sh are updated. Tested on Linux in Docker with the real install.sh; the first real test is updating from 9.56 to the next release.

**Your checklist:** in the CHANGELOG, version 9.56.

---

## Version 9.57: a Linux download for ARM computers

**Done**, and confirmed by you on 18 December 2026. The last of the six Linux versions. build_linux.py --arm builds SimpleIRC-<version>-linux-aarch64.tar.gz in the ARM copy of Debian 12 (image simpleirc-linux-build-aarch64). Built with Docker imitating ARM: --check passed, and install.sh installed it and it ran. To release it, build both downloads before publishing, so both are in the checksums file. Not yet tried on a real ARM computer.

**Your checklist:** in the CHANGELOG, version 9.57.

---

## Version 9.58: windows too tall for a small Linux screen

**Done**, and confirmed by you with NVDA on Windows on 19 December 2026. Made after Storm asked for Linux fixes. On a screen 768 dots high the Add server window lost OK and Cancel off the bottom, and some settings tabs lost their last boxes. Both windows now scroll on Linux when they do not fit (linux_small_screen.py). Also, the program itself now asks for TLS 1.2 or newer (tls.py), as some Linuxes' own Python sets no limit.

**Your checklist:** in the CHANGELOG, version 9.58.

---

## Version 9.59: your own server the first time

**Done**, and confirmed by you with NVDA on Windows on 19 December 2026. Storm suggested it, wanting to start on irc.stormux.org. The first time the program runs, the list of networks now begins with "Add your own server", which opens the Add server window (first_run.py, network_choice.py). You asked for Libera not to be built in either: no server is set up until you choose one, and Libera is one network in the list like the rest. Servers already saved are not touched.

**Your checklist:** in the CHANGELOG, version 9.59.

---

## Version 9.60: server and buffer switch together

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. With separate windows on, changing the active server now shows its
current channel or its status window. Control+1 to 9 and Control+0 now follow
the new server and channel. You asked for this so server changes also change
the buffer being read.

**Your checklist:** in CHANGELOG, version 9.60.

---

## Alongside: the tests on GitHub

Written 17 December 2026. You asked for this. For every pull request and every push to main, GitHub runs the tests on Windows, macOS and Linux (.github/workflows/tests.yml). It only tests: it cannot change or publish anything. On its first run macOS and Linux passed. Windows failed one test of 2168, only because the release build's own packages were not installed there; they are now. Not covered: how anything sounds with NVDA, VoiceOver or Orca.

---

## Version 9.61: GTK accessibility for Orca and Cthulhu

**Done.** Linux only; not yet confirmed by a person. The Linux controls use GTK 3 and AT-SPI names so Orca and Cthulhu can
read them. Cthulhu is now a separate Speech choice, and Automatic calls it by
name when it is running. Cthulhu now receives speech, interruption and braille
through its native D-Bus service. Orca continues through Prism. Both run through
the queue that keeps speech away from the window thread. The Cthulhu checklist
passes, including the GTK names and native speech calls.

**Your checklist:** in CHANGELOG, version 9.61.

---

## Version 9.62: Alt+N and Alt+T when windows are tabs on Linux

**Done**, and confirmed by jextern with Orca 50.3 on Linux on 20 December 2026. Linux only. On Linux, Alt+N and Alt+T now focus the visible Windows pane and
typing box directly. This avoids GTK sending the Windows mnemonic to the hidden
list when tabs are on. A Cthulhu 2026.12.01 Linux checklist with tabs enabled
passed 8/8, including Alt+N, Alt+T and sending a message. Orca passed 8/8 too.
Thanks to jextern for reporting the freeze and spelling out how to reproduce it.

**Your checklist:** in CHANGELOG, version 9.62.

---

## Version 9.63: a neutral default nickname

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. New and incomplete server profiles now use Guest instead of Apple.
Existing saved nicknames are kept, and first-run setup still asks for a nickname.

**Your checklist:** in CHANGELOG, version 9.63.

---

## Version 9.65: people in a private chat

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. The People list now shows both people in a private conversation, so
the other person's message shortcuts work there. Channel-only operator actions
are hidden in private chats.

**Your checklist:** in CHANGELOG, version 9.65.

---

## Version 9.64: Linux shortcuts that GNOME lets through

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. The Linux keys are not yet tried on a real GNOME desktop. The six defaults jextern found are replaced on Linux with the keys
you chose. Windows and Mac defaults stay the same; saved custom keys remain
in place. /keys and /keyhelp read the actual platform bindings. Other GNOME
global shortcuts were checked against the current defaults; no other clashes
were found. Thanks to jextern for the real GNOME test.

**Your checklist:** in CHANGELOG, version 9.64.

---

## Version 9.66: one list of Windows device names, and tidier message commands

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. From the private proposal on duplicate code,
which you approved. Received files and chat logs now share one list of names Windows keeps
for devices (paths.py); the chat log list had drifted and missed CONIN$, CONOUT$, COM and LPT
with a raised 1 to 3, and "CON .txt". Six person commands and the two link commands in
review_buffer.py now share small helpers (sender_here, server_of, links_here). Nothing you hear
or press changes.

**Your checklist:** in CHANGELOG, version 9.66.

---

## Version 9.67: safer backup restore, and one loop for channel settings

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. From the private proposal on the fresh eyes
audit, which you approved. Restoring a backup turns down file names Windows keeps for
devices (backup.py, allowed), so a changed backup cannot stop a restore partway. The four
per-channel settings cleaners in settings_store.py share one loop (clean_place_table).
Nothing you hear or press changes.

**Your checklist:** in CHANGELOG, version 9.67.

---

## Version 9.68: /makecertificate made by the cryptography package

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. Part 2 of the private proposal on
well-known packages, which you approved on 22 December 2026 with no setting.
certificate_maker.py now uses cryptography (51.0.1, pinned in pyproject.toml and locked
with checksums in requirements-build.txt) in place of our own prime finding and DER
writing. The file is the same: a CERTIFICATE block and an RSA PRIVATE KEY block. The
built program's --check now makes a small certificate too.

Next, from the same proposal: 9.69, saved passwords on Linux locked by cryptography
(AES-GCM), still reading the old way; 9.70, proxies by python-socks.

**Your checklist:** in CHANGELOG, version 9.68.

---

## Version 9.68.1: the most serious faults two audits found

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. You approved it on 22 December 2026: numbers
1 to 9 of the spot audit, and findings 2 and 3 of the security review (passwords in chat
logs, and restored backups switching scripts on). The tests are in
tests/test_fixes_9_68_1.py. 9.69 and 9.70 are still next, as above.

**Your checklist:** in CHANGELOG, version 9.68.1.

---

## Version 9.68.2: easier to see

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. You asked on 22 December 2026 for fixes that help sighted people
and people with low vision, only where they also leave the screen readers alone. The tests
are in tests/test_easier_to_see.py. 9.69 and 9.70 are still next, as above.

**Not done, as it could change what a screen reader reads or how it moves:** a sideways scroll
bar for long messages, as on Windows it changes what Left, Right and Page Down do in the
message list; colours for names and mentions, which need a different kind of list; Windows dark mode, as somebody reported that NVDA then
reads checkboxes as buttons; the numbers after some settings, such as (7); and two rows of
tabs in settings.

**Your checklist:** in CHANGELOG, version 9.68.2.

---

## Version 9.68.3: the first five faults of the high audit

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. You approved it the same day: numbers 33 to 37 of
the high audit (channels lost on a shaky connection, /register and a saved password, Control+J
and /hidewords, restoring locked channels, and file transfers after /disconnect). The tests are
in tests/test_fixes_9_68_3.py. 9.69 and 9.70 are still next, as above. Numbers 38 to 48 are open.

**Your checklist:** in CHANGELOG, version 9.68.3.

---

## Version 9.68.4: history, clock changes and safer saving

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. You approved it the
same day: numbers 18, 19 and 32
of the spot audit (/history finds older messages, clock times when the clocks change, and
saving that is safe in a power cut). The tests are in tests/test_fixes_9_68_4.py. 9.69 and 9.70
are still next, as above.

**Your checklist:** in CHANGELOG, version 9.68.4.

---

## Version 9.68.5: six smaller faults from the audits

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. You said "next" the
same day: numbers 10, 16 and 21
of the spot audit, and 38, 39 and 41 of the high audit (a slow /nowplaying, questions before
sending, long pastes, your nickname after a drop, part-finished downloads, and closing with
/later messages waiting). The tests are in tests/test_fixes_9_68_5.py. 9.69 and 9.70 are still
next, as above.

**Your checklist:** in CHANGELOG, version 9.68.5.

---

## Version 9.68.6: the fresh eyes audit

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. You said "fix them
all" the same day: numbers 49 to 61 of the fresh eyes audit (/motd and the friends list, chat logs in a restore,
lines sent from a status window, what is kept of what you typed, a keyring that fails, three
threading faults and five smaller ones). The tests are in tests/test_fixes_9_68_6.py. 9.69 and
9.70 are still next, as above.

**Your checklist:** in CHANGELOG, version 9.68.6.

---

## Version 9.69: saved passwords on Linux locked by the cryptography package

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. Part 1 of the private proposal on well-known packages, which
you approved on 22 December 2026 with no setting. linux_keyring.py now locks with AES-GCM from
cryptography in place of our own HMAC-SHA256 way. The key in the desktop's keyring is the same
one. What 9.52 to 9.68.6 locked still opens, and the next save locks it the new way. Windows and
Mac are as they were. The built program's --check now locks and opens a test password too. The
tests are in tests/test_linux_keyring.py.

Next, from the same proposal: 9.70, proxies by python-socks.

**Your checklist:** in CHANGELOG, version 9.69.

---

## Version 9.70: proxies, including Tor, by the python-socks package

**Done**, and confirmed by you with NVDA on Windows on 22 December 2026. Part 3 of the private
proposal on well-known packages, which you approved on 22 December 2026. network/proxy.py now lets python-socks 3.2.2 do the talking to
SOCKS5 and web proxies. It still reads the proxy box, opens the connection, reads a web proxy's
answer to its end, and says in plain words what went wrong, Tor's own reasons included. The
server's name is still only ever looked up by the proxy. The tests are in tests/test_privacy.py.

That was the last approved part of the proposal.

**Your checklist:** in CHANGELOG, version 9.70.

---

## Version 9.71: asking before your password is sent

**Done**, and confirmed by you with NVDA on Windows on 23 December 2026. Number 4 of the security review, which you asked for on
22 December 2026. With "Sign in without sending my password" ticked, network/sasl_login.py now asks
before it falls back to sending the password, and ui/password_question.py shows the question. It
asks too before NickServ is sent the password to get your nickname back. The answers are never saved. The tests are in tests/test_password_question.py and tests/test_scram.py.

**Your checklist:** in CHANGELOG, version 9.71.

---

## Version 9.72: eight small faults from the audits

**Done**, and confirmed by you with NVDA on Windows on 23 December 2026. The first batch of the small faults still open from the audits
of 22 December 2026, which you said yes to on 23 December 2026: numbers 11, 12, 13, 14, 17, 22, 42
and 43. A chat line is now taken apart in one place, network/said_lines.py. The tests are in
tests/test_fixes_9_72.py.

Still open from the audits: 15, 20, 23 to 31, 40 and 44 to 48, and a file transfer left out of
reach when its server is removed.

**Your checklist:** in CHANGELOG, version 9.72.

---

## Version 9.73: eight more small faults from the audits

**Done**, and confirmed by you on 23 December 2026. The second batch, which you said yes to on 23 December 2026:
numbers 20, 23, 24, 25, 26, 40, 44 and 45. The tests are in tests/test_fixes_9_73.py.

Still open from the audits: 15, 27 to 31 and 46 to 48, and a file transfer left out of reach when
its server is removed.

**Your checklist:** in CHANGELOG, version 9.73.

---

## Version 9.74: the last small faults from the audits

**Done**, and confirmed by you on 23 December 2026. The third batch, which you said yes to on 23 December 2026:
numbers 15, 27 to 31 and 46 to 48, and file transfers on a server you remove. The tests are in
tests/test_fixes_9_74.py.

That was the last of the small faults. Still open from the reviews: updates are not signed.

**Your checklist:** in CHANGELOG, version 9.74.

---

## Version 9.75: the publisher name, and the missing licences

**Done**, 23 December 2026, and confirmed by you. The Windows installer's publisher is SympleIRC, as you
asked, and so is the copyright holder in the licence. The downloads carry the licences of everything inside. It is meant to be the next stable release, the first since 9.65.

**Your checklist:** in CHANGELOG, version 9.75.

---

## Version 9.76: tidier Python packaging, and licence headers

**Done**, 23 December 2026, and confirmed by you. Numbers 63 and 64 of the packaging audit, as you asked: a
Python source package cannot take private files, and the Python package has the program's version number. Numbers 65
to 72 are still open. Every code file also starts with a licence header, as you asked.

**Your checklist:** in CHANGELOG, version 9.76.

---

## Version 9.77: a portable installer

**Done**, 23 December 2026, and confirmed by you. You asked for a portable installer.

**What you get:** a second Windows installer that puts the program and its settings together in a folder you choose,
such as on a USB stick, and tells Windows nothing about it. /update in a portable copy downloads that installer.

**Your checklist:** in CHANGELOG, version 9.77.

---

## Alongside: the rare test crash

Once in about 64 full test runs, the tests crashed. The tests now record where a crash happens.

**Found, 8 December 2026: not the program.** The record always pointed inside Python's own code (dataclasses.fields), never the program's. A 40-line script with no project code at all crashes or goes wrong within a second, nearly every run, on Python 3.15.2 and 3.14.3, on the fast cores and the efficiency cores alike. Python 3.13 never failed the same script. It goes wrong at a different moment each run, even with Python's random seed fixed, which a bug in Python would not do, and nobody else reports anything like it. The computer has an Intel Core i9-14900KF, a processor family known to become unstable; Intel's fix (microcode 0x12F) is loaded, but it cannot undo damage done before it. So the likely cause is the processor, and the program needs no change. Until it is sorted out, a rare crash in the tests is not a reason to hold back a version.

**Getting worse, 11 December 2026.** It broke about one full test run in three, and refused commits twice in a row. Windows logged the processor reporting its own errors on 3 and 8 December ("Corrected Machine Check, Internal parity error, Processor Core"), and other programs crash too, Microsoft Defender among them. The real fix is a replacement processor: Intel's warranty for this fault runs 5 years from purchase.

**Until then, check.py copes with it** (you asked for this). When the tests fail only the way this fault does (Python crashing inside its own files, or failures that all happened in its dataclasses code), check.py says so and runs the tests again, at most twice more. Any other failure still fails at once, so a real bug still stops a commit. tests/test_check_script.py checks it tells the two apart.

**Kept off the bad core, 19 December 2026** (you asked for this). The crash broke six full test runs in a row and refused 9.58 twice; the published 9.57 crashed the same way. Windows had written down two processor errors, on 3 and 8 December, both on the same core, the sixth fast one. With that core kept busy by something else, the tests that crash passed 36 times out of 36 on the other cores. So on a computer with this processor, check.py now keeps the tests off that core and says so. GitHub and every other computer still use every core. This avoids the fault in the tests; it does not mend the processor, and other programs still use that core.

---

