# SETTINGS

Control+comma opens settings, in sixteen tabs, each about one thing.
Control+Tab and Control+Shift+Tab move between them. Alt keys only reach the
tab you are on. /settings and a tab's name, such as /settings buffers, opens it
on that tab; the start of the name is enough. All are in Control+K, under
Settings tabs.

    Servers                 your servers
    Speech                  what is spoken: new messages, your own, quiet mode,
                            someone typing to you, short links, spell checking,
                            mention words, words said another way, people
                            signing in to and out of
                            their accounts, invites to other people, bots,
                            and which channel a private message is about
    Window                  what is shown: separate windows or tabs, the people list,
                            channel names, times, history when you join,
                            your messages echoed back, replies, reactions
                            and deleting messages, the server's warnings and
                            notes, following renamed channels, registering
                            the server's own way, /setname, and profiles
    Reading keys            everything printed with Control+Up and Down, and what
                            the reading keys say, skip and follow
    Buffers                 the reading buffers: their keys, your own messages,
                            bots and services, and Control+1 to 0
    Typing                  the typing box, finishing words with Tab, and what to
                            ask before sending
    Sounds                  sounds, the sound pack and its volume, and every
                            sound, each played as you move to it
    Notifications           for mentions and private messages while another
                            program is in front: desktop notifications and
                            attention in the taskbar or Dock. This tab also
                            controls keeping the app running with its window
                            closed, song changes, and the hourly time
    Friends                 your friends list for each server, and whether you hear
                            friends come and go, and who is on when you connect
    Away                    marking you away after some minutes without using
                            the computer (0, never, at first), the away message,
                            and "While I am away, answer each private message
                            once with my away message" (Alt+R), off at first:
                            each person gets "I am away:" and your message, as a
                            notice, once until you are back; and "Tell my
                            channels when I go away or come back with /away"
                            (Alt+N), off at first, with the wordings they see,
                            and saying why and how long you were away (Alt+H)
    Scripts                 scripts, and asking before they send raw lines
    Privacy                 what others learn about you: which client you use,
                            when you are typing, where you have read up to,
                            whether chat logs are kept, and "Tell me when a new
                            version is out" (Alt+N), off at first. It asks the
                            program's GitHub page once a day, and never
                            downloads anything; it says where the new version
                            is, for you to open. /update asks now.
                            "When /update finds a new version, offer to
                            download and install it" (Alt+D), off at first, on
                            Windows: /update then asks "Download the new
                            version?" Yes downloads the installer to your
                            downloads folder (SimpleIRC in your Downloads, or the DCC
                            tab's folder), and keeps it only if it matches the
                            release's checksum. Then it asks "Update now?"
                            Yes checks the file again, and Windows asks you to
                            allow it. Once you have, the program closes,
                            updates the files that changed, with no installer
                            screens, keeping your choices, and starts again by
                            itself. If you do not allow it, the program stays
                            open and says "Not updated". With "Ask before
                            closing when something is not sent yet" on, it asks
                            about that first. No to "Update now?" leaves the
                            installer where it is, and says where.
                            For a portable copy, the portable installer is only
                            downloaded (9.77). Close the program, run it, and
                            choose the folder your copy is in.
                            On macOS it works the same way, with a zip of the
                            app for your Mac from arfy8820's GitHub page, and
                            the app is replaced once it has closed.
                            If an update on macOS or Linux does not finish,
                            you hear why at the next start (9.74).
                            On Linux (9.56) it works the same way too, with the
                            .tar.gz for your computer: its install.sh is run
                            once the program has closed, keeping your settings,
                            and the program starts again. Only a copy installed
                            with install.sh is updated; one run from the
                            unpacked folder is only downloaded.
                            "Look for development versions too" (Alt+V), off at
                            first: stable versions are finished and tested;
                            development versions are newer, but less tested.
                            With it on, the daily check and /update look for
                            both, and tell you about the newer one. /update
                            stable and /update development choose for one check
                            only, whatever the setting says. To go back from a
                            development version, turn this off: you hear about
                            the next stable version once it is newer than yours.
                            On Linux, "Save server passwords, locked with a
                            key kept in the desktop's keyring" (Alt+S), off at
                            first: see ON LINUX, WITH ORCA (9.52)
                            "Lock each server's commands sent after
                            connecting, and channel passwords" (Alt+O), off at
                            first: see PRIVACY. On Linux it needs the keyring
                            box ticked too
                            "Say the title of web pages people link to" (Alt+W),
                            off at first: when someone posts a link in a
                            channel or a private message, the program asks that
                            site for the page and says its title, such as
                            "Link: Python 3.15 released". The site learns your
                            computer's address, which is why it is off at first.
                            On a server reached through a proxy or Tor, titles
                            are never fetched, as that would show your real
                            address. Only public web sites are visited, never
                            your own computer or a device on your home network,
                            at most 2 at a time, and each stops after 8 seconds
    DCC                     file transfers and direct chats: on or off, the folder
                            for received files, ports, and your address
Switches marked IRCv3 only work on servers that offer them, and are off until
you choose them.

Changing a hotkey: /bind key /command, such as  /bind Ctrl+F2 /join #python
/unbind key removes one, and /keys reset puts them all back.
