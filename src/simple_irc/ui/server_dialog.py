# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The window for adding or changing one server.

Release 2.3 added second-choice nicknames, asking NickServ for your nickname
back (REGAIN), channel passwords (#secret password in the channels box), and
lines to send after connecting. Release 3.2 added signing in without sending
the password (SCRAM), and accepting a server's own certificate."""

import re
import sys

import wx

from simple_irc.network.connection_commands import CONNECT_ALLOWED
from simple_irc.settings.settings_store import ServerProfile, validate_profile
from simple_irc.ui.linux_small_screen import fit_small_screen
from simple_irc.ui.typing_box import USES_UTF16_OFFSETS, to_box


def joined_up(text: str) -> tuple[int, int, str, str] | None:
    """The first line that seems to hold two commands, such as "/join #a /msg bot hi" (release
    9.42): its number from 0, where the second one starts, and the two commands."""
    for row, line in enumerate(text.splitlines()):
        first = line.split(maxsplit=1)[0] if line.strip() else ""
        for found in re.finditer(r"(?<=\s)/(\w+)(?!\S)", line):
            if (
                first.startswith("/")
                and line[: found.start()].strip()
                and found[1].lower() in CONNECT_ALLOWED
            ):
                return row, found.start(), first, found[0]
    return None


def command_in_channels(text: str) -> tuple[int, int, str] | None:
    """The first command in the channels to join, such as the /msg in "#idlerpg/msg", which would
    be joined as a channel each time you connect (release 9.49.4): where it starts, where that
    channel's part of the box ends, and the command."""
    for found in re.finditer(r"/(\w+)(?=[\s,]|$)", text):
        if found[1].lower() in CONNECT_ALLOWED:
            comma = text.find(",", found.end())
            return found.start(), len(text) if comma < 0 else comma, found[0]
    return None


class ServerDialog(wx.Dialog):
    def __init__(
        self,
        parent: wx.Window | None,
        profile: ServerProfile | None,
        other_names: list[str],
        title: str,
        note: str = "",
    ) -> None:
        """profile is the server being changed, or None for a new one.
        other_names are the names already taken by the other servers.
        note, if given, is read as the window opens: what a link gives (release 9.46.2)."""
        super().__init__(parent, title=title)
        profile = profile or ServerProfile()
        self.other_names = other_names
        self.result: ServerProfile | None = None

        self.note_box: wx.TextCtrl | None = None
        if note:  # a box of one line, so a screen reader reads all of it
            note_label = wx.StaticText(self, label="What this link &gives")
            self.note_box = wx.TextCtrl(self, value=note, style=wx.TE_READONLY, name="What this link gives")

        # Each label is created just before its box, so screen readers
        # use the label as the box's name. The & sets the Alt key.
        name_label = wx.StaticText(self, label="&Name for this server")
        self.name_box = wx.TextCtrl(self, value=profile.name, name="Name for this server")
        server_label = wx.StaticText(self, label="&Server address")
        self.server_box = wx.TextCtrl(self, value=profile.server, name="Server address")
        port_label = wx.StaticText(self, label="Por&t")
        self.port_box = wx.TextCtrl(self, value=str(profile.port), name="Port")
        nick_label = wx.StaticText(self, label="Nic&kname")
        self.nick_box = wx.TextCtrl(self, value=profile.nick, name="Nickname")
        alt_label = wx.StaticText(
            self, label="Second-choice n&icknames if yours is taken, separated by commas (optional)"
        )
        self.alt_box = wx.TextCtrl(self, value=profile.alt_nicks, name="Second-choice nicknames")
        channels_label = wx.StaticText(
            self, label="&Channels to join, separated by commas; one with a password as #secret password"
        )
        self.channels_box = wx.TextCtrl(self, value=profile.channels, name="Channels to join")
        account_label = wx.StaticText(
            self, label="&Login name, if the server needs you to sign in (blank uses your nickname)"
        )
        self.account_box = wx.TextCtrl(self, value=profile.account, name="Login name")
        password_label = wx.StaticText(
            self,
            label=(
                "&Password for signing in (on Linux saved only with the Privacy tab's keyring box ticked)"
                if sys.platform == "linux"
                else "&Password for signing in (saved securely on this computer)"
            ),
        )
        self.password_box = wx.TextCtrl(self, value=profile.password, style=wx.TE_PASSWORD, name="Password")
        certificate_label = wx.StaticText(
            self, label="Certificate &file for signing in without a password (optional)"
        )
        self.certificate_box = wx.TextCtrl(self, value=profile.certificate, name="Certificate file")
        self.browse_button = wx.Button(self, label="&Browse for a certificate file...")
        self.browse_button.Bind(wx.EVT_BUTTON, self.on_browse)
        proxy_label = wx.StaticText(
            self, label="Pro&xy, blank for none (tor, or socks5://host:port, or http://host:port)"
        )
        self.proxy_box = wx.TextCtrl(self, value=profile.proxy, name="Proxy")
        commands_label = wx.StaticText(
            self,
            label="C&ommands to send after connecting, one per line, such as /msg ChanServ invite #private",
        )
        self.commands_box = wx.TextCtrl(
            self,
            value=profile.connect_commands,
            style=wx.TE_MULTILINE,
            size=self.FromDIP(wx.Size(-1, 70)),
            name="Commands to send after connecting",
        )
        self.front_box = wx.CheckBox(self, label="Stay in my usual channel when these commands &join another")
        self.front_box.SetValue(profile.stay_in_front)
        bouncer_label = wx.StaticText(
            self, label="Bo&uncer network to use, on a soju bouncer (blank for none)"
        )
        self.bouncer_box = wx.TextCtrl(self, value=profile.bouncer_network, name="Bouncer network")
        self.auto_box = wx.CheckBox(self, label="Connect &when the program starts")
        self.auto_box.SetValue(profile.autoconnect)
        self.regain_box = wx.CheckBox(
            self,
            label="If someone has your nickname, ask NickServ to give it back (&REGAIN; needs the password, "
            "and only once signing in worked)",
        )
        self.regain_box.SetValue(profile.regain)
        self.scram_box = wx.CheckBox(
            self,
            label="Sign in wit&hout sending my password (SCRAM); ask me first if it has to be sent",
        )
        self.scram_box.SetValue(profile.scram)
        self.trust_box = wx.CheckBox(
            self,
            label="&Accept this server's own certificate if no authority vouches for it; "
            "remember it the first time, and refuse if it ever changes",
        )
        self.trust_box.SetValue(profile.trust_own_certificate)

        grid = wx.FlexGridSizer(cols=2, vgap=8, hgap=10)
        grid.AddGrowableCol(1)
        for label, box in [
            (name_label, self.name_box),
            (server_label, self.server_box),
            (port_label, self.port_box),
            (nick_label, self.nick_box),
            (alt_label, self.alt_box),
            (channels_label, self.channels_box),
            (account_label, self.account_box),
            (password_label, self.password_box),
            (certificate_label, self.certificate_box),
            (proxy_label, self.proxy_box),
            (commands_label, self.commands_box),
            (bouncer_label, self.bouncer_box),
        ]:
            grid.Add(label, 0, wx.ALIGN_CENTER_VERTICAL)
            grid.Add(box, 1, wx.EXPAND)
            if box is self.commands_box:
                grid.AddSpacer(0)
                grid.Add(self.front_box)
        self.server_box.SetMinSize(self.FromDIP(wx.Size(320, -1)))

        self.boxes = {
            "name": self.name_box,
            "server": self.server_box,
            "port": self.port_box,
            "nick": self.nick_box,
            "account": self.account_box,
            "password": self.password_box,
            "certificate": self.certificate_box,
            "proxy": self.proxy_box,
            "alt_nicks": self.alt_box,
            "connect_commands": self.commands_box,
            "bouncer_network": self.bouncer_box,
        }
        self.Bind(wx.EVT_BUTTON, self.on_ok, id=wx.ID_OK)

        sizer = wx.BoxSizer(wx.VERTICAL)
        if self.note_box is not None:
            sizer.Add(note_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
            sizer.Add(self.note_box, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)
        sizer.Add(grid, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(self.browse_button, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        sizer.Add(self.auto_box, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        sizer.Add(self.regain_box, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        sizer.Add(self.scram_box, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        sizer.Add(self.trust_box, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        sizer.Add(self.CreateStdDialogButtonSizer(wx.OK | wx.CANCEL), 0, wx.EXPAND | wx.ALL, 10)
        self.SetSizerAndFit(sizer)
        fit_small_screen(self)  # release 9.58
        if sys.platform == "darwin":
            from simple_irc.ui.mac_accessibility import label_named_fields

            label_named_fields(self)
        (self.note_box or self.name_box).SetFocus()

    def on_browse(self, event: wx.CommandEvent) -> None:
        dialog = wx.FileDialog(
            self,
            "Choose your certificate file",
            wildcard="Certificate files (*.pem)|*.pem|All files (*.*)|*.*",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        )
        if dialog.ShowModal() == wx.ID_OK:
            self.certificate_box.SetValue(dialog.GetPath())
        dialog.Destroy()
        self.certificate_box.SetFocus()

    def on_ok(self, event: wx.CommandEvent) -> None:
        """Check the boxes before closing. If something is wrong, stay open."""
        profile, problem, field = validate_profile(
            {
                "name": self.name_box.GetValue(),
                "server": self.server_box.GetValue(),
                "port": self.port_box.GetValue(),
                "nick": self.nick_box.GetValue(),
                "channels": self.channels_box.GetValue(),
                "autoconnect": self.auto_box.GetValue(),
                "account": self.account_box.GetValue(),
                "password": self.password_box.GetValue(),
                "certificate": self.certificate_box.GetValue(),
                "proxy": self.proxy_box.GetValue(),
                "alt_nicks": self.alt_box.GetValue(),
                "regain": self.regain_box.GetValue(),
                "connect_commands": self.commands_box.GetValue(),
                "bouncer_network": self.bouncer_box.GetValue(),
                "scram": self.scram_box.GetValue(),
                "trust_own_certificate": self.trust_box.GetValue(),
                "stay_in_front": self.front_box.GetValue(),
            },
            self.other_names,
        )
        if problem is not None:
            wx.MessageBox(problem, "Check your settings", wx.OK | wx.ICON_WARNING, self)
            if field is not None:
                self.boxes[field].SetFocus()
            return
        if not self.only_channels() or not self.one_command_a_line():
            return
        self.result = profile
        event.Skip()  # everything is fine, so let the dialog close

    def only_channels(self) -> bool:
        """Ask about a command in the channels to join. False means stay, with it selected. A
        channel's name may really end like that, so you can save it anyway."""
        text = self.channels_box.GetValue()
        found = command_in_channels(text)
        if found is None:
            return True
        start, end, command = found
        answer = wx.MessageBox(
            f"Channels to join has the command {command} in it. It would be taken as part of a "
            "channel's name or password, each time you connect. Commands go in the box for commands "
            "to send after connecting, each on its own line.\n\n"
            f"Save it like this anyway? No goes back to the box with {command}, and anything after it "
            "up to the next comma, selected: press Delete to take it out.",
            "A command in the channels",
            wx.YES_NO | wx.NO_DEFAULT | wx.ICON_WARNING,
            self,
        )
        if answer == wx.YES:
            return True
        if USES_UTF16_OFFSETS:
            start, end = to_box(text, start), to_box(text, end)
        self.channels_box.SetFocus()
        self.channels_box.SetSelection(start, end)
        return False

    def one_command_a_line(self) -> bool:
        """Ask about two commands on one line. False means stay, to put it right. It may be
        meant, as in a message that mentions a command, so you can save it anyway."""
        text = self.commands_box.GetValue()
        found = joined_up(text)
        if found is None:
            return True
        row, column, first, second = found
        if USES_UTF16_OFFSETS:
            column = to_box(text.splitlines()[row], column)
        answer = wx.MessageBox(
            f"In the commands to send after connecting, {first} and {second} are on the same line, so "
            f"{second} will not be sent as a command. Each command needs its own line.\n\n"
            f"Save it like this anyway? No goes back to just before {second}: press Enter there to "
            "put it on its own line.",
            "Two commands on one line",
            wx.YES_NO | wx.NO_DEFAULT | wx.ICON_WARNING,
            self,
        )
        if answer == wx.YES:
            return True
        self.commands_box.SetFocus()
        self.commands_box.SetInsertionPoint(self.commands_box.XYToPosition(column, row))
        return False
