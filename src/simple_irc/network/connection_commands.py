# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The slash commands that act on one server: joining and leaving channels,
nicknames, messages and kicks. The main window handles everything else."""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

from simple_irc.network import account_registration, known_certificates
from simple_irc.protocol.irc_protocol import irc_lower, parse_channel_keys, parse_channels
from simple_irc.settings import say_as
from simple_irc.settings.settings_store import AWAY_SAID, BACK_SAID, BACK_STATS_SAID

if TYPE_CHECKING:
    from simple_irc.network.server_connection import ServerConnection

# The commands handled here, each by the method of the same name. The main window
# passes these on to the active server.
CONNECTION_COMMANDS = (
    "join",
    "kick",
    "ban",
    "channel",
    "channels",
    "part",
    "nick",
    "msg",
    "me",
    "reconnect",
    "names",
    "topic",
    "whois",
    "away",
    "notice",
    "query",
    "close",
    "invite",
    "mode",
    "raw",
    "quote",
    "caps",
    "history",
    "ctcp",
    "version",
    "ping",
    "time",
    "dcc",
    "forgetcertificate",
    "servercertificate",
    "setname",  # release 3.16
    "verify",  # release 3.15
    "myprofile",  # release 3.18
    "amsg",  # release 4.52
    "motd",  # release 9.7
    # Release 9.31: quick operator commands, each also done by /mode.
    "op",
    "deop",
    "voice",
    "devoice",
    "unban",
    "kickban",
    "quiet",
    "unquiet",
)
# Commands a server's lines for after connecting may run (release 2.3): all but /reconnect,
# which would connect again for ever, /dcc, which can open a window, and /forgetcertificate,
# which would make a remembered certificate worthless.
CONNECT_ALLOWED = tuple(
    name for name in CONNECTION_COMMANDS if name not in ("reconnect", "dcc", "forgetcertificate")
)


def channels_to_join(argument: str) -> list[tuple[str, str]]:
    """The channels after /join, each with its password or "" (release 9.68.1). Both ways
    of writing several work: "#a password, #b", as in a server's channels to join, and
    "#a,#b password,password", as IRC itself does."""
    words = argument.split()
    several = "," in argument and (len(words) != 2 or words[0].endswith(",") or words[1][0] in "#&")
    if several or (len(words) > 1 and words[1][0] in "#&"):
        return parse_channel_keys(argument)
    names = [name if name[0] in "#&" else "#" + name for name in words[0].split(",") if name]
    key = words[1] if len(words) > 1 else ""
    keys = key.split(",") if len(names) > 1 else [key]
    return [(name, keys[spot] if spot < len(keys) else "") for spot, name in enumerate(names)]


def mask_of(who: str) -> str:
    """A ban mask: a nickname becomes name!*@*; a full mask, such as *!*@example.com, stays."""
    return who if "!" in who or "@" in who else f"{who}!*@*"


def away_time(seconds: float) -> str:
    """How long you were away, in hours and minutes (release 4.91):
    "2 hours and 15 minutes", "1 minute", "less than a minute"."""
    minutes = int(seconds) // 60
    hours, minutes = divmod(minutes, 60)
    parts = [
        f"{count} {name}{'' if count == 1 else 's'}"
        for count, name in ((hours, "hour"), (minutes, "minute"))
        if count
    ]
    return " and ".join(parts) if parts else "less than a minute"


class ConnectionCommands:
    """Commands for one server."""

    def __init__(self, conn: ServerConnection) -> None:
        self.conn = conn
        # Each command is the method of the same name.
        self.table: dict[str, Callable[[str], None]] = {
            name: getattr(self, name) for name in CONNECTION_COMMANDS
        }

    def handle(self, command: str, argument: str) -> bool:
        """Run a command on this server. Returns True if it was one of ours."""
        run = self.table.get(command)
        if run is None:
            return False
        run(argument.strip())  # a script may pass only spaces, which is no argument at all
        return True

    def usage(self, text: str) -> None:
        self.conn.add_message(text, speak=True)

    def join(self, argument: str) -> None:
        if not argument:
            self.usage("Usage: /join #channel, or /join #channel password")
            return
        wanted = channels_to_join(argument)
        if not wanted:  # only commas
            self.usage("Usage: /join #channel, or /join #channel password")
            return
        for channel, key in wanted:
            if key:
                # Kept for joining again after a drop, and offered for saving once you are in.
                self.conn.channel_keys[irc_lower(channel)] = key
                self.conn.offer_keys[irc_lower(channel)] = key
        self.conn.pending_switch = wanted[0][0].lower()
        for channel, key in wanted:
            self.conn.send_raw("JOIN " + channel + (" " + key if key else ""))

    def kick(self, argument: str) -> None:
        """/kick name reason, or /kick #channel name reason (release 9.68.1)."""
        usage = "Usage: /kick name reason, or /kick #channel name reason"
        if not argument:
            self.usage(usage)
            return
        found = self.in_a_channel(argument)
        if found is None:
            return
        channel, rest = found
        name, _, reason = rest.partition(" ")
        if not name:
            self.usage(usage)
            return
        reason = reason.strip()
        self.conn.send_raw(f"KICK {channel} {name}" + (f" :{reason}" if reason else ""))

    def ban(self, argument: str) -> None:
        """/ban name (release 2.8): bans them from the channel you are in, by nickname
        (name!*@*). A full mask, such as *!*@example.com, is used as it is."""
        found = self.in_a_channel(argument)
        if found is None:
            return
        channel, rest = found
        if not rest:
            self.usage("Usage: /ban name, or /ban #channel name")
            return
        self.conn.send_raw(f"MODE {channel} +b {mask_of(rest.split()[0])}")

    # ---- quick operator commands (release 9.31) -------------------------------------

    def give(self, argument: str, change: str, command: str, masks: bool = False) -> None:
        """MODE channel change name, for each name typed: /op bob alice. With masks, a
        nickname becomes name!*@*, as /ban does, and a full mask is used as it is."""
        found = self.in_a_channel(argument)
        if found is None:
            return
        channel, rest = found
        names = rest.split()
        if not names:
            self.usage(f"Usage: /{command} name, or /{command} #channel name; several names are fine.")
            return
        for name in names[:20]:
            target = mask_of(name) if masks else name
            self.conn.send_raw(f"MODE {channel} {change} {target}")

    def op(self, argument: str) -> None:
        self.give(argument, "+o", "op")

    def deop(self, argument: str) -> None:
        self.give(argument, "-o", "deop")

    def voice(self, argument: str) -> None:
        self.give(argument, "+v", "voice")

    def devoice(self, argument: str) -> None:
        self.give(argument, "-v", "devoice")

    def unban(self, argument: str) -> None:
        self.give(argument, "-b", "unban", masks=True)

    def quiet(self, argument: str) -> None:
        """+q: they stay in the channel but cannot talk, on servers such as Libera.Chat."""
        self.give(argument, "+q", "quiet", masks=True)

    def unquiet(self, argument: str) -> None:
        self.give(argument, "-q", "unquiet", masks=True)

    def kickban(self, argument: str) -> None:
        """/kickban name reason: bans them, then kicks them, so they cannot come straight back."""
        found = self.in_a_channel(argument)
        if found is None:
            return
        channel, rest = found
        name, _, reason = rest.partition(" ")
        if not name:
            self.usage("Usage: /kickban name reason, or /kickban #channel name reason")
            return
        reason = reason.strip()
        self.conn.send_raw(f"MODE {channel} +b {mask_of(name)}")
        self.conn.send_raw(f"KICK {channel} {name}" + (f" :{reason}" if reason else ""))

    def channel(self, argument: str) -> None:
        conn = self.conn
        if not argument:
            self.usage("Usage: /channel name")
            return
        word = argument.split()[0]
        named = parse_channels(argument)
        found = conn.find_place(word)  # a conversation's name, as typed
        if found is None and not named:  # only commas (release 9.47.1)
            self.usage("Usage: /channel name")
            return
        if found is None:
            found = conn.find_place(named[0])
        if found is None:  # part of a name, such as py for #python (release 5.8)
            part = irc_lower(word.lstrip("#&"))
            matches = [name for name in [*conn.joined, *conn.queries] if part and part in irc_lower(name)]
            if len(matches) == 1:
                found = matches[0]
            elif matches:
                self.usage(f"{len(matches)} have {word} in their names: {', '.join(matches)}.")
                return
            else:
                self.usage("You are not in " + named[0] + ".")
                return
        conn.switch_to(found)
        conn.add_message("Now talking in " + found + ".", speak=True)

    def channels(self, argument: str) -> None:
        conn = self.conn
        if not conn.joined and not conn.queries:
            self.usage("You are not in any channel.")
            return
        parts = []
        if conn.joined:
            parts.append("You are in " + ", ".join(conn.joined) + ".")
        if conn.queries:
            parts.append("Private conversations with " + ", ".join(conn.queries) + ".")
        parts.append("Talking in " + (conn.channel or "none") + ".")
        conn.add_message(" ".join(parts), speak=True)

    def part(self, argument: str) -> None:
        """/part leaves the channel you are in. /part #channel reason leaves that one, and
        says why (release 9.68.1; before, only the reason's first word was sent)."""
        conn = self.conn
        words = argument.split()
        if not words:
            if not conn.channel:
                self.usage("You are not in a channel.")
                return
            if conn.channel[0] not in "#&":  # a private conversation (release 9.72)
                self.usage(
                    f"You are talking privately with {self.partner()}, not in a channel. "
                    "/close ends the conversation."
                )
                return
            conn.send_raw("PART " + conn.channel)
            return
        channels = [words.pop(0)]
        while words and words[0][0] in "#&":  # /part #a, #b
            channels.append(words.pop(0))
        names = [name for word in channels for name in word.split(",") if name]
        if not names:  # only commas
            self.usage("Usage: /part, or /part #channel reason")
            return
        if len(names) == 1 and names[0][0] not in "#&":
            names = [conn.find_place("#" + names[0]) or names[0]]
            if words and names[0][0] not in "#&":  # a reason on its own: never sent as a channel's name
                self.usage(
                    f"You are not in #{names[0]}. To leave with a reason, type the channel first, "
                    "such as /part #test bye for now."
                )
                return
        for name in names:
            conn.join_settled(name)  # one a reconnect had not got to yet is not joined later either
        conn.send_raw("PART " + ",".join(names) + (" :" + " ".join(words) if words else ""))

    def nick(self, argument: str) -> None:
        if not argument:
            self.usage("Usage: /nick newname")
            return
        self.conn.asked_nick = argument.split()[0]
        self.conn.send_raw("NICK " + self.conn.asked_nick)

    def msg(self, argument: str) -> None:
        target, _, message = argument.partition(" ")
        if not target or not message.strip():
            self.usage("Usage: /msg name message")
            return
        conn = self.conn
        if not conn.send_chat(target, message.strip()):
            return  # it said why (release 9.68.1)
        place, _ = conn.group_target(target)  # /msg @#test: it belongs in #test (release 9.72)
        conn.show_own("You to " + target + ": " + message.strip(), place, f"{conn.nick}: {message.strip()}")
        conn.frame.spoke(conn, place)  # an answer, for Control+F5 and /sincemine (release 5.1)

    def amsg(self, argument: str) -> None:
        """/amsg back in 5 minutes: the message in every channel you are in on this server
        (release 4.52). Private conversations are left out."""
        conn = self.conn
        if not argument:
            self.usage("Usage: /amsg message, sent to every channel you are in on this server")
            return
        channels = [name for name in conn.joined if name[:1] in ("#", "&")]
        if not channels:
            self.usage("You are not in any channels on this server.")
            return
        count = 0
        for channel in channels:
            if not conn.send_chat(channel, argument):
                break  # not connected, which it said once (release 9.68.1)
            count += 1
            own = f"{conn.nick}: {argument}"
            conn.show_own(conn.channel_label(channel, "You: " + argument), channel, own)
        if not count:
            return
        conn.add_message(f"Sent to {count} channel{'s' if count != 1 else ''}.", speak=True)

    def me(self, argument: str) -> None:
        conn = self.conn
        if not conn.channel:
            self.usage("You are not in a channel.")
            return
        if not argument:
            self.usage("Usage: /me does something")
            return
        # Your /autofix fixes, as in messages (release 8.8). No capital: it follows your name.
        argument = say_as.fixed_words(conn.frame.settings.auto_fixes, argument)
        if not conn.send_chat(conn.channel, argument, action=True):
            return
        own = "* " + conn.nick + " " + argument
        conn.show_own(conn.channel_label(conn.channel, own), conn.channel, own)
        conn.frame.spoke(conn, conn.channel)  # release 5.1

    def reconnect(self, argument: str) -> None:
        if not self.conn.running:
            self.usage("This server is not connected. Type /connect to connect it.")
        else:
            self.conn.request_reconnect("manual")

    def in_a_channel(self, argument: str) -> tuple[str, str] | None:
        """For commands that work on a channel: (channel, the rest). The channel is
        the one typed first, or else the one you are talking in."""
        first, _, rest = argument.partition(" ")
        if first[:1] in ("#", "&"):
            return first, rest.strip()
        channel = self.conn.channel
        if not channel or channel[:1] not in ("#", "&"):
            self.usage("You are not talking in a channel. Type the channel name too.")
            return None
        return channel, argument

    def names(self, argument: str) -> None:
        """/names [channel]: who is in the channel. Control+N lists them too."""
        found = self.in_a_channel(argument)
        if found is None:
            return
        channel = found[0]
        members = self.conn.members
        if not members.known(channel):
            self.usage("You are not in " + channel + ", so its names list is not known.")
            return
        people = members.names(channel)
        count = f"{len(people)} {'person' if len(people) == 1 else 'people'}"
        self.usage(f"{channel}, {count}: " + ", ".join(people) + ".")

    def topic(self, argument: str) -> None:
        """/topic asks for the topic. /topic text changes it, if you are allowed."""
        found = self.in_a_channel(argument)
        if found is None:
            return
        channel, text = found
        self.conn.send_raw("TOPIC " + channel + (" :" + text if text else ""))

    def whois(self, argument: str) -> None:
        if not argument:
            self.usage("Usage: /whois name")
            return
        self.conn.send_raw("WHOIS " + argument.split()[0])

    def ctcp(self, argument: str) -> None:
        """/ctcp name request [more]: ask someone something, such as /ctcp bob CLIENTINFO."""
        words = argument.split(None, 2)
        if len(words) < 2:
            self.usage("Usage: /ctcp name request, such as /ctcp bob version")
            return
        self.conn.ctcp.ask(words[0], words[1], words[2] if len(words) > 2 else "")

    def ask_someone(self, verb: str, argument: str) -> None:
        """/version, /ping and /time: with no name, the person you are talking to privately."""
        conn = self.conn
        name = argument.split()[0] if argument else ""
        if not name and conn.channel and not conn.channel.startswith(("#", "&")):
            name = conn.channel
        if not name:
            self.usage(f"Usage: /{verb.lower()} name")
            return
        conn.ctcp.ask(name, verb)

    def version(self, argument: str) -> None:
        """/version name: which client they use."""
        self.ask_someone("VERSION", argument)

    def ping(self, argument: str) -> None:
        """/ping name: how long their answer takes to come back."""
        self.ask_someone("PING", argument)

    def time(self, argument: str) -> None:
        """/time name: the time where they are."""
        self.ask_someone("TIME", argument)

    def dcc(self, argument: str) -> None:
        """/dcc: file transfers and direct chats (dcc.py).
        /dcc on its own lists them. /dcc send name [file], /dcc chat name,
        /dcc accept [number or name], /dcc close [number or name]."""
        conn = self.conn
        action, _, rest = argument.partition(" ")
        action, rest = action.lower(), rest.strip()
        if action in ("", "list"):
            lines = conn.dcc.listing()
            if not lines:
                note = "" if conn.frame.settings.dcc else " They are off in settings, on the DCC tab."
                self.usage("No file transfers or direct chats." + note)
                return
            for line in lines[:-1]:
                conn.add_message(line)
            conn.add_message(lines[-1], speak=True)
        elif action == "send":
            name, _, file = rest.partition(" ")
            name = name or self.partner()
            if not name or name.startswith(("#", "&")):
                self.usage("Usage: /dcc send name, then choose the file, or /dcc send name file")
                return
            file = file.strip().strip('"') or conn.frame.choose_file(f"Choose a file to send to {name}")
            if file:
                conn.dcc.offer_file(name, Path(file))
        elif action == "chat":
            name = rest.split()[0] if rest else self.partner()
            if not name or name.startswith(("#", "&")):
                self.usage("Usage: /dcc chat name")
                return
            conn.dcc.offer_chat(name)
        elif action in ("accept", "get"):
            conn.dcc.accept(rest)
        elif action in ("close", "decline", "cancel"):
            conn.dcc.close_command(rest)
        else:
            self.usage(
                "Usage: /dcc to list, /dcc send name, /dcc chat name, /dcc accept or /dcc close, "
                "with a number or name to choose which."
            )

    def partner(self) -> str:
        """The person you are talking to privately, if you are."""
        place = self.conn.channel or ""
        return place.lstrip("=") if place and not place.startswith(("#", "&")) else ""

    def away(self, argument: str) -> None:
        """/away reason marks you away. /away on its own marks you back. Either way,
        auto-away (auto_away.py) leaves this server alone until /away on its own."""
        was_away = self.conn.away_by_hand
        was_reason, since = self.conn.away_reason, self.conn.away_since
        if argument and not was_away:
            self.conn.away_since = time.monotonic()
        self.conn.away_by_hand = bool(argument)
        self.conn.away_reason = argument  # for the away reply (release 3.34)
        self.conn.away_until = 0.0  # /away by hand ends an /awayfor (release 3.96)
        self.conn.auto_away = self.conn.auto_back = False
        self.conn.send_raw("AWAY :" + argument if argument else "AWAY")
        if argument or was_away:
            away_for = time.monotonic() - since if was_away and not argument else 0.0
            self.announce_away(argument, was_reason, away_for)

    def announce_away(self, reason: str, was_reason: str = "", away_for: float = 0.0) -> None:
        """Tell the channels you are in that you went away, or came back, if you chose
        that (release 4.90): "* Apple is now away: sleeping". Only /away and /awayfor
        do this; going away by yourself after some idle minutes never does. With "Announce it
        only in the channel I am in" (release 9.18), only that channel is told, and the
        channels you list with it that you are in."""
        settings = self.conn.frame.settings
        if not settings.away_announce or not self.conn.connected:
            return
        if reason:
            said = (settings.away_said or AWAY_SAID).replace("{reason}", reason)
        else:
            said = settings.back_said or (BACK_STATS_SAID if settings.back_stats else BACK_SAID)
            said = said.replace("{reason}", was_reason or "away").replace("{time}", away_time(away_for))
        said = " ".join(said.split())
        if not said:
            return
        skip = {irc_lower(name) for name in settings.away_skip}  # release 9.16, such as #idlerpg
        channels = list(self.conn.joined)
        if settings.away_here_only:  # release 9.18: some servers cut you off for the same line everywhere
            chosen = {irc_lower(self.conn.channel or "")} | {irc_lower(name) for name in settings.away_also}
            channels = [channel for channel in channels if irc_lower(channel) in chosen]
        for channel in channels:
            if irc_lower(channel) in skip:
                continue
            self.conn.send_chat(channel, said, action=True)
            own = "* " + self.conn.nick + " " + said
            self.conn.show_own(self.conn.channel_label(channel, own), channel, own)

    def notice(self, argument: str) -> None:
        target, _, text = argument.partition(" ")
        if not target or not text.strip():
            self.usage("Usage: /notice name message")
            return
        conn = self.conn
        if not conn.send_chat(target, text.strip(), kind="NOTICE"):
            return
        conn.show_own(
            "Notice to " + target + ": " + text.strip(),
            conn.group_target(target)[0],
            f"Notice from {conn.nick}: {text.strip()}",
        )

    def query(self, argument: str) -> None:
        """/query name [message]: talk privately with someone. Your typing goes to them."""
        conn = self.conn
        nick, _, text = argument.partition(" ")
        if not nick or nick[:1] in ("#", "&"):
            self.usage("Usage: /query name, or /query name message")
            return
        name = conn.open_query(nick.lstrip("@+%&~"))
        conn.switch_to(name)
        conn.add_message(
            f"Now talking privately with {name}. Type /close to end it, or /channel to go back.", speak=True
        )
        if text.strip() and conn.send_chat(name, text.strip()):
            conn.show_own("You to " + name + ": " + text.strip(), name, f"{conn.nick}: {text.strip()}")

    def close(self, argument: str) -> None:
        """/close [name]: end a private conversation."""
        conn = self.conn
        name = argument.split()[0] if argument else conn.channel
        if not name:
            self.usage("Usage: /close name")
            return
        if name[:1] in ("#", "&"):
            self.usage("That is a channel. Use /part to leave it.")
            return
        found = conn.find_place(name)
        if found is None:
            self.usage("You have no private conversation with " + name + ".")
            return
        conn.close_query(found)
        now = f" Now talking in {conn.channel}." if conn.channel else ""
        conn.add_message(f"Closed the conversation with {found}.{now}", speak=True)

    def invite(self, argument: str) -> None:
        nick, _, rest = argument.partition(" ")
        if not nick:
            self.usage("Usage: /invite name, or /invite name channel")
            return
        words = rest.split()
        if words:  # a channel typed without its #, as /join takes it (release 9.68.1)
            channel = words[0] if words[0][0] in "#&" else "#" + words[0]
        else:
            found = self.in_a_channel("")
            if found is None:
                return
            channel = found[0]
        self.conn.send_raw(f"INVITE {nick} {channel}")

    def mode(self, argument: str) -> None:
        """/mode shows the channel's modes. /mode +o bob (or /mode #channel +o bob)
        changes them. /mode with your own name changes yours."""
        first = argument.split()[0] if argument else ""
        if first and first[:1] not in ("#", "&", "+", "-"):
            self.conn.send_raw("MODE " + argument)  # a nickname, such as your own
            return
        found = self.in_a_channel(argument)
        if found is not None:
            channel, changes = found
            self.conn.send_raw("MODE " + channel + (" " + changes if changes else ""))

    def raw(self, argument: str) -> None:
        """/raw line (or /quote line) sends a line to the server exactly as typed."""
        if not argument:
            self.usage("Usage: /raw line, which sends the line to the server as it is.")
            return
        words = argument.split()
        if len(words) > 1 and words[0].upper() == "NICK":
            self.conn.asked_nick = words[1].removeprefix(":")  # as /nick does (release 9.68.6)
        self.conn.send_raw(argument)
        self.conn.add_message("Sent to the server: " + argument)

    def quote(self, argument: str) -> None:
        self.raw(argument)

    def motd(self, argument: str) -> None:
        """/motd asks the server for its message of the day again; /motd and a server's
        address asks that one, on the same network (release 9.7)."""
        if not self.conn.connected:  # release 9.68.6: it was remembered for the next connection
            self.conn.add_message("Not connected right now.", speak=True)
            return
        target = argument.split()[0] if argument.split() else ""
        self.conn.motd_asked = True
        self.conn.send_raw("MOTD " + target if target else "MOTD")
        self.conn.add_message("Asked the server for its message of the day.")

    def forgetcertificate(self, argument: str) -> None:
        """/forgetcertificate: forget this server's own certificate (release 3.2), so
        the next connection remembers the one it shows then."""
        profile = self.conn.profile
        if not profile.trust_own_certificate:
            self.usage(
                f"{profile.name} does not accept its own certificate, so nothing is remembered for it. "
                'Tick "Accept this server\'s own certificate" in its settings to use that.'
            )
            return
        try:
            forgot = known_certificates.forget(profile.server, profile.port)
        except OSError as error:  # release 9.47.1
            self.usage(f"The certificate for {profile.name} could not be forgotten: {error}. Try again.")
            return
        if forgot:
            self.usage(
                f"Forgot the certificate remembered for {profile.name}. The next connection "
                "remembers the one it shows then."
            )
        else:
            self.usage(f"No certificate is remembered for {profile.name} yet.")

    def servercertificate(self, argument: str) -> None:
        """/servercertificate: the fingerprint of the certificate this server showed
        (release 3.3), to check with its owner, and whether an authority vouches for it."""
        self.usage(self.conn.server_certificate())

    def setname(self, argument: str) -> None:
        """/setname words: your real name, changed while connected (IRCv3 setname, release 3.16)."""
        conn = self.conn
        if not conn.frame.settings.real_names:
            self.usage(
                "Changing your real name while connected is off. Switch it on in settings, "
                "IRCv3 features tab: Let me change my real name (Alt+N)."
            )
        elif not conn.caps.has("setname"):
            self.usage("This server cannot change your real name while you are connected.")
        elif not argument:
            self.usage("Usage: /setname and your new real name.")
        else:
            conn.send_raw("SETNAME :" + argument)

    def verify(self, argument: str) -> None:
        """/verify code: finish registering, with the code the server sent (release 3.15)."""
        conn = self.conn
        if not conn.verifying:
            self.usage(account_registration.NOTHING_TO_VERIFY)
        elif not argument or len(argument.split()) != 1:
            self.usage(account_registration.VERIFY_USAGE)
        else:
            conn.send_raw(f"VERIFY {conn.verifying} {argument}")

    def myprofile(self, argument: str) -> None:
        """/myprofile: say, set or clear your profile (release 3.18, profiles.py)."""
        self.conn.profiles.mine(argument)

    def caps(self, argument: str) -> None:
        """/caps: which IRCv3 abilities are switched on for this server."""
        self.usage(self.conn.caps.describe())

    def history(self, argument: str) -> None:
        """/history [how many]: ask the server for earlier messages where you are talking."""
        conn = self.conn
        if argument and not (argument.isdecimal() and len(argument) < 9 and 0 < int(argument) <= 1000):
            self.usage("Usage: /history, or /history and how many messages.")
            return
        if not conn.channel:
            self.usage("You are not in a channel or conversation.")
            return
        if conn.ask_history(conn.channel, int(argument) if argument else None, quiet=False):
            conn.add_message(f"Asking for the history of {conn.channel}.")
