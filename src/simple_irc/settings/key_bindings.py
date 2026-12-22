# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Which key runs which slash command (shortcuts.py makes the keys).

Keys are written as text, such as "Ctrl+Shift+J", so they can be saved in the
settings file and typed in /bind. A command ending in " ..." is not run: it is
put in the typing box for you to finish, so "/join ..." puts "/join " there,
and a slip of the finger never sends or changes anything.

DEFAULT_KEYS is every key the program comes with. Your own choices (/bind and
/unbind, kept in Settings.key_bindings) go on top: a key with an empty command
does nothing."""

from __future__ import annotations

import sys

from simple_irc.settings.paths import system_name

FINISH = " ..."  # a command ending in this is put in the typing box, not run

MODIFIERS = ("Ctrl", "Alt", "Shift")  # in the order they are written
MODIFIER_WORDS = {"ctrl": "Ctrl", "control": "Ctrl", "ctl": "Ctrl", "alt": "Alt", "shift": "Shift"}
MAC_KEYS = {
    "Ctrl+Tab": "RawCtrl+Tab",
    "Ctrl+Shift+Tab": "RawCtrl+Shift+Tab",
    "Ctrl+F4": "Ctrl+W",
    "Ctrl+F5": "Ctrl+Alt+Shift+F5",
}
MAC_MODIFIERS = MODIFIER_WORDS | {"cmd": "Cmd", "command": "Cmd", "option": "Alt"}
NAMED_KEYS = {"pageup": "PageUp", "pgup": "PageUp", "pagedown": "PageDown", "pgdn": "PageDown", "tab": "Tab"}
NAMED_KEYS |= {"enter": "Enter", "return": "Enter", "delete": "Delete", "del": "Delete"}
NAMED_KEYS |= {f"f{n}": f"F{n}" for n in range(1, 13)}
NAMED_KEYS |= {"up": "Up", "down": "Down"}  # release 9.22, only with Control+Shift
NAMED_KEYS |= {"home": "Home", "end": "End"}  # release 9.49

MAX_BINDINGS = 200  # most of your own key choices kept
# Alt and a letter no box or menu in the window uses (the window had checkboxes on these).
FREE_ALT_KEYS = ("Alt+S", "Alt+W")

# (key, command, group). The "repeat" and "window" groups can be switched off in
# settings; the rest are always on.
DEFAULT_KEYS: tuple[tuple[str, str, str], ...] = (
    ("Ctrl+0", "/repeat mention", "repeat"),
    *((f"Ctrl+{n}", f"/repeat {n}", "repeat") for n in range(1, 10)),
    ("Ctrl+PageUp", "/previousserver", ""),
    ("Ctrl+PageDown", "/nextserver", ""),
    ("Ctrl+L", "/links", ""),
    ("Ctrl+Shift+C", "/copylink", ""),
    ("Ctrl+Shift+Up", "/textsize bigger", ""),  # release 9.22
    ("Ctrl+Shift+Down", "/textsize smaller", ""),
    ("Ctrl+N", "/people", ""),
    ("Ctrl+U", "/unread", ""),
    ("Ctrl+J", "/jump", ""),
    ("Ctrl+F", "/find", ""),
    ("F3", "/findnext", ""),
    ("Shift+F3", "/findprevious", ""),
    ("Ctrl+T", "/when", ""),
    # Version 39: a key for just about everything. Ones that only tell you
    # something run at once; the rest are put in the typing box to finish.
    ("F1", "/help", ""),
    ("F5", "/reload", ""),
    ("Ctrl+Shift+T", "/topic", ""),
    ("Ctrl+Shift+S", "/servers", ""),
    ("Ctrl+Shift+L", "/channels", ""),
    ("Ctrl+Shift+O", "/openlink", ""),
    ("Ctrl+Shift+B", "/speak next", ""),
    ("Ctrl+Shift+9", "/speak toggle", ""),  # release 9.2
    ("Ctrl+F4", "/closewindow", ""),  # release 9.9
    ("Ctrl+Shift+J", "/join ...", ""),
    ("Ctrl+Shift+P", "/part ...", ""),
    ("Ctrl+Shift+M", "/msg ...", ""),
    ("Ctrl+Shift+E", "/me ...", ""),
    ("Ctrl+Shift+Q", "/query ...", ""),
    ("Ctrl+Shift+X", "/close ...", ""),
    ("Ctrl+Shift+W", "/whois ...", ""),
    ("Ctrl+Shift+N", "/nick ...", ""),
    ("Ctrl+Shift+A", "/away ...", ""),
    ("Ctrl+Shift+I", "/invite ...", ""),
    ("Ctrl+Shift+K", "/kick ...", ""),
    ("Ctrl+Shift+G", "/ignore ...", ""),
    ("Ctrl+Shift+U", "/unignore ...", ""),
    ("Ctrl+Shift+R", "/reconnect ...", ""),
    ("Ctrl+Shift+D", "/disconnect ...", ""),
    ("Ctrl+Shift+V", "/version ...", ""),
    ("Ctrl+Shift+H", "/ping ...", ""),
    # Release 1.2: file transfers and direct chats.
    ("Ctrl+Shift+F", "/dcc send ...", ""),
    ("Ctrl+Shift+Y", "/dcc accept", ""),
    ("F12", "/dcc", ""),
    # Release 1.4: the channel list.
    ("F11", "/list", ""),
    # Release 1.5: the friends list.
    ("F4", "/notify", ""),
    # Speaking new messages, and your own, were checkboxes in the window; the
    # checkboxes are in settings now (Speech tab), and these keys still switch them.
    ("Alt+S", "/speech", ""),
    ("Alt+W", "/speakown", ""),
    # Release 1.9: reading the chat logs in the program.
    ("Ctrl+O", "/readlog", ""),
    # Release 1.10: spelling in the typing box.
    ("Ctrl+D", "/spell", ""),
    # Version 41: sound packs, and the join and leave sounds.
    ("F6", "/soundpack next", ""),
    ("F7", "/sound join next", ""),
    ("F8", "/sound leave next", ""),
    # Release 1.11: the pack's volume, and sounds in the channel you are in.
    ("Ctrl+F7", "/soundvolume down", ""),
    ("Ctrl+F8", "/soundvolume up", ""),
    ("Ctrl+F6", "/channelsound next", ""),
    # Release 2.12: bold and colours in what you type.
    ("Ctrl+B", "/bold", ""),
    ("Ctrl+G", "/colour", ""),
    # Release 2.8: tools for channel operators.
    ("Ctrl+R", "/channelsettings", ""),
    # Release 2.7: a message of several lines.
    ("Ctrl+Enter", "/addline", ""),
    # Release 2.6: busy channels made calm.
    ("Ctrl+E", "/channelnoise next", ""),
    # Release 2.5: what you missed.
    ("Ctrl+M", "/missed", ""),
    # Release 2.4: who someone is, in a window.
    ("Ctrl+I", "/info", ""),
    # Release 2.1: finding any action by name.
    ("Ctrl+K", "/actions", ""),
    # Version 42: IRCv3.
    ("F9", "/history", ""),
    # Releases 3.5 to 3.7: replying to a message, reacting to one, deleting yours.
    ("F2", "/reply", ""),
    ("Shift+F2", "/react", ""),
    ("Ctrl+Shift+Delete", "/deletemessage", ""),
    ("Ctrl+F2", "/thread", ""),  # release 3.10
    ("Ctrl+F11", "/savemessage", ""),  # release 3.14
    ("Shift+F11", "/saved", ""),
    ("Ctrl+F12", "/profile", ""),  # release 3.18
    ("Ctrl+Shift+F6", "/channelwords ...", ""),  # release 3.24, beside Control+F6's channel sounds
    ("Ctrl+Shift+F7", "/channelvoice ...", ""),  # release 3.29
    ("Ctrl+Shift+F8", "/tell ...", ""),  # release 3.28
    ("Ctrl+Shift+F9", "/answer ...", ""),  # release 3.31
    ("Ctrl+Shift+F12", "/peek ...", ""),  # release 3.32
    ("Alt+Shift+L", "/length", ""),  # release 3.50
    ("Alt+Shift+Q", "/cite", ""),  # release 3.53
    ("Alt+Shift+W", "/where", ""),  # release 3.54
    ("Alt+Shift+P", "/pinned next", ""),  # release 3.56
    ("Alt+Shift+F", "/faster", ""),  # release 3.61
    ("Alt+Shift+S", "/slower", ""),
    ("Alt+Shift+C", "/copylast", ""),  # release 3.65
    ("Alt+Shift+M", "/mentioned", ""),  # release 3.72
    ("Alt+Shift+R", "/readall", ""),  # release 3.78
    ("Alt+Shift+B", "/back", ""),  # release 3.79
    ("Alt+Shift+T", "/clock", ""),  # release 3.84
    ("Alt+Shift+O", "/soundsoff", ""),  # release 3.88
    ("Ctrl+Shift+8", "/soundwords", ""),  # release 9.30
    ("Alt+Shift+A", "/sayagain", ""),  # release 3.95
    ("Alt+Shift+N", "/nowplaying me", ""),  # release 3.99
    ("Alt+,", "/nowplaying link", ""),  # release 9.50
    ("Alt+Shift+K", "/media pause", ""),  # release 4.2
    ("Alt+Shift+PageDown", "/media next", ""),
    ("Alt+Shift+PageUp", "/media back", ""),
    ("Alt+Shift+D", "/todo", ""),  # release 4.9
    ("Alt+Shift+I", "/media where", ""),
    ("Ctrl+Shift+PageUp", "/mentionback", ""),  # release 4.29
    ("Ctrl+Shift+PageDown", "/mentionnext", ""),
    ("Alt+Home", "/buffer back", ""),  # release 9.49
    ("Alt+End", "/buffer next", ""),
    ("Ctrl+Shift+F1", "/friendback", ""),  # release 4.62
    ("Ctrl+Shift+F2", "/friendnext", ""),
    ("Ctrl+Shift+F3", "/sincemine", ""),  # release 4.63
    ("Ctrl+Shift+F4", "/opback", ""),  # release 4.65
    ("Ctrl+Shift+F5", "/opnext", ""),
    ("Shift+F5", "/tenback", ""),  # release 4.72
    ("Shift+F6", "/tennext", ""),
    ("Shift+F7", "/firstback", ""),  # release 4.73
    ("Shift+F8", "/firstnext", ""),
    ("Alt+F1", "/mineback", ""),  # release 4.75
    ("Alt+F2", "/minenext", ""),
    ("Alt+F5", "/actionback", ""),  # release 4.76
    ("Alt+F6", "/actionnext", ""),
    ("Alt+F7", "/longback", ""),  # release 4.77
    ("Alt+F8", "/longnext", ""),
    ("Alt+F11", "/gapback", ""),  # release 4.78
    ("Alt+F12", "/gapnext", ""),
    ("Ctrl+F1", "/toback", ""),  # release 4.79
    ("Ctrl+F3", "/tonext", ""),
    ("Alt+F9", "/jointhis", ""),  # release 4.82
    ("Ctrl+F9", "/usethis", ""),  # release 4.83
    ("Shift+F9", "/namethis", ""),  # release 4.84
    ("Shift+F4", "/answered", ""),  # release 4.85
    ("Alt+F3", "/askedback", ""),  # release 4.86
    ("Alt+Shift+F3", "/askednext", ""),
    ("Ctrl+F5", "/unanswered", ""),  # release 4.87
    ("Shift+F1", "/talkers", ""),  # release 4.88
    ("Shift+F12", "/notethis", ""),  # release 4.93
    ("Alt+Shift+0", "/theirtime this", ""),  # release 9.42.1
    ("Ctrl+Shift+Enter", "/birthday", ""),  # release 9.42.2
    ("Ctrl+S", "/poll", ""),  # release 9.42.3, S for score
    ("Alt+Shift+F12", "/claudeusage", ""),  # release 9.44.1
    ("Ctrl+Shift+F11", "/answeredby", ""),  # release 4.95, beside Shift+F4's /answered
    ("Ctrl+Shift+1", "/betweenback", ""),  # release 5.5
    ("Ctrl+Shift+2", "/betweennext", ""),
    ("Ctrl+Shift+3", "/linkthis", ""),  # release 5.7
    ("Ctrl+Shift+4", "/namelast", ""),  # release 6.5
    ("Ctrl+Shift+5", "/shareclient", ""),  # release 6.7
    ("Ctrl+Shift+6", "/keyhelp", ""),  # release 6.9
    ("Ctrl+Shift+7", "/emoji", ""),  # release 7.1
    ("Alt+Shift+F1", "/linkback", ""),  # release 4.58
    ("Alt+Shift+F2", "/linknext", ""),
    ("Alt+Shift+F5", "/questionback", ""),  # release 4.53
    ("Alt+Shift+F6", "/questionnext", ""),
    ("Alt+Shift+F7", "/speakerback", ""),  # release 4.54
    ("Alt+Shift+F8", "/speakernext", ""),
    ("Alt+Shift+H", "/position", ""),  # release 4.30
    ("Alt+Shift+X", "/mark", ""),  # release 4.31
    ("Alt+Shift+J", "/gomark", ""),
    ("Alt+Shift+Y", "/answerthis", ""),  # release 4.32
    ("Alt+Shift+E", "/copythis", ""),  # release 4.33
    ("Alt+Shift+U", "/openthis", ""),  # release 4.35
    ("Alt+Shift+V", "/aboutthis", ""),  # release 4.36
    ("Alt+Shift+F9", "/privatethis", ""),  # release 4.55
    ("Alt+Shift+F11", "/forwardthis ...", ""),  # release 4.57: put in the typing box, for the name
    ("Alt+Shift+G", "/readon", ""),  # release 4.37
    ("Alt+Shift+Z", "/return", ""),  # release 4.39
    ("Alt+Shift+Enter", "/gothere", ""),  # release 4.40
    ("Alt+Shift+1", "/phrase 1", ""),  # release 3.35, saved phrases
    ("Alt+Shift+2", "/phrase 2", ""),
    ("Alt+Shift+3", "/phrase 3", ""),
    ("Alt+Shift+4", "/phrase 4", ""),
    ("Alt+Shift+5", "/phrase 5", ""),
    ("Alt+Shift+6", "/phrase 6", ""),
    ("Alt+Shift+7", "/phrase 7", ""),
    ("Alt+Shift+8", "/phrase 8", ""),
    ("Alt+Shift+9", "/phrase 9", ""),
    # Separate windows, when they are on (buffers_support.py).
    ("Ctrl+Tab", "/window next", "window"),
    ("Ctrl+Shift+Tab", "/window previous", "window"),
    ("Alt+0", "/windows", "window"),
    *((f"Alt+{n}", f"/window {n}", "window") for n in range(1, 10)),
)

# GNOME takes these shortcuts before an app can see them, or Ctrl+Shift+U starts
# Unicode entry instead of reaching the app. Only Linux defaults change; keys
# saved by the person using the program continue to take precedence.
LINUX_REPLACEMENTS = {
    "Alt+F2": "Ctrl+Alt+M",
    "Alt+F6": "Ctrl+Alt+A",
    "Alt+F7": "Ctrl+Alt+B",
    "Alt+F8": "Ctrl+Alt+N",
    "Alt+Shift+F6": "Ctrl+Alt+Q",
    "Ctrl+Shift+U": "Ctrl+Alt+U",
}


def defaults_for_system(platform: str | None = None) -> tuple[tuple[str, str, str], ...]:
    """Default shortcuts that can reach the app on this system."""
    if (platform or sys.platform) != "linux":
        return DEFAULT_KEYS
    return tuple((LINUX_REPLACEMENTS.get(key, key), command, group) for key, command, group in DEFAULT_KEYS)


# Keys the window already uses for something else.
MENU_KEYS = ("Ctrl+,",)


def parse_key(text: str) -> str | None:
    """A key as typed ("control shift j", "Ctrl+Page Up", "F5") written the one
    way it is kept ("Ctrl+Shift+J"), or None if it is not a key that can be used."""
    words = text.replace("+", " ").replace("-", " ").lower().split()
    if sys.platform == "darwin":
        return parse_mac_key(words)
    return parse_parts(words, MODIFIER_WORDS)


def mac_key(key: str) -> str:
    if key in MAC_KEYS:
        return MAC_KEYS[key]
    # Leave Option with printable keys available for composing text.
    if key.startswith("Alt+") and len(key.rsplit("+", 1)[1]) == 1:
        return "Ctrl+" + key
    return key


def portable_mac_key(native: str) -> str:
    for portable, alternate in MAC_KEYS.items():
        if alternate == native:
            return portable
    if native.startswith("Ctrl+Alt+") and len(native.rsplit("+", 1)[1]) == 1:
        return native.removeprefix("Ctrl+")
    return native


def parse_mac_key(words: list[str]) -> str | None:
    key = parse_parts(words, MAC_MODIFIERS)
    if key is None:
        return None
    *mods, name = key.split("+")
    if "Cmd" not in mods:
        return key
    if name == "Tab":
        return None  # Command+Tab belongs to macOS
    native = "+".join([*(part for part in MODIFIERS if part == "Ctrl" or part in mods), name])
    return portable_mac_key(native)


def parse_parts(words: list[str], modifiers: dict[str, str]) -> str | None:
    found: set[str] = set()
    rest: list[str] = []
    for word in words:
        if word in modifiers and not rest:
            found.add(modifiers[word])
        else:
            rest.append(word)
    name = "".join(rest)
    if len(name) == 1 and (name.isascii() and name.isalnum()):
        key = name.upper()
    elif name == "," or name == "comma":
        key = ","
    elif name in NAMED_KEYS:
        key = NAMED_KEYS[name]
    else:
        return None
    return "+".join([m for m in (*MODIFIERS, "Cmd") if m in found] + [key])


def spoken_key(key: str) -> str:
    """How a key is said: "Control+Shift+J"."""
    names = {"Ctrl": "Control", "PageUp": "Page Up", "PageDown": "Page Down", ",": "comma"}
    if sys.platform == "darwin":
        names.update(Ctrl="Command", Alt="Option", RawCtrl="Control", RawAlt="Option")
        key = mac_key(key)
    return "+".join(names.get(part, part) for part in key.split("+"))


def refused(key: str) -> str | None:
    """Why a key cannot be given a command, or None if it can. Keys that typing,
    the window's boxes and menus, the people list or NVDA need are kept clear."""
    *mods, name = key.split("+")
    function_key = name.startswith("F") and name[1:].isdecimal()
    if "Ctrl" in mods and "Alt" in mods:
        if sys.platform == "linux" and key in LINUX_REPLACEMENTS.values():
            return None
        if sys.platform == "darwin":
            return "Use Command and Option for Mac shortcuts."
        if sys.platform == "linux":
            return "Control+Alt keys are left for your desktop and your screen reader."
        return "Control+Alt keys are left for NVDA and other programs."
    if key in MENU_KEYS:
        return f"{spoken_key(key)} opens the settings window."
    if name in ("Up", "Down") and mods != ["Ctrl", "Shift"]:
        reason = "is needed for reading and typing; only Control+Shift with an arrow can be used."
        return f"{spoken_key(key)} {reason}"
    if name in ("Home", "End") and mods != ["Alt"]:  # release 9.49
        return f"{spoken_key(key)} is needed for reading and typing; only Alt with it can be used."
    if name == "F10" or key == "Alt+F4":
        return f"{spoken_key(key)} belongs to {system_name()}."
    if not function_key and mods in ([], ["Shift"]):
        return f"{spoken_key(key)} is needed for typing."
    if (
        not function_key
        and mods == ["Alt"]
        and len(name) == 1
        and name.isalpha()
        and key not in FREE_ALT_KEYS
    ):
        return "Alt and a letter belong to the boxes and menus in the window."
    if mods in (["Alt"], ["Alt", "Shift"]) and name == "Tab":
        return f"{spoken_key(key)} belongs to {system_name()}."
    if mods == ["Ctrl"] and name in "ACVXZY" and len(name) == 1:
        return f"{spoken_key(key)} is needed for typing: cut, copy, paste, undo and select all."
    if sys.platform == "darwin" and key in ("Ctrl+H", "Ctrl+W"):
        return f"{spoken_key(key)} belongs to macOS or the window."
    if mods == ["Ctrl"] and name in ("Q", "P"):
        return f"{spoken_key(key)} talks to someone in the people list."
    return None


def key_table(
    bindings: tuple[tuple[str, str], ...], platform: str | None = None
) -> list[tuple[str, str, str]]:
    """Every key and its command: the defaults, with your own choices on top.
    Your own keys are always on, whatever the settings say about groups."""
    yours = dict(bindings)
    defaults = defaults_for_system(platform)
    table = [(key, command, group) for key, command, group in defaults if key not in yours]
    table += [(key, command, "") for key, command in yours.items() if command]
    return table


def with_binding(
    bindings: tuple[tuple[str, str], ...], key: str, command: str
) -> tuple[tuple[str, str], ...]:
    """bindings with key given command ("" for nothing). A key put back as it
    came is not kept, so the defaults can still change in later versions."""
    kept = tuple(item for item in bindings if item[0] != key)
    default = next((c for k, c, _ in defaults_for_system() if k == key), "")
    if command == default:
        return kept
    return (*kept, (key, command))[-MAX_BINDINGS:]


def clean_bindings(raw: object) -> tuple[tuple[str, str], ...]:
    """Your key choices from the settings file: [key, command] each, checked again."""
    if not isinstance(raw, list):
        return ()
    result: tuple[tuple[str, str], ...] = ()
    for item in raw:
        if not (isinstance(item, list | tuple) and len(item) == 2 and all(isinstance(p, str) for p in item)):
            continue
        key = parse_key(item[0])
        command = " ".join(item[1].split())
        if key is None or refused(key) or (command and not command.startswith("/")):
            continue
        result = with_binding(result, key, command[:400])
    return result
