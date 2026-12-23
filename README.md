SIMPLE IRC CLIENT
An accessible IRC client with NVDA support on Windows, VoiceOver support on
macOS, and initial Orca support on Linux. It can connect to several IRC servers
at the same time.

## RUN FROM SOURCE

Install Python 3.13, 3.14 or 3.15. In the project folder, create a local
environment with `python -m venv .venv` (use `python3` on macOS or Linux). Activate
it with `.venv\Scripts\Activate.ps1` in Windows PowerShell or
`source .venv/bin/activate` in a macOS or Linux terminal. Then run:

    python -m pip install -e .
    python main.py

If you already use [uv](https://docs.astral.sh/uv/getting-started/installation/),
you can create the same environment with `uv venv` and install the project
with `uv pip install -e .`. Activate the environment and use the same
`python main.py` command.

## RUN A STANDALONE RELEASE

On Windows, run the setup executable, run the portable setup executable to put the
program and its settings in one folder, such as on a USB stick, or unzip the release
and open SimpleIRC.exe. On macOS, unzip the release for your Mac (`arm64` for Apple
silicon or `x86_64` for Intel) and open SimpleIRC.app. macOS 11 or later is
required. Standalone releases include their own Python and dependencies.

The first run asks for your nickname. Settings, sounds, scripts and logs live
in `%APPDATA%\SimpleIRC` on Windows and
`~/Library/Application Support/SimpleIRC` on macOS. Windows uses Data
Protection and macOS uses the login Keychain for saved passwords. When
moving settings between systems, re-enter saved passwords, locked
connection commands and channel keys.

The update checker reads the existing version file and gives the
[GitHub releases page](https://github.com/liseo21/SympleIrc/releases/latest)
when a newer version is available.

## MAC ACCESSIBILITY AND SHORTCUTS

- Use Command+comma for Settings, Command+K for Actions, Command+F to find
  messages, and Command+Q to quit. The Speech tab offers automatic speech,
  VoiceOver, or a macOS system voice.
- The Go menu focuses the typing box with Command+Option+I, Messages with
  Command+Option+M, People with Command+Option+P, or Windows with
  Command+Option+N. Use Control+Tab or Control+Shift+Tab to cycle separate
  IRC windows or tabs. Command+W closes the current IRC window.
- Command+Option+Shift+Up or Down reviews all messages.
  Command+Option+Left or Right reviews chat. Command+Option+Up or Down
  follows the last speaker. Option+Delete deletes a word, and the Keys tab
  can make Simple IRC announce it. Use /keys or /keyhelp for the current bindings.
- The Notifications tab offers desktop notifications and Dock attention.
  When you choose to keep running in the Dock, selecting the Dock icon
  reopens the window. /spell uses macOS spelling. Folder commands such as
  /logs and /downloads open Finder.
- On macOS, /nowplaying reads FastPlay, Music, Spotify, VLC, and supported
  browser services such as YouTube,
  Deezer, and Amazon Music. See [Now Playing](USER-GUIDE.md#now-playing) for
  setup. /media controls Music and Spotify on the Mac.
- /wifi can report signal strength when macOS withholds the network name.

The [User Guide](USER-GUIDE.md) covers all three platforms.

On Linux, with the Orca screen reader (a first try, since 9.19): see "On
Linux, with Orca" in USER-GUIDE.md. Since 9.51 there is a download with
everything inside, and `sh install.sh` installs it without an administrator
password. Settings are then kept in the SimpleIRC
folder inside `$XDG_CONFIG_HOME` when it is an absolute path, or inside
`~/.config` by default.

## SOUND PACKS
    A sound pack is a folder inside the sounds folder (/soundsfolder opens it),
    holding WAV files named after the sounds: message.wav, mention.wav,
    private.wav, join.wav, leave.wav, connect.wav, disconnect.wav, notify.wav, sent.wav,
    notice.wav, invite.wav, kicked.wav, dcc.wav, reply.wav and reaction.wav. A pack
    needs only the ones you want to change; the rest play the standard sound.
    The folder's name is the pack's name. Swap a file and it plays next time.
    F6, or /soundpack next, goes to the next pack. F7, or /sound join next,
    and F8, or /sound leave next, choose the sounds for people joining and
    leaving, including off. /sound on its own says every sound. The settings
    window's Sounds tab lists every sound, and plays each as you move to it.
    Control+F7 and Control+F8 make the pack quieter and louder; Control+F6
    makes the channel you are in play every sound, quieter, only mentions, or
    none. A pack can be a zip file put in the sounds folder: only its WAV files
    are taken, straight into the new pack's folder.

## IRCV3
    Servers with IRCv3 are asked what they can do as you connect. Without you
    doing anything: each line shows the time the server sent it, the people
    list shows everyone's ranks and who is away, and someone's address
    changing no longer looks like them leaving and coming back.
    /caps says what is switched on. F9, or /history, asks for messages
    from before the ones you have where you are talking. Control+F2, or /thread, shows a message
    and its replies in a window. In settings there are nineteen IRCv3
    choices, each off until you switch it on and each on the tab it belongs
    with: fetch history when you join, show your messages as the server
    sends them back, send long and pasted messages as one message, replies
    (F2), reactions (Shift+F2), deleting your messages
    (Control+Shift+Delete), say the server's warnings and notes, follow
    a channel the server renames, register nicknames the server's own way,
    change your real name with /setname, and people's profiles with
    Control+F12 (Window), say when someone is typing to you, count replies
    and reactions to your messages as mentions, say when people sign in to
    or out of their accounts, say invites to other people, say "(bot)"
    after a bot's name, and say which channel a private message is about
    (Speech),
    and let people see when you type and share where you have read up to
    with your other devices (Privacy).

## LINKS
    In settings, on the Speech tab, you can have links said as just their
    site, such as "link to example.com", instead of the whole address.
    Every web address people post (in channels, private messages, actions,
    notices and topics) is remembered, newest first, up to 200. A link that
    comes up again moves to the top.
    Control+L              opens the Links window: pick a link, then Copy
                           (the default, so Enter copies) or Open in browser
    Control+Shift+C        copies the newest link at once
    /links                 same as Control+L
    /copylink [n]          copies the nth newest link (/copylink 2 is the second)
    /openlink [n]          opens the nth newest link in your browser
    Only ordinary http and https web pages are ever opened, and never without
    you choosing to. Your own messages are not collected.

## SIGNING IN TO A SERVER
    Some servers and channels need you to be signed in to your account. In
    settings, edit the server and fill in the login name (leave it blank to
    use your nickname) and the password. It signs in as it connects, before it
    joins your channels. A server with no password is not signed in to.
    The password is protected using Windows Data Protection or the macOS
    login Keychain, tied to your account on this computer. It is never shown, spoken or
    written to the log. After moving to a new computer, type it again.
    "Sign in without sending my password" (Alt+H), off at first, uses SCRAM
    where the server offers it, so the password is proved, never sent. If that
    cannot be done, you are asked before the password is sent.
    "Accept this server's own certificate" (Alt+A), off at first, lets you use
    a server whose certificate nobody vouches for: it is remembered the first
    time, and refused if it changes. /forgetcertificate forgets it.
    /servercertificate says the whole fingerprint of the server's certificate.
    "Lock each server's commands sent after connecting, and channel passwords"
    (Privacy tab, Alt+O), off at first, protects those the same way.

## SEVERAL SERVERS
    Control+comma opens settings. The Servers list there has Add, Edit and Remove.
    /servers               lists your servers and whether each is connected
    /sharelink             copies a link to this server and channel, for a friend
    /addserver             adds a server from a link you copied, after you check it
    /server name           switch to a server (the start of the name is enough)
    Control+Page Down      next server
    Control+Page Up        previous server
    /connect [name]        connect a server that is not connected
    /disconnect [name]     disconnect a server, and do not reconnect it
Typing and commands like /join go to the server you are on. With more than one
server, every message starts with its server's name, such as "Libera, bob: hi".

SEPARATE WINDOWS OR TABS (optional)
Normally every message is in the one Messages list. If you prefer, switch on
"Separate windows or tabs" in settings (Alt+B there). Then each server has a status
window, and each channel and private conversation has its own, as in other
IRC programs. All messages, the single list, is still first.

    Alt+N                  the Windows list, with how many new messages each has
    Control+Tab            next window (Control+Shift+Tab: the one before)
    Alt+1 to Alt+9         straight to a window
    /windows               lists them; /window name or number goes to one
    /close                 closes the window you are in
The window you are in is where you type. Going to a channel any other way,
such as /channel or Control+J, takes you to its window. Another setting
(Alt+Y) speaks only the window you are in, plus mentions and private messages.

THE PEOPLE LIST (optional)
Control+N always opens a window listing who is in the channel. If you would
rather have the list there all the time, switch on "Show the people in the
channel you are in" in settings (Alt+I there). It sits beside the messages.

    Alt+P                  the people list, such as "alice, operator"
    Enter                  puts the name you are on in the typing box
    Control+Q              talk privately with them (you go to the conversation)
    Control+P              a private message to them: /msg and their name go in the
                           typing box, and you stay where you are
    Applications key       a menu: talk privately, private message, who is this, insert the name,
                           make or remove an operator, give or take voice, kick
While you are in the list it stays still, so people coming and going do not
move you. It catches up when you leave it.

## DOCUMENTATION

- [The user guide, by topic](docs/guide/README.md), or [as one file](USER-GUIDE.md)
- [Quick reference: keys, commands and files](docs/quick-reference.md)
- [What changed in each version](CHANGELOG.md)
- [All the documentation](docs/README.md)

For changing the program:

- [Which file does what](docs/developers/which-file-does-what.md)
- [If you want to change something](docs/developers/if-you-want-to-change-something.md)
- [Testing and development](docs/developers/testing.md)
- [Building the release](docs/developers/building-the-release.md)

## LICENCE
MIT; see LICENSE.md. What it is built with is in THIRD-PARTY-NOTICES.md.

See CHANGELOG.md for what changed in each version, newest first.
