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

On Windows, run the setup executable or unzip the portable release and open
SimpleIRC.exe. On macOS, unzip the release for your Mac (`arm64` for Apple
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
    /caps says what is switched on. F9, or /history, asks for the latest
    messages where you are talking. Control+F2, or /thread, shows a message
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
    where the server offers it, so the password is proved, never sent.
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

## WHICH FILE DOES WHAT
The program lives in src\simple_irc, in five folders. Paths below start there.

Start here

    main.py (in this folder)  Starts the program. Run this file.
    build_exe.py (in this folder) Builds SimpleIRC.exe, the release zip and the
                              installer, in dist.
    installer.iss (in this folder) The installer, for Inno Setup 6.
    build_linux.py (in this folder) Builds the Linux release, a .tar.gz, inside
                              Docker (release 9.51), in dist.
    SimpleIRC-linux.spec, tools/linux-build/  What it builds with: the Debian it
                              builds in, and install.sh, which goes in the release.
    USER-GUIDE.md, RELEASE-NOTES.md, LICENSE.md, THIRD-PARTY-NOTICES.md
                              Go in the release, beside SimpleIRC.exe.
    check.py (in this folder) Runs every check on the code (for changing the code).
    release_check.py          Runs the real program against a pretend server and
                              checks everything works together (before a release).
    .github/workflows/tests.yml Runs the tests on GitHub, on Windows, macOS and
                              Linux, for pull requests and pushes to main.
    update_prs.py (in this folder) Brings open pull requests up to date with main, and
                              the version in your "latest release" comments (after
                              every push to main and every release). Also your
                              comments on merged ones it is told to follow: 24.
    __main__.py          What main.py runs: makes the window and starts it.
    ui\main_window.py    The window itself. Joins all the pieces together.
    ui\first_run.py      The first time: asks for your nickname, a network and a channel.
    app_info.py          The version number and window title.

protocol: reading IRC

    message.py           Splitting one line from the server into its parts.
    irc_protocol.py      Formatting codes, mentions, splitting long messages, channel names.
    links.py             Finding web addresses in text.

network: one server

    server_connection.py One connection to one server: its nickname and channels.
                         Connecting, noticing a dead connection, reconnecting.
    event_loop.py        The network thread, which looks after every server's connection.
    capabilities.py      Asking the server what it can do (IRCv3) as you connect.
    sasl_login.py        Signing in to your account while connecting.
    scram.py             Signing in without sending your password (SCRAM).
    multiline.py         Long and pasted messages as one message (IRCv3 multiline).
    message_kinds.py     What kind each message is, so it goes in the right reading buffer.
    message_refs.py      Which message is which: each message's ID (IRCv3).
    message_actions.py   Replies, reactions and deleting messages, on the server.
    server_notes.py      The server's warnings and notes (IRCv3 FAIL, WARN and NOTE), in words.
    channel_rename.py    Following a channel the server renames (IRCv3).
    account_registration.py  Registering the server's own way, and /verify (IRCv3).
    profiles.py          People's profiles, such as pronouns and status (IRCv3 metadata).
    known_certificates.py Servers' own certificates you accepted, remembered.
    ctcp.py              Answering CTCP requests, such as "which client are you using?"
    whois_info.py        A /whois answer gathered into one record, and read as lines.
    channel_noise.py     Control+E: which joins and leaves a channel shows, and netsplits.
    channel_settings.py  Control+R: a channel's topic, modes and bans, and the lines to change them.
    bouncer.py           ZNC and soju: quiet playback, *status, and soju's list of networks.
    dcc.py               File transfers and direct chats (DCC), off until switched on,
                         and carrying on with files that stopped part way.
    channel_list.py      The server's list of channels, collected as it arrives.
    notify.py            The friends list: who is online, by MONITOR or ISON.
    tells.py             /tell: a message sent to someone when they are next seen.
    link_titles.py       Saying the title of a web page someone links to, if you choose.
    irc_events.py        What happens for each message, join, part, kick, invite ...
    connection_commands.py  The commands for one server (/join, /part, /nick, /msg ...).

ui: the window, and what you hear

    main_window.py       The window itself.
    typed_commands.py    Pressing Enter, and the commands for the whole program.
    servers_support.py   The list of servers, switching, /server /servers /connect /disconnect.
    share_server.py      /sharelink and /addserver: sharing a server with a friend.
    links_support.py     Remembering links, copying and opening them, /links /copylink /openlink.
    links_dialog.py      The Links window.
    channel_list_dialog.py  The channel list window, F11 and /list.
    actions.py           Every action the program can do, said in words.
    actions_dialog.py    Control+K: finding an action by name, and doing it.
    network_choice.py    Choosing a network from the list, and a channel to start in.
    register_dialog.py   /register: registering your nickname with NickServ, or the server.
    whois_window.py      Control+I and /info: who someone is, in a window, with buttons;
                         and Control+F12 and /profile: someone's profile.
    notify_support.py    /notify and F4: changing the friends list, and who is on.
    reading_buffers.py   Alt+Home and End, and /buffer: moving between the six reading buffers.
    bot_settings.py      /bots: what counts as a bot, and what is done with bots and services.
    review_buffer.py     Keeping the messages for the reading buffers. Repeating and reviewing messages: Ctrl+1 to 9, Ctrl+arrow keys, Alt+Shift+Home and End, /position, /mark, /openthis, /readon.
    buffers_support.py   Separate windows for each server, channel and conversation.
    list_keys.py         Enter and Tab in the main window's lists.
    people_support.py    The people list beside the messages, and its menu.
    alerts.py            Desktop notifications, the Windows tray and the Mac Dock.
    auto_away.py         Marking you away when you have not used the computer for a while.
    log_reader.py        Control+O: reading and searching the chat logs in the program.
    missed.py            Control+M: the mentions and private messages you missed.
    paste_lines.py       Pasting several lines, and Control+Enter to keep a line.
    message_choice.py    F2, Shift+F2, Control+Shift+Delete: the message to reply
                         to, react to or delete, and the message list's menu.
    thread_window.py     Control+F2 and /thread: a message and its replies, in a window.
    saved_window.py      Control+F11 and Shift+F11: saving messages, the saved list, and
                         exporting them to a text file (/exportsaved).
    reminders.py         /remind, /later and /reminders: reminders, and sending later,
                         at a time of day or repeating, and kept if you choose.
    channel_words.py     Control+Shift+F6 and /channelwords: mention words for one channel.
    channel_voice.py     Control+Shift+F7 and /channelvoice: a system voice for one channel.
    tell_support.py      Control+Shift+F8 and /tell, typed.
    answer.py            Control+Shift+F9 and /answer: answer your last private message.
    peek.py              Control+Shift+F12 and /peek: another channel's last messages.
    phrases.py           /phrase and Alt+Shift+1 to 9: saved phrases.
    quiet_hours.py       /quiethours: quiet mode by itself between two times.
    topic_on_move.py     A channel's topic said when you go to it, if you choose.
    person_sounds.py     /personsound: a sound of their own for one person.
    last_said.py         /last: what someone last said, and where.
    seen_stats.py        /seen and /stats: when someone was last around, how busy a channel is.
    snooze.py            /snooze: only mentions spoken in a channel for a while.
    message_length.py    /length and Alt+Shift+L: how long the message you are typing is.
    fix_quote_active.py  /fix, /active and /cite (Alt+Shift+Q).
    where_pins.py        /where (Alt+Shift+W), /oldtopic, and favourites with /pin (Alt+Shift+P).
    lag_calc_dice.py     /lag, /calc, /roll and /pick.
    typing_speed_catchup.py  /typing, /faster and /slower (Alt+Shift+F and S), and /catchup.
    snooze_from_copy.py  /snoozeall, /from, and /copylast (Alt+Shift+C).
    letters_comings.py   /letters and /joined.
    busiest_whoami_nicks.py  /busiest, /whoami and /nicks.
    mentioned_away_uptime.py  /mentioned (Alt+Shift+M), /awaylist and /uptime.
    read_all.py          /readall (Alt+Shift+R): every channel marked read.
    back_place.py        /back (Alt+Shift+B): the channel you were in before.
    topic_count_stopwatch.py  /topicwho, /count and /stopwatch.
    clock_rejoin_ops.py  /clock (Alt+Shift+T), /rejoin and /ops.
    random_soundsoff.py  /random, and /soundsoff (Alt+Shift+O) for a while.
    closeall_topwords_clear.py  /closeall, /topwords and /clear.
    waitfor_created_whosaid.py  /waitfor, /created and /whosaid.
    again_awayfor_lastprivate.py  /sayagain (Alt+Shift+A), /awayfor and /lastprivate.
    quietest.py          /quietest: your channels, quiet longest first.
    now_playing.py       /nowplaying and /np: what Spotify, YouTube and others play;
                         your own words for it, hearing song changes, /media
                         (with shuffle, repeat, where, forward, rewind and sleep),
                         and /songs.
    song_links.py        the link Alt+comma, or /nowplaying link, sends for a song.
    until_clock.py       /until: how long until a time.
    todo_list.py         /todo: your own to-do list, kept between runs.
    unit_convert.py      /convert: units, with no internet.
    battery_volume.py    /battery, and /volume: the computer's own volume.
    slap.py              /slap: the large trout, or your own words.
    pc_flip_wifi.py      /pc, /pcuptime, /flip and /wifi.
    linux_system.py      Linux power details and whether Orca or Cthulhu is running.
    linux_accessibility.py  names of GTK controls for Orca and Cthulhu through AT-SPI.
    cthulhu_speech.py    native Cthulhu speech, interruption and braille over D-Bus.
    typing_box.py        the box you type in, keeping your place as you go to it.
    time_tools.py        the time every hour, /days, and /pomodoro.
    breathe.py           /breathe: a calm breathing guide.
    their_time.py        Alt+Shift+0 and /theirtime: what time it is for someone.
    birthdays.py         Control+Shift+Enter and /birthday: birthdays, said on the day.
    poll.py              Control+S and /poll: counting votes in a channel.
    network\claude_usage.py  Alt+Shift+F12, /claudeusage, answering !usage and !plainusage.
    countdown_moon_morse.py  /countdown, /moon and /morse.
    channel_notes.py     /channelnote: a note of your own for a channel.
    desktop.py           opening the program's folders: File Explorer, Finder, or xdg-open on Linux.
    drafts.py            half-typed text kept for each channel, if you choose.
    backup_support.py    /backup and /restore, and the Servers tab's buttons for them.
    formatting.py        Control+B and Control+G: bold and colours in what you type.
    channel_settings_window.py  Control+R: the channel settings window.
    spelling.py          Control+D: the misspelt words in the typing box, and suggestions.
    update_check.py      Once a day, whether a new version is out, where there is an
                         address to ask at (UPDATE_ADDRESS in app_info.py).
    mac_update.py        On macOS, putting a downloaded new version in place.
    linux_update.py      On Linux, running a downloaded new version's install.sh (9.56).
    linux_spelling.py    Spelling on Linux, with its Enchant library, reached through ctypes.
    linux_idle.py        Going away on Linux: how long unused, and locked, asked over D-Bus with GLib (9.53).
    linux_media.py       Now playing and /media on Linux, asking players over MPRIS (9.54).
    linux_volume_wifi.py /volume and /wifi on Linux: wpctl or pactl, and nmcli (9.55).
    windows_spelling.py  The spell checker built into Windows, reached through ctypes.
    shortcuts.py         The keyboard shortcuts.
    speech.py            Speaking through NVDA.
    sounds.py            The sounds, made by the program, finding sound packs, their
                         volume, and unpacking packs from zip files.
    sound_support.py     Choosing sounds: /soundpack /sound /soundsfolder.
    settings_dialog.py   The settings window, in tabs, with the list of servers.
    server_dialog.py     The window for adding or changing one server.
    scripts_support.py   Loading scripts, running events, /load /unload /reload.

settings

    settings_store.py    Defaults, loading and saving, the list of servers.
    paths.py             Where your files are kept.
    saved_messages.py    The messages you saved, kept in saved_messages.json.
    say_as.py            Words and names said another way (/sayas, the Speech tab).
    secret.py            Locking saved passwords: Windows Data Protection, the Mac Keychain, or on Linux:
    linux_keyring.py     a key kept in the desktop's keyring, reached through libsecret with ctypes (9.52).
    networks.py          The list of well-known networks: the one place to update them.
    server_links.py      Writing and reading IRC links, such as ircs://irc.libera.chat:6697/#python.
    sound_choices.py     Which sound each event plays, as kept in your settings.
    dcc_choices.py       The DCC tab's folder, ports and address, checked.
    log.py               The connection log.

scripting: the mIRC-style extensions

    script_host.py       What scripts are allowed to do. The sample script lives here.
    mirc_parser.py       Reading a .mrc file.
    mirc_engine.py       Running scripts: events, conditions, variables, filling in.
    mirc_commands.py     The commands a script can use (msg, echo, set, timer ...).
    mirc_functions.py    The $functions a script can use ($len, $calc, $gettok ...).
    mirc_common.py       Shared helpers and the safety limits for scripts.

## IF YOU WANT TO CHANGE SOMETHING
    A keyboard shortcut ...... settings\key_bindings.py (DEFAULT_KEYS). Every key runs
                               a slash command, so write the command first
                               (ui\typed_commands.py), then add (key, "/command").
                               End it with " ..." to put it in the typing box
                               instead. ui\shortcuts.py makes the keys. A test
                               refuses a key without a command, or one typing needs.
    A sound .................. ui\sounds.py (SOUND_NOTES)
    How long before a dead connection is noticed ... network\server_connection.py (top of file)
    A default setting ........ settings\settings_store.py (DEFAULT_SETTINGS)
    The default server ....... settings\settings_store.py (DEFAULT_PROFILE)
    What a script may do ..... scripting\mirc_commands.py (each command is cmd_NAME)
    A script $function ....... scripting\mirc_functions.py (each one is fn_NAME, listed in FUNCTIONS)
    What is spoken for an event ... network\irc_events.py
    A CTCP reply ............. network\ctcp.py
    What a DCC offer may be .. network\dcc.py (safe_name, address_problem, RISKY)
    What counts as a link .... protocol\links.py
    How sign in works ........ network\sasl_login.py
    A command for one server . network\connection_commands.py
    A command for the whole program ... ui\typed_commands.py

## TESTING AND DEVELOPMENT

Activate `.venv` as described above. Install the development tools with
`python -m pip install pytest ruff "pyright[nodejs]"`. If you use uv, the
equivalent is `uv pip install --group dev`. From the project folder, run:

    python check.py
    python check.py --fix
    python -m unittest discover -s tests
    python -m pytest
    python release_check.py

`check.py` runs formatting, linting, type checking and the unittest suite.
The tests use temporary settings and a local test server. The release check
opens the app briefly to exercise the real window and startup path. Run both
from a signed-in desktop session on macOS.

GitHub runs the tests too, on Windows, macOS and Linux, for every pull request
and every push to main. The results are on the project's Actions page. It only
tests, and cannot change or publish anything. On Linux it uses wxPython 4.2.5,
as 4.3.2 has no ready-made copy for Linux.

The optional pre-commit hook uses the project's `.venv` to check the
staged snapshot. Enable it with `git config core.hooksPath hooks`.

## BUILDING THE RELEASE
    .venv\Scripts\python -m pip install --require-hashes -r requirements-build.txt    once
    winget install JRSoftware.InnoSetup               once, for the installer
    .venv\Scripts\python build_exe.py                  makes dist\SimpleIRC-3.2, its zip,
                                                      and SimpleIRC-9.13-setup.exe
It tests the new SimpleIRC.exe before it finishes. Without Inno Setup it makes
only the folder and the zip.

Stable versions are ordinary GitHub releases. A development version is numbered
between them, such as 9.41.3, and is a GitHub pre-release with its own tag, such as
`v9.41.3`, holding the same files as a stable release. Always mark it as a
pre-release, or everyone would be told about it as the newest stable version. The
next stable version must have a higher number, such as 9.42 after 9.41.3.

Never delete a published release to replace it: GitHub does not let a tag be used
again (the repository's releases are immutable). Give the new one a new number. The
program looks through GitHub's list of releases for the newest development version.

After every push to main and every published release, bring open pull requests up
to date (`--check` only says what it would do):

    .venv\Scripts\python update_prs.py
On an Apple Silicon Mac with Rosetta and Xcode Command Line Tools, prepare a
release for both Mac architectures from a signed-in desktop session:

    .venv/bin/python build_macos.py --arm64-python .venv/bin/python --x86-64-python .venv-intel/bin/python

Use separate Python environments for arm64 and x86_64. Install the project and
PyInstaller in each, and install the project's `dev` dependency group in the
arm64 environment. The script verifies both Python architectures, runs
`check.py`, then builds and runs `--check` on each app. After both pass, it
creates `dist/SimpleIRC-<version>-macOS-release/` with the two ZIPs,
`latest-version.txt`, and `SimpleIRC-<version>-checksums.txt`. An existing
release folder is preserved. Run `python build_macos.py` without options to
build only for the architecture of the selected Python.

On Windows, macOS or Linux with Docker running, build the Linux release:

    .venv\Scripts\python build_linux.py              makes dist\SimpleIRC-9.51-linux-x86_64.tar.gz
    .venv\Scripts\python build_linux.py --arm        makes dist\SimpleIRC-9.51-linux-aarch64.tar.gz (9.57)

The ARM build uses the ARM copy of the same Debian. On an Intel or AMD computer Docker
imitates the ARM processor, so its first build takes a few hours.

It builds inside Debian 12 (tools/linux-build/Dockerfile), with the packages and
checksums in requirements-build.txt, so the result runs on most Linuxes from 2023 on.
The first build makes that Debian and builds wxPython, taking 20 to 40 minutes. It
runs the new program with `--check` on a hidden screen, and adds the archive's line to
`SimpleIRC-<version>-checksums.txt`, keeping the Windows lines, in either order.
Upload the archive with the Windows files.

For a macOS release,
upload the version file, the checksums, and the architecture-specific archives
together to a release on arfy8820's GitHub page (arfy8820/SympleIrc). Copies on macOS look
there for new versions. Windows and Linux copies look at liseo21/SympleIrc.

Update installation requires a writable app location. Copies run from source
or with `portable.txt` can download a verified archive for manual installation.
Local builds are ad hoc signed. Sign and notarize a build for public
distribution.


requirements-build.txt is the Windows and Linux release build lockfile: the exact version and checksum of every
package in the build. pip refuses any file that differs, and build_exe.py stops
if a different version is installed. To change a version, edit
requirements-build.in, make the lock file again, and test:

    .venv\Scripts\python -m piptools compile --strip-extras --generate-hashes --allow-unsafe -o requirements-build.txt requirements-build.in

## LICENCE
MIT; see LICENSE.md. What it is built with is in THIRD-PARTY-NOTICES.md.

See CHANGELOG.md for the newest versions, and CHANGELOG-ARCHIVE.md for versions 1 to 8.9.
