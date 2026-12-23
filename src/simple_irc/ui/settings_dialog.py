# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The settings window, in tabs (version 43, grouped by what they are about in
1.5). Control+Tab and Control+Shift+Tab, or Control+Page Down and Page Up, go
from one tab to the next:

  Servers   the list of servers, with Add, Add from the list of networks, Edit and Remove
  Speech    what is spoken: new messages, your own, quiet mode, typing, links, mentions
  Window    what is shown: separate windows, the people list, labels, times, history, echo,
            and whether /whois answers in the who-is window
  Keys      the review keys and the repeat keys
  Sounds    sounds on or off, the sound pack and its volume, and the sound for
            each event, each played as you move to it
  Notifications  Windows notifications, the taskbar button, the system tray (alerts.py)
  Friends   the friends list for each server (/notify), and what is said
  Away      marking you away after a while, and saying what you missed when you are back
  Scripts   mIRC-style scripts, and asking before they send raw lines
  Privacy   what other people and servers learn: CTCP replies, typing, read markers, chat logs,
            locking commands sent after connecting and channel passwords (release 3.3),
            and the update check, where this copy has an address to check at
  DCC       file transfers and direct chats: on or off, the folder, ports and address

Some switches only work on servers that offer them (IRCv3, capabilities.py):
history and echo (Window), hearing typing (Speech), sharing typing and read
markers (Privacy). Alt keys only reach the tab you are on, so each tab has its own."""

import sys
from dataclasses import replace
from pathlib import Path

import wx

from simple_irc import app_info
from simple_irc.protocol.irc_protocol import irc_lower, nick_problem
from simple_irc.settings import say_as
from simple_irc.settings.dcc_choices import (
    address_problem,
    clean_address,
    clean_folder,
    clean_ports,
    folder_problem,
    ports_problem,
)
from simple_irc.settings.settings_store import (
    AWAY_SAID,
    BACK_SAID,
    BACK_STATS_SAID,
    DEFAULT_PROFILE,
    MAX_AWAY_MINUTES,
    MAX_NOTIFY,
    NOISE_KINDS,
    NOISE_MODES,
    TEXT_COLOURS,
    TYPING_NAMES,
    ServerProfile,
    Settings,
    carry_locked,
    clean_away_message,
    clean_channel_list,
    clean_mention_words,
    new_profile_id,
)
from simple_irc.settings.sound_choices import (
    EVENTS,
    MAX_VOLUME,
    MIN_VOLUME,
    OFF,
    SPOKEN,
    STANDARD,
    shown,
    volume_of,
    with_event_sound,
    with_pack_volume,
)
from simple_irc.ui import fonts, sounds, speech
from simple_irc.ui.linux_small_screen import fit_small_screen
from simple_irc.ui.network_choice import choose_network
from simple_irc.ui.reading_buffers import READING_KEYS, everything_printed
from simple_irc.ui.server_dialog import ServerDialog


def describe(profile: ServerProfile) -> str:
    """How a server reads in the list."""
    start = "connects at start" if profile.autoconnect else "does not connect at start"
    signs_in = ", signs in" if profile.password or profile.certificate else ""
    return f"{profile.name}: {profile.server} port {profile.port}, nickname {profile.nick}, {start}{signs_in}"


# What the choices for the typing click's name read as, in the order of TYPING_NAMES.
TYPING_NAME_LABELS = ("Every time", "At most once a minute for each person", "Never, only the click")

# Release 9.26: the long Speech, Window and Keys tabs are split into smaller ones.
TABS = (
    "Servers",
    "Speech",
    "Speech details",
    "Window",
    "Starting and closing",
    "Reading keys",
    "Buffers",  # release 9.49.1: the reading buffers, from the Reading keys tab
    "Typing",
    "IRCv3 features",
    "Sounds",
    "Notifications",
    "Friends",
    "Away",
    "Scripts",
    "Privacy",
    "DCC",
)


def tab_named(words: str) -> str | None:
    """The tab someone typed the name of, or the start of it, or None (release 9.49.1)."""
    wanted = " ".join(words.lower().split())
    matches = [name for name in TABS if name.lower().startswith(wanted)] if wanted else []
    return next((name for name in matches if name.lower() == wanted), matches[0] if matches else None)


def own_wording(typed: str, *standard: str) -> str:
    """An away or back wording as typed on the Away tab: blank if it is a standard
    one, so a later change to the standard wording reaches you (release 4.90)."""
    wording = clean_away_message(typed)
    return "" if wording in standard else wording


class SettingsDialog(wx.Dialog):
    def __init__(self, parent: wx.Window, settings: Settings) -> None:
        super().__init__(parent, title="Settings")

        # A working copy. Nothing changes until you press OK.
        self.original = settings
        self.servers = list(settings.servers)
        self.friends = list(settings.notify_list)  # (server id, nickname), changed on the Friends tab
        self.notebook = wx.Notebook(self, name="Settings tabs")
        # Choice boxes that stand for two switches each (release 9.26): see switch_choice.
        self.switch_choices: list[tuple[wx.Choice, list[dict[str, bool]], int]] = []
        pages = {name: wx.Panel(self.notebook) for name in TABS}

        # Each label is created just before its box, so screen readers
        # use the label as the box's name. The & sets the Alt key.

        # ---- Servers ----
        page = pages["Servers"]
        servers_label = wx.StaticText(page, label="&Servers")
        self.server_list = wx.ListBox(page, name="Servers", size=self.FromDIP(wx.Size(460, 110)))
        self.add_button = wx.Button(page, label="A&dd server...")
        self.add_network_button = wx.Button(page, label="Add from the list of net&works...")
        self.edit_button = wx.Button(page, label="&Edit server...")
        self.remove_button = wx.Button(page, label="Re&move server")
        # Release 2.10: back up and restore. Restoring closes this window first.
        self.backup_button = wx.Button(page, label="&Back up my settings...")
        self.restore_button = wx.Button(page, label="&Restore settings from a backup...")
        self.restore_requested = False
        self.server_list.Bind(wx.EVT_LISTBOX, self.on_select)
        self.server_list.Bind(wx.EVT_LISTBOX_DCLICK, self.on_edit)
        self.add_button.Bind(wx.EVT_BUTTON, self.on_add)
        self.add_network_button.Bind(wx.EVT_BUTTON, self.on_add_network)
        self.edit_button.Bind(wx.EVT_BUTTON, self.on_edit)
        self.remove_button.Bind(wx.EVT_BUTTON, self.on_remove)
        self.backup_button.Bind(wx.EVT_BUTTON, self.on_backup)
        self.restore_button.Bind(wx.EVT_BUTTON, self.on_restore)
        buttons = wx.BoxSizer(wx.HORIZONTAL)
        buttons.Add(self.add_button, 0, wx.RIGHT, 8)
        buttons.Add(self.add_network_button, 0, wx.RIGHT, 8)
        buttons.Add(self.edit_button, 0, wx.RIGHT, 8)
        buttons.Add(self.remove_button, 0)
        backups = wx.BoxSizer(wx.HORIZONTAL)
        backups.Add(self.backup_button, 0, wx.RIGHT, 8)
        backups.Add(self.restore_button, 0)
        self.lay_out(page, [servers_label, self.server_list, buttons, backups])

        # ---- Speech ----
        page = pages["Speech"]
        speak_label, self.speak_choice = self.switch_choice(  # release 9.26
            page,
            "&Speak new messages (Alt+S in the window)",
            [
                ("All of them", dict(speak_new=True, quiet_mode=False)),
                (
                    "Only mentions, private messages and important notices (quiet mode)",
                    dict(speak_new=True, quiet_mode=True),
                ),
                ("None", dict(speak_new=False)),
            ],
        )
        words_label = wx.StaticText(
            page, label="Other words that count as me&ntions, separated by commas (your nickname always does)"
        )
        self.words_box = wx.TextCtrl(
            page, value=", ".join(settings.mention_words), name="Other words that count as mentions"
        )
        # Release 3.22: words said another way (say_as.py).
        say_as_label = wx.StaticText(
            page, label="Words and names said another wa&y, one to a line, such as: ty = thank you"
        )
        self.say_as_box = wx.TextCtrl(
            page,
            value=say_as.as_text(settings.say_as),
            style=wx.TE_MULTILINE | wx.TE_DONTWRAP,
            size=self.FromDIP(wx.Size(-1, 80)),
            name="Words and names said another way, one to a line",
        )
        self.own_box = self.check(page, "Speak your o&wn messages (Alt+W in the window)", settings.speak_own)
        self.parts_box = self.check(
            page, "Say how many &parts a long message of yours was sent in", settings.say_parts
        )
        self.short_links_box = self.check(
            page, "Say &links as just their site, such as: link to example.com", settings.short_links
        )
        self.quiet_own_box = self.check(
            page, "Quiet mode &also silences your own messages", settings.quiet_own
        )
        self.hear_typing_box = self.check(
            page, "Say when someone is &typing to you privately (IRCv3)", settings.hear_typing
        )
        typing_label, self.typing_choice = self.switch_choice(  # releases 5.0 and 5.2; 9.26
            page,
            "When someone starts typing to me or in a channel (&1)",
            [
                ("Say nothing", dict(typing_click=False)),
                (
                    "A click and their name, in the channel I am in",
                    dict(typing_click=True, typing_everywhere=False),
                ),
                (
                    "A click and their name in every channel I am in, with the channel's name",
                    dict(typing_click=True, typing_everywhere=True),
                ),
            ],
        )
        # Release 9.5: how often the typing click says the name.
        typing_name_label = wx.StaticText(page, label="Say the name with the typing click (&9)")
        self.typing_name_choice = wx.Choice(
            page, choices=list(TYPING_NAME_LABELS), name="Say the name with the typing click"
        )
        self.typing_name_choice.SetSelection(TYPING_NAMES.index(settings.typing_name))
        self.channel_wakes_box = self.check(  # release 5.6
            page,
            'Say "#python wakes up" when a channel talks after 10 minutes of quiet (&4)',
            settings.channel_wakes,
        )
        self.move_counts_box = self.check(  # release 5.9
            page, "When I move to a channel, say how many new messages it has (&5)", settings.move_counts
        )
        self.emoji_names_box = self.check(  # release 7.4
            page, "Say emoji by name, such as grinning face (&7)", settings.emoji_names
        )
        self.calm_capitals_box = self.check(  # release 7.9
            page,
            "Say words written in capitals in ordinary letters, such as I AM SO HAPPY (&8)",
            settings.calm_capitals,
        )
        self.place_once_box = self.check(  # release 6.1
            page,
            "Say a channel's name only when it changes, when messages come from several channels (&6)",
            settings.place_once,
        )
        self.note_on_join_box = self.check(  # release 4.98
            page, "Say my note about someone when they join a channel I am in (&2)", settings.note_on_join
        )
        self.reply_mentions_box = self.check(
            page,
            "&Replies and reactions to my messages count as mentions (IRCv3, needs echo, above)",
            settings.reply_mentions,
        )
        # Release 3.17: people's accounts, and invites to others (IRCv3).
        self.account_notices_box = self.check(
            page, "Say when people sign in to or out of their accounts (IRCv3, &1)", settings.account_notices
        )
        self.invite_notices_box = self.check(
            page,
            "Say when someone &invites another person to a channel you are in (IRCv3)",
            settings.invite_notices,
        )
        # Releases 3.19 and 3.20 (IRCv3).
        self.name_once_box = self.check(  # release 4.26; every other letter is taken on this tab
            page,
            "Say a name only once when the same person sends several messages in a row (Alt+&Z)",
            settings.name_once,
        )
        self.bots_box = self.check(
            page,
            'Say "(bot)" after a b&ot\'s name, and show bots in the people list (IRCv3)',
            settings.mark_bots,
        )
        self.context_box = self.check(
            page,
            "Say which channel a private message is abo&ut, when the sender's program says (IRCv3)",
            settings.channel_context,
        )
        # Release 9.32: joins and leaves in every channel; Control+E still chooses for one.
        self.noise_label = wx.StaticText(
            page, label="Joins, leaves and nickname changes in every channel (Control+E for one) (&9)"
        )
        self.noise_choice = wx.Choice(
            page,
            choices=["All of them", "Only people who talked in the last 10 minutes", "None"],
            name="Joins, leaves and nickname changes in every channel",
        )
        self.noise_choice.SetSelection(NOISE_MODES.index(settings.noise_default))
        # Release 9.33: each kind hidden everywhere, whatever the channel shows.
        self.hidden_label = wx.StaticText(page, label="Always hide these, in every channel (&3)")
        self.hidden_list = wx.CheckListBox(
            page,
            choices=["Joins", "Leaves", "Quits", "Nickname changes"],
            name="Always hide these, in every channel",
        )
        for index, kind in enumerate(NOISE_KINDS):
            self.hidden_list.Check(index, kind in settings.noise_hidden)
        self.join_count_box = self.check(
            page, "Say how many people are in a channel when I &join it", settings.join_count
        )
        self.topic_on_move_box = self.check(
            page, "Say a channel's topic when I &move to it", settings.topic_on_move
        )
        self.spell_box = self.check(
            page, "Check spelling of what I type, Control+D in the window (&0)", settings.spell_check
        )
        self.star_box = self.check(  # release 3.76
            page,
            "Say /me actions without the star: * bob waves is spo&ken bob waves",
            settings.actions_without_star,
        )
        self.repeats_box = self.check(  # release 3.80
            page,
            "Say long runs of one letter shorter: loooool is said lool (e&xtra letters left out)",
            settings.short_repeats,
        )
        # Release 2.11: what speaks, a Windows voice's voice and speed, and braille.
        with_label = wx.StaticText(page, label="Speak wit&h")
        self.speak_with = wx.Choice(
            page, choices=[label for _, label, _ in speech.CHOICES], name="Speak with"
        )
        self.speak_with.SetSelection(
            speech.CHOICE_KEYS.index(settings.speak_with) if settings.speak_with in speech.CHOICE_KEYS else 0
        )
        self.speak_with.Bind(wx.EVT_CHOICE, lambda event: self.fill_voices())
        voice_label = wx.StaticText(page, label="&Voice, for a system voice")
        self.voice_choice = wx.Choice(page, name="Voice, for a system voice")
        self.saved_voice = settings.voice_name
        rate_label = wx.StaticText(
            page, label="Speed of a system voice, from 0 to 100 (50 is its own spee&d)"
        )
        self.rate_box = wx.SpinCtrl(
            page, min=0, max=100, initial=settings.voice_rate, name="Speed of a system voice"
        )
        self.test_voice_button = wx.Button(page, label="Try this voic&e")
        self.test_voice_button.Bind(wx.EVT_BUTTON, self.on_test_voice)
        self.braille_box = self.check(
            page,
            "Also show what is said on the &braille display, where the screen reader can",
            settings.braille,
        )
        self.formatting_box = self.check(
            page,
            "Say &formatting in messages, such as [bold: important], instead of leaving it out",
            settings.read_formatting,
        )
        self.fill_voices()
        self.lay_out(
            page,
            [
                speak_label,
                self.speak_choice,
                self.quiet_own_box,
                self.own_box,
                self.parts_box,
                typing_label,
                self.typing_choice,
                typing_name_label,
                self.typing_name_choice,
                words_label,
                self.words_box,
                say_as_label,
                self.say_as_box,
                with_label,
                self.speak_with,
                voice_label,
                self.voice_choice,
                rate_label,
                self.rate_box,
                self.test_voice_button,
                self.braille_box,
            ],
        )

        # ---- Window ----
        page = pages["Window"]
        windows_label, self.windows_choice = self.switch_choice(  # releases 9.8; 9.26
            page,
            "Separate windows or tabs (&buffers) for each server, channel and conversation",
            [
                ("No, everything in one window", dict(buffers=False, window_tabs=False)),
                ("Yes", dict(buffers=True, window_tabs=False)),
                ("Yes, as tabs", dict(window_tabs=True)),
            ],
        )
        self.hide_all_box = self.check(  # release 9.27
            page,
            "With separate windows or tabs, leave out &All messages, the window with every message",
            settings.hide_all_messages,
        )
        self.shown_only_box = self.check(
            page,
            "With separate windows or tabs, speak onl&y the one you are in, and mentions",
            settings.speak_shown_only,
        )
        self.people_box = self.check(
            page, "Show the people &in the channel you are in, beside the messages", settings.people_list
        )
        self.people_enter_box = self.check(
            page,
            "&Enter on a name in the people list talks privately with them, instead of typing the name",
            settings.people_enter_query,
        )
        self.people_notes_box = self.check(  # release 6.6
            page, "The people list says my note about someone after their name (&1)", settings.people_notes
        )
        self.ask_close_box = self.check(  # release 8.3
            page,
            "Ask before closing when something is not sent yet: typed words, a waiting message, a file (&2)",
            settings.ask_close,
        )
        self.start_where_left_box = self.check(  # release 8.5
            page,
            "When the program starts, go back to the channel or private chat I was in when I closed it (&3)",
            settings.start_where_left,
        )
        self.rejoin_all_box = self.check(  # release 9.17
            page,
            "When the program starts, join again every channel I was in when I closed it (&8)",
            settings.rejoin_all,
        )
        self.actions_flat_box = self.check(  # release 9.25
            page,
            "Show Control+K's actions as one long list, not in sections (&0)"
            + (" (on Linux they always are)" if sys.platform == "linux" else ""),
            settings.actions_flat,
        )
        colours_label = wx.StaticText(page, label="Colours of the text (&9)")  # release 9.24
        self.colours_choice = wx.Choice(
            page, choices=[fonts.colour_label(name) for name in TEXT_COLOURS], name="Colours of the text"
        )
        self.colours_choice.SetSelection(TEXT_COLOURS.index(settings.text_colours))
        self.help_window_box = self.check(  # release 9.6
            page,
            "F1 and /help open the help in a window, to read line by line and search (&4)",
            settings.help_window,
        )
        self.no_line_count_box = self.check(  # release 9.10
            page,
            "Moving to a window says its name without how many lines it has (&7)",
            settings.no_line_count,
        )
        self.title_place_box = self.check(  # release 9.10
            page, "The title bar also says your channel and server (&6)", settings.title_place
        )
        self.bouncers_box = self.check(
            page,
            "Bo&uncers (ZNC, soju): play back saved messages quietly, and offer soju's networks",
            settings.bouncers,
        )
        self.op_menu_box = self.check(
            page,
            "In the people list's menu, show operator choices only where you are an &operator",
            settings.op_menu_when_op,
        )
        self.label_box = self.check(
            page, "Always show the &channel name on every message", settings.always_label
        )
        self.times_box = self.check(page, "Show the &time on each message", settings.show_times)
        self.history_box = self.check(
            page,
            "When joining a channel, &fetch its recent messages from servers that keep history (IRCv3)",
            settings.chat_history,
        )
        self.echo_box = self.check(
            page, "Show your messages as the server sends them back (ec&ho, IRCv3)", settings.echo_messages
        )
        self.paste_box = self.check(
            page,
            "As&k before sending several pasted lines (otherwise only the first is pasted)",
            settings.ask_paste,
        )
        self.multiline_box = self.check(
            page,
            "Send long and pasted messages as one &message, on servers that offer it (multiline, IRCv3)",
            settings.multiline,
        )
        self.replies_box = self.check(
            page,
            "Show which message a message replies to, and let me reply to one (F2, IRCv3, &2)",
            settings.replies,
        )
        self.reactions_box = self.check(
            page,
            "Show re&actions to messages, and let me react to one (Shift+F2, IRCv3)",
            settings.reactions,
        )
        self.redaction_box = self.check(
            page,
            "Let me &delete my messages, and say when someone deletes one (Control+Shift+Delete, IRCv3)",
            settings.redaction,
        )
        self.server_notes_box = self.check(
            page,
            "&Say the server's warnings and notes (IRCv3 FAIL, WARN and NOTE)",
            settings.server_notes,
        )
        self.renames_box = self.check(
            page,
            "Fo&llow a channel when the server renames it (IRCv3)",
            settings.channel_renames,
        )
        # Releases 3.15, 3.16 and 3.18 (IRCv3).
        self.registration_box = self.check(
            page,
            "Re&gister nicknames the server's own way, when it has one, instead of through NickServ (IRCv3)",
            settings.account_registration,
        )
        self.real_names_box = self.check(
            page,
            "Let me change my real &name with /setname, and say when others change theirs (IRCv3)",
            settings.real_names,
        )
        self.profiles_box = self.check(
            page,
            "Show people's &profiles, such as pronouns and status, with Control+F12 (IRCv3)",
            settings.profiles,
        )
        self.whois_window_box = self.check(
            page,
            "Answer /&whois and Control+Shift+W in the who-is window, as Control+I does",
            settings.whois_window,
        )
        self.keep_reminders_box = self.check(
            page,
            "Keep reminders, messages for later and /tell messages sa&ved when the program closes",
            settings.keep_reminders,
        )
        self.keep_drafts_box = self.check(
            page,
            "Keep half-typed te&xt for each channel, and bring it back when you return",
            settings.keep_drafts,
        )
        self.lay_out(
            page,
            [
                windows_label,
                self.windows_choice,
                self.hide_all_box,
                self.shown_only_box,
                self.no_line_count_box,
                self.title_place_box,
                self.people_box,
                self.people_enter_box,
                self.people_notes_box,
                self.op_menu_box,
                colours_label,
                self.colours_choice,
                self.actions_flat_box,
                self.help_window_box,
                self.label_box,
                self.times_box,
                self.history_box,
                self.whois_window_box,
                self.paste_box,
            ],
        )

        # ---- Keys: reviewing and repeating messages ----
        page = pages["Reading keys"]
        self.review_box = self.check(
            page,
            "Command+Option+Shift+Up and Down &read everything printed, from every channel"
            if sys.platform == "darwin"
            else "Everything printed: Control+Up and Down &read every line, from every channel",
            settings.review_buffer,
        )
        buffer_keys_label, self.buffer_keys_choice = self.switch_choice(  # release 9.49.1
            page, "&Keys that read the reading buffer you are in", list(READING_KEYS.values())
        )
        self.buffer_keys_choice.Bind(wx.EVT_CHOICE, self.on_buffer_keys)
        self.own_in_buffers_box = self.check(  # release 9.49
            page, "Show &my own messages in the Chat and Private messages buffers", settings.own_in_buffers
        )
        self.answer_there_box = self.check(  # release 4.41
            page, "Alt+Shift+&Y answers in the message's own channel", settings.answer_there
        )
        self.list_follows_box = self.check(  # release 4.42
            page, "The message list &follows the reading keys", settings.list_follows
        )
        self.say_arrived_box = self.check(  # release 4.43
            page, "Say how many messages came &while I was reading back", settings.say_arrived
        )
        self.bot_buffer_box = self.check(  # release 9.48.1
            page,
            "Keep bots, services and notices out of the message list, only in their reading buffers (&V)",
            settings.bot_buffer,
        )
        self.bot_quiet_box = self.check(
            page,
            "Do not speak bots, services and notices as they arrive; mentions still are (&U)",
            settings.bot_quiet,
        )
        bot_names_label = wx.StaticText(
            page, label="People and channels that cou&nt as bots, separated by spaces, such as #idlerpg"
        )
        self.bot_names_box = wx.TextCtrl(
            page, value=" ".join(settings.bot_names), name="People and channels that count as bots"
        )
        self.say_ago_box = self.check(  # release 4.51
            page, "The reading keys say how long a&go each message came", settings.say_ago
        )
        self.skip_short_box = self.check(  # release 4.56
            page, "The reading keys skip very sh&ort messages, such as ok and lol", settings.skip_short
        )
        self.quiet_reading_box = self.check(  # release 4.64
            page,
            "&Do not speak new messages while I am reading back; mentions still are",
            settings.quiet_reading,
        )
        self.jump_first_box = self.check(  # release 4.66
            page,
            "Control+&J goes to the first unread message, to read on at my own pace",
            settings.jump_first_unread,
        )
        self.say_number_box = self.check(  # release 4.68
            page, "The reading keys say e&xactly where each message is, such as 12 of 40", settings.say_number
        )
        self.skip_hushed_box = self.check(  # release 4.69
            page, "The reading keys skip people I hushed with /hush (&q)", settings.skip_hushed
        )
        self.say_gap_box = self.check(  # release 4.80
            page, "The reading keys say a quiet of 10 minutes or more before a message (&3)", settings.say_gap
        )
        number_keys = "Command+1 to 0" if sys.platform == "darwin" else "Control+1 to 0"
        self.repeat_copies_box = self.check(  # release 9.49
            page,
            f"{number_keys}: twice quickly copies the message, three times puts it in the typing &box",
            settings.repeat_copies,
        )
        self.windows_choice.Bind(wx.EVT_CHOICE, self.on_buffers_toggle)
        self.people_box.Bind(wx.EVT_CHECKBOX, self.on_people_toggle)
        self.typed_history_box = self.check(
            page,
            "Up and Down in the typing box bring back only what I &typed in the channel I am in",
            settings.history_per_place,
        )
        self.keep_typed_box = self.check(  # release 8.7
            page,
            "Remember what I typed after the program closes, for Up and Down (&0)",
            settings.keep_typed,
        )
        self.tab_commands_box = self.check(  # release 3.77
            page, "Tab finishes &commands as well as names, such as /jo to /join", settings.tab_commands
        )
        self.tab_channels_box = self.check(  # release 4.45
            page, "Tab finishes channel &names too, such as #py to #python", settings.tab_channels
        )
        self.tab_words_box = self.check(  # release 6.0
            page,
            "Tab finishes long words people used in the channel, such as kubern to kubernetes (&7)",
            settings.tab_words,
        )
        self.escape_clears_box = self.check(  # release 4.46
            page, "&Escape empties the typing box; Up brings it back", settings.escape_clears
        )
        self.warn_not_here_box = self.check(  # release 4.47
            page,
            "Warn when I &address someone who is not in the channel, as in bob: hi",
            settings.warn_not_here,
        )
        self.suggest_commands_box = self.check(  # release 4.48
            page,
            "Suggest the closest command when I &mistype one, such as /jion",
            settings.suggest_commands,
        )
        self.forgot_slash_box = self.check(  # release 4.49
            page,
            "Ask before sending a message that looks like a command without its &slash, such as join #python",
            settings.forgot_slash,
        )
        self.refused_back_box = self.check(  # release 4.59
            page, "Put a message a channel ref&uses back in the typing box", settings.refused_back
        )
        self.ask_split_box = self.check(  # release 4.60
            page, "Ask before sending a message that goes in se&veral parts", settings.ask_split
        )
        self.shift_enter_box = self.check(  # release 4.67
            page, "Shift+Enter sends what I typed as an act&ion, as /me does", settings.shift_enter_action
        )
        self.ask_big_box = self.check(  # release 4.71
            page, "Ask before sending in a channel of more than 500 people (si&ze)", settings.ask_big
        )
        self.ask_repeat_box = self.check(  # release 4.74
            page, "Ask before sending the same message twice in a row (&2)", settings.ask_repeat
        )
        self.ctrl_backspace_box = self.check(  # release 4.81
            page,
            "Option+Delete speaks the word it deletes (&4)"
            if sys.platform == "darwin"
            else "Control+Backspace deletes the word before the cursor (&4)",
            settings.ctrl_backspace,
        )
        self.enter_reads_box = self.check(  # release 4.89
            page, "Enter in an empty typing box reads the next message (&5)", settings.enter_reads
        )
        self.emoji_codes_box = self.check(  # release 7.3
            page,
            "Turn :smile: and other emoji codes into emoji in messages I send (&8)",
            settings.emoji_codes,
        )
        self.capital_start_box = self.check(  # release 8.2
            page, "Start the messages I send with a capital letter (&1)", settings.capital_start
        )
        self.wait_to_send_box = self.check(  # release 8.0
            page,
            "Wait before sending a message (3 seconds, or /sendwait), so Escape can take it back (&9)",
            settings.wait_to_send,
        )
        self.skip_hidden_box = self.check(  # release 4.92
            page, "The reading keys skip messages /hidewords hides (&6)", settings.skip_hidden
        )
        self.lay_out(
            page,
            [
                self.review_box,
                self.answer_there_box,
                self.list_follows_box,
                self.say_arrived_box,
                self.say_ago_box,
                self.skip_short_box,
                self.quiet_reading_box,
                self.jump_first_box,
                self.say_number_box,
                self.skip_hushed_box,
                self.say_gap_box,
                self.skip_hidden_box,
                self.enter_reads_box,
            ],
        )
        self.lay_out(
            pages["Buffers"],
            self.moved(
                pages["Buffers"],
                [
                    buffer_keys_label,
                    self.buffer_keys_choice,
                    self.own_in_buffers_box,
                    self.bot_buffer_box,
                    self.bot_quiet_box,
                    bot_names_label,
                    self.bot_names_box,
                    self.repeat_copies_box,
                ],
            ),
        )
        self.lay_out(
            pages["Typing"],
            self.moved(
                pages["Typing"],
                [
                    self.typed_history_box,
                    self.tab_commands_box,
                    self.tab_channels_box,
                    self.tab_words_box,
                    self.escape_clears_box,
                    self.warn_not_here_box,
                    self.suggest_commands_box,
                    self.forgot_slash_box,
                    self.refused_back_box,
                    self.ask_split_box,
                    self.shift_enter_box,
                    self.ask_big_box,
                    self.ask_repeat_box,
                    self.ctrl_backspace_box,
                    self.emoji_codes_box,
                    self.wait_to_send_box,
                    self.capital_start_box,
                    self.spell_box,
                ],
            ),
        )
        # The rest of the split tabs (release 9.26), each from boxes made above.
        self.lay_out(
            pages["Speech details"],
            self.moved(
                pages["Speech details"],
                [
                    self.channel_wakes_box,
                    self.move_counts_box,
                    self.place_once_box,
                    self.join_count_box,
                    self.noise_label,
                    self.noise_choice,
                    self.hidden_label,
                    self.hidden_list,
                    self.topic_on_move_box,
                    self.note_on_join_box,
                    self.name_once_box,
                    self.emoji_names_box,
                    self.calm_capitals_box,
                    self.star_box,
                    self.repeats_box,
                    self.short_links_box,
                    self.formatting_box,
                ],
            ),
        )
        self.lay_out(
            pages["Starting and closing"],
            self.moved(
                pages["Starting and closing"],
                [
                    self.ask_close_box,
                    self.start_where_left_box,
                    self.rejoin_all_box,
                    self.keep_reminders_box,
                    self.keep_drafts_box,
                    self.keep_typed_box,
                    self.bouncers_box,
                ],
            ),
        )
        self.lay_out(
            pages["IRCv3 features"],
            self.moved(
                pages["IRCv3 features"],
                [
                    self.echo_box,
                    self.hear_typing_box,
                    self.reply_mentions_box,
                    self.account_notices_box,
                    self.invite_notices_box,
                    self.bots_box,
                    self.context_box,
                    self.multiline_box,
                    self.replies_box,
                    self.reactions_box,
                    self.redaction_box,
                    self.server_notes_box,
                    self.renames_box,
                    self.registration_box,
                    self.real_names_box,
                    self.profiles_box,
                ],
            ),
        )

        # ---- Sounds: the sound pack, and the sounds for people joining and leaving (sound_choices.py) ----
        page = pages["Sounds"]
        self.sounds_box = self.check(
            page, "Play s&ounds for messages, mentions, private messages and joins", settings.sounds
        )
        self.sound_words_box = self.check(  # release 9.23
            page,
            "Sho&w each sound as words in a status bar at the bottom of the window",
            settings.sound_words,
        )
        packs = sounds.pack_names()
        self.pack_values = with_missing(["", *packs], settings.sound_pack)
        pack_label = wx.StaticText(page, label="Sound pa&ck")
        self.pack_choice = wx.Choice(page, choices=[shown(v) for v in self.pack_values], name="Sound pack")
        self.pack_choice.SetSelection(index_of(self.pack_values, settings.sound_pack))
        self.pack_own_box = self.check(  # release 9.29
            page,
            "&Tell me which sounds keep their own choice when I change the sound pack",
            settings.pack_own_sounds,
        )
        # Release 1.11: the pack's volume, and every event in a list that plays each
        # sound as you move to it, so a pack can be heard before you choose it.
        self.volumes = settings.pack_volumes
        volume_label = wx.StaticText(page, label=f"Pack &volume, in percent ({MIN_VOLUME} to {MAX_VOLUME})")
        self.volume_box = wx.SpinCtrl(
            page,
            min=MIN_VOLUME,
            max=MAX_VOLUME,
            initial=volume_of(self.volumes, settings.sound_pack),
            name="Pack volume, in percent",
        )
        self.chosen_sounds = settings.event_sounds
        self.play_values = ["", STANDARD, *packs, OFF]
        events_label = wx.StaticText(page, label="&Events: each plays its sound as you move to it")
        self.event_list = wx.ListBox(
            page,
            choices=[self.event_line(e) for e in EVENTS],
            name="Events",
            size=self.FromDIP(wx.Size(420, 200)),
        )
        self.event_list.SetSelection(0)
        play_label = wx.StaticText(page, label="&Plays")
        self.play_choice = wx.Choice(page, name="Plays")
        self.show_play_choice()
        self.pack_choice.Bind(wx.EVT_CHOICE, self.on_pack_chosen)
        self.volume_box.Bind(wx.EVT_SPINCTRL, self.on_volume)
        self.event_list.Bind(wx.EVT_LISTBOX, self.on_event_moved)
        self.play_choice.Bind(wx.EVT_CHOICE, self.on_play_chosen)
        self.standard_sounds: dict[str, Path] | None = None  # made the first time one is played
        self.lay_out(
            page,
            [
                self.sounds_box,
                self.sound_words_box,
                pack_label,
                self.pack_choice,
                self.pack_own_box,
                volume_label,
                self.volume_box,
                events_label,
                self.event_list,
                play_label,
                self.play_choice,
            ],
        )

        # ---- Notifications: when the program is not in front (alerts.py), each off at first ----
        page = pages["Notifications"]
        toasts_label, self.toasts_choice = self.switch_choice(  # release 9.26
            page,
            "&Desktop notifications for mentions and private messages, when the program is not in front",
            [
                ("None", dict(toasts=False)),
                ("Who and where", dict(toasts=True, toast_message=False)),
                ("Who, where and the message", dict(toasts=True, toast_message=True)),
            ],
        )
        self.flash_box = self.check(
            page,
            "&Bounce the Dock icon for mentions and private messages when the program is not in front"
            if sys.platform == "darwin"
            else "&Flash the taskbar button for mentions and private messages in the background",
            settings.flash_taskbar,
        )
        self.tray_box = self.check(
            page,
            "&Keep running in the Dock when the window is closed (Command+Q quits)"
            if sys.platform == "darwin"
            else "&Keep running in the system tray when the window is closed (/quit really closes)",
            settings.tray,
        )
        self.song_changes_box = self.check(  # release 4.1
            page,
            "Tell me when the song &playing changes (nothing is sent)",
            settings.song_changes,
        )
        self.hourly_time_box = self.check(  # release 4.18
            page,
            "Say the &time every hour, on the hour (not in quiet hours or quiet mode)",
            settings.hourly_time,
        )
        self.notes_stay_back_box = self.check(  # release 9.15
            page,
            "Choosing a notification goes to its conversation but does &not bring the program in front",
            settings.notes_stay_back,
        )
        self.cursor_to_typing_box = self.check(  # release 9.15
            page,
            "Put the cursor in the t&yping box when I come back to the program or switch windows by key",
            settings.cursor_to_typing,
        )
        self.toasts_choice.Bind(wx.EVT_CHOICE, self.on_toasts_toggle)
        alerts = [toasts_label, self.toasts_choice, self.notes_stay_back_box]
        alerts += [self.flash_box, self.tray_box]
        later = [self.hourly_time_box, self.cursor_to_typing_box]
        media = [self.song_changes_box]
        self.fastplay_window_box = None
        if sys.platform == "win32":
            self.fastplay_window_box = self.check(
                page, "Read the FastPlay &window for playback reporting", settings.fastplay_window
            )
            media.append(self.fastplay_window_box)
        self.lay_out(page, [*alerts, *later, *media])

        # ---- Friends: who you hear come and go (/notify, notify.py) ----
        page = pages["Friends"]
        self.notify_speak_box = self.check(
            page, "&Tell me when friends come online and go offline", settings.notify_speak
        )
        self.notify_first_box = self.check(
            page, "Say who on the list is &online when I connect", settings.notify_first
        )
        friend_server_label = wx.StaticText(page, label="&Server")
        self.friend_server = wx.Choice(page, name="Server")
        friends_label = wx.StaticText(page, label="&Friends on this server")
        self.friend_list = wx.ListBox(
            page, name="Friends on this server", size=self.FromDIP(wx.Size(-1, 110))
        )
        friend_name_label = wx.StaticText(page, label="&Name to add, then Enter")
        self.friend_name = wx.TextCtrl(page, style=wx.TE_PROCESS_ENTER, name="Name to add")
        self.friend_add_button = wx.Button(page, label="&Add")
        self.friend_remove_button = wx.Button(page, label="&Remove")
        self.friend_server.Bind(wx.EVT_CHOICE, lambda event: self.refresh_friends())
        self.friend_list.Bind(wx.EVT_LISTBOX, lambda event: self.on_friend_select())
        self.friend_list.Bind(wx.EVT_KEY_DOWN, self.on_friend_key)
        self.friend_name.Bind(wx.EVT_TEXT_ENTER, self.on_friend_add)
        self.friend_add_button.Bind(wx.EVT_BUTTON, self.on_friend_add)
        self.friend_remove_button.Bind(wx.EVT_BUTTON, self.on_friend_remove)
        friend_buttons = wx.BoxSizer(wx.HORIZONTAL)
        friend_buttons.Add(self.friend_add_button, 0, wx.RIGHT, 8)
        friend_buttons.Add(self.friend_remove_button, 0)
        self.lay_out(
            page,
            [
                self.notify_speak_box,
                self.notify_first_box,
                friend_server_label,
                self.friend_server,
                friends_label,
                self.friend_list,
                friend_name_label,
                self.friend_name,
                friend_buttons,
            ],
        )

        # ---- Away: going away by yourself (auto_away.py) ----
        page = pages["Away"]
        minutes_label = wx.StaticText(
            page,
            label=(
                "Mark me &away after this many minutes without using the computer (0 for never; "
                "on Linux, GNOME or an X11 desktop)"
                if sys.platform == "linux"  # release 9.53: KDE on Wayland does not say
                else "Mark me &away after this many minutes without using the computer (0 for never)"
            ),
        )
        self.away_minutes_box = wx.SpinCtrl(
            page,
            min=0,
            max=MAX_AWAY_MINUTES,
            initial=settings.away_minutes,
            name="Mark me away after this many minutes without using the computer",
        )
        message_label = wx.StaticText(page, label="Away &message (blank for: Away from the computer)")
        self.away_message_box = wx.TextCtrl(page, value=settings.away_message, name="Away message")
        self.away_on_lock_box = self.check(  # release 8.4
            page,
            "Mark me away when I &lock the computer, and back when I unlock it",
            settings.away_on_lock,
        )
        self.missed_box = self.check(
            page,
            "When I am marked &back, say how many mentions and private messages I missed",
            settings.missed_summary,
        )
        self.away_reply_box = self.check(
            page,
            "While I am away, answer each private message once with my away message (&reply)",
            settings.away_reply,
        )
        self.back_on_talk_box = self.check(  # release 4.61
            page, "Mark me back when I &talk in a channel after /away", settings.back_on_talk
        )
        away_label, self.away_choice = self.switch_choice(  # releases 4.90 and 9.18; 9.26
            page,
            "Tell my channels when I go away or come back with /away (a&nnounce)",
            [
                ("No", dict(away_announce=False)),
                ("Yes, in every channel", dict(away_announce=True, away_here_only=False)),
                (
                    "Yes, only in the channel I am in and the channels below",
                    dict(away_announce=True, away_here_only=True),
                ),
            ],
        )
        away_also_label = wx.StaticText(  # release 9.18
            page, label="Also announce it in th&ese channels, with the choice above, separated by spaces"
        )
        self.away_also_box = wx.TextCtrl(
            page, value=" ".join(settings.away_also), name="Also announce it in these channels"
        )
        away_skip_label = wx.StaticText(  # release 9.16
            page, label="Never announce it in these &channels, separated by spaces, such as #idlerpg"
        )
        self.away_skip_box = wx.TextCtrl(
            page, value=" ".join(settings.away_skip), name="Never announce it in these channels"
        )
        away_said_label = wx.StaticText(
            page, label="What they see when I go a&way, after my name ({reason} is my reason)"
        )
        self.away_said_box = wx.TextCtrl(
            page, value=settings.away_said or AWAY_SAID, name="What they see when I go away"
        )
        self.back_stats_box = self.check(  # release 4.91
            page,
            "When I come back, also say why and &how long I was away",
            settings.back_stats,
        )
        back_said_label = wx.StaticText(
            page, label="What they see when I come bac&k, after my name ({reason} and {time} can be used)"
        )
        self.back_said_box = wx.TextCtrl(
            page,
            value=settings.back_said or (BACK_STATS_SAID if settings.back_stats else BACK_SAID),
            name="What they see when I come back",
        )
        self.lay_out(
            page,
            [
                minutes_label,
                self.away_minutes_box,
                message_label,
                self.away_message_box,
                self.away_on_lock_box,
                self.missed_box,
                self.away_reply_box,
                self.back_on_talk_box,
                away_label,
                self.away_choice,
                away_also_label,
                self.away_also_box,
                away_skip_label,
                self.away_skip_box,
                away_said_label,
                self.away_said_box,
                self.back_stats_box,
                back_said_label,
                self.back_said_box,
            ],
        )

        # ---- Scripts ----
        page = pages["Scripts"]
        self.scripts_box = self.check(
            page, "Enable mIRC-style e&xtension scripts (.mrc files)", settings.scripts
        )
        self.raw_box = self.check(
            page,
            "Scripts must ask before sending lines straight to t&he server (/raw)",
            settings.scripts_ask_raw,
        )
        self.lay_out(page, [self.scripts_box, self.raw_box])

        # ---- Privacy: what other people and servers learn about you ----
        page = pages["Privacy"]
        self.ctcp_box = self.check(
            page,
            "&Tell people who ask which client you use, and your time (CTCP replies)",
            settings.ctcp_replies,
        )
        self.claude_usage_box = self.check(  # release 9.44.1
            page,
            "Tell people who type !usage how much of my Claude allowance is &used (plain-usage mod)",
            settings.claude_usage,
        )
        self.plain_link_box = self.check(  # release 9.45.1
            page,
            "Tell people who type !&plainusage where to get the plain-usage mod",
            settings.plain_usage_link,
        )
        self.logs_box = self.check(
            page, "&Keep chat logs: a file for each channel and conversation each day", settings.chat_logs
        )
        self.share_typing_box = self.check(
            page, "&Let people see when you are typing to them (IRCv3)", settings.share_typing
        )
        self.read_markers_box = self.check(
            page,
            "Share where you have &read up to with your other devices (read markers, IRCv3)",
            settings.read_markers,
        )
        self.link_titles_box = self.check(
            page,
            "Say the title of &web pages people link to (this asks each site for the page)",
            settings.link_titles,
        )
        # Release 9.52: Linux only, as Windows and macOS always lock them.
        self.keyring_box: wx.CheckBox | None = None
        if sys.platform == "linux":
            self.keyring_box = self.check(
                page,
                "&Save server passwords, locked with a key kept in the desktop's keyring "
                "(GNOME Keyring or KDE Wallet). Off, they are not saved",
                settings.linux_keyring,
            )
            self.keyring_box.Bind(wx.EVT_CHECKBOX, self.on_keyring_toggle)
        self.lock_more_box = self.check(
            page,
            "L&ock each server's commands sent after connecting, and channel passwords, "
            "like its password (a backup then leaves them out)"
            # Release 9.52: on Linux only the keyring locks them.
            + (" (on Linux, only with the keyring box above ticked)" if sys.platform == "linux" else ""),
            settings.lock_more,
        )
        # Only offered where there is somewhere to ask (app_info.UPDATE_ADDRESS).
        self.updates_box: wx.CheckBox | None = None
        self.offer_download_box: wx.CheckBox | None = None
        self.development_box: wx.CheckBox | None = None
        privacy = [self.ctcp_box, self.share_typing_box, self.read_markers_box, self.logs_box]
        privacy.append(self.claude_usage_box)
        privacy.append(self.plain_link_box)
        privacy.append(self.link_titles_box)  # shown in the order Tab reaches them (release 9.52)
        if self.keyring_box:
            privacy.append(self.keyring_box)
        privacy.append(self.lock_more_box)
        if app_info.UPDATE_ADDRESS:
            self.updates_box = self.check(
                page, "Tell me when a &new version is out (asks once a day)", settings.check_updates
            )
            privacy.append(self.updates_box)
            self.offer_download_box = self.check(
                page,
                "When /update finds a new version, offer to &download and install it",
                settings.offer_download,
            )
            privacy.append(self.offer_download_box)
            self.development_box = self.check(  # release 9.40
                page,
                "Look for de&velopment versions too (newer, but less tested)",
                settings.development_updates,
            )
            privacy.append(self.development_box)
        self.lay_out(page, privacy)

        # ---- DCC: file transfers and direct chats (dcc.py, dcc_choices.py) ----
        page = pages["DCC"]
        self.dcc_box = self.check(
            page,
            "&Allow file transfers and direct chats with people (DCC). They see your computer's address",
            settings.dcc,
        )
        downloads = Path("Downloads", "SimpleIRC")  # with this system's own slash (release 9.49.2)
        folder_label = wx.StaticText(page, label=f"&Folder for files you receive (blank for {downloads})")
        self.folder_box = wx.TextCtrl(page, value=settings.dcc_folder, name="Folder for files you receive")
        self.folder_button = wx.Button(page, label="&Browse for a folder...")
        self.folder_button.Bind(wx.EVT_BUTTON, self.on_browse_folder)
        ports_label = wx.StaticText(
            page,
            label="&Ports people connect to when you send, such as 5000-5010 (blank for any)",
        )
        self.ports_box = wx.TextCtrl(page, value=settings.dcc_ports, name="Ports people connect to")
        address_label = wx.StaticText(
            page, label="Your &internet address to give people (blank to work it out)"
        )
        self.address_box = wx.TextCtrl(page, value=settings.dcc_address, name="Your internet address")
        self.dcc_box.Bind(wx.EVT_CHECKBOX, self.on_dcc_toggle)
        self.lay_out(
            page,
            [
                self.dcc_box,
                folder_label,
                self.folder_box,
                self.folder_button,
                ports_label,
                self.ports_box,
                address_label,
                self.address_box,
            ],
        )

        for name in TABS:
            self.notebook.AddPage(pages[name], name)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(self.notebook, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(self.CreateStdDialogButtonSizer(wx.OK | wx.CANCEL), 0, wx.EXPAND | wx.ALL, 10)
        self.SetSizerAndFit(sizer)
        fit_small_screen(self)  # release 9.58
        if sys.platform == "darwin":
            from simple_irc.ui.mac_accessibility import label_named_fields

            label_named_fields(self)

        self.on_buffers_toggle(None)
        self.on_people_toggle(None)
        self.on_dcc_toggle(None)
        self.on_toasts_toggle(None)
        self.Bind(wx.EVT_BUTTON, self.on_ok, id=wx.ID_OK)
        self.refresh_servers(0 if self.servers else None)
        self.server_list.SetFocus()

    def show_tab(self, name: str) -> None:
        """Open on one tab, on its first box (release 9.49.1)."""
        self.notebook.SetSelection(TABS.index(name))
        page = self.notebook.GetCurrentPage()
        first = next((child for child in page.GetChildren() if child.AcceptsFocus()), None)
        if first is not None:
            first.SetFocus()

    def switch_choice(
        self, page: wx.Window, label: str, options: list[tuple[str, dict[str, bool]]]
    ) -> tuple[wx.StaticText, wx.Choice]:
        """Release 9.26: one choice box in place of two linked checkboxes, saving the same
        switches. Each option is what it reads as, and the switches it sets; a switch it
        leaves out stays as it was. The box starts on the first option that fits."""
        text = wx.StaticText(page, label=label)
        name = label.split(" (")[0].replace("&", "")
        choice = wx.Choice(page, choices=[shown for shown, _ in options], name=name)
        start = next(
            (
                index
                for index, (_, sets) in enumerate(options)
                if all(getattr(self.original, field) == value for field, value in sets.items())
            ),
            0,
        )
        choice.SetSelection(start)
        self.switch_choices.append((choice, [sets for _, sets in options], start))
        return text, choice

    def on_buffer_keys(self, event: wx.CommandEvent) -> None:
        """Release 9.49.4: choosing only some keys also unticks Everything printed, which is
        Control+Up and Down; going back to where the box started puts it back."""
        event.Skip()
        word = list(READING_KEYS)[self.buffer_keys_choice.GetSelection()]
        start = next(start for choice, _, start in self.switch_choices if choice is self.buffer_keys_choice)
        was = self.original.review_buffer
        back = self.buffer_keys_choice.GetSelection() == start
        self.review_box.SetValue(was if back else everything_printed(word, was))

    def switch_values(self) -> dict[str, bool]:
        """The switches the choice boxes set. One left where it started keeps the
        switches exactly as they were."""
        values: dict[str, bool] = {}
        for choice, options, start in self.switch_choices:
            if choice.GetSelection() != start:
                values.update(options[choice.GetSelection()])
        return values

    @staticmethod
    def moved(page: wx.Window, items: list) -> list:
        """Release 9.26: put boxes made on one tab on another, in this order."""
        for item in items:
            item.Reparent(page)
        return items

    @staticmethod
    def check(page: wx.Window, label: str, value: bool) -> wx.CheckBox:
        box = wx.CheckBox(page, label=label)
        box.SetValue(value)
        return box

    @staticmethod
    def lay_out(page: wx.Window, items: list) -> None:
        """One tab's boxes, one under another. A label sits close above its box."""
        sizer = wx.BoxSizer(wx.VERTICAL)
        for item in items:
            label = isinstance(item, wx.StaticText)
            grow = wx.EXPAND if isinstance(item, (wx.ListBox, wx.TextCtrl)) else 0
            sizer.Add(
                item, 0, grow | wx.LEFT | wx.RIGHT | wx.TOP | (0 if label else wx.BOTTOM), 10 if label else 8
            )
        page.SetSizer(sizer)

    def on_buffers_toggle(self, event: wx.CommandEvent | None) -> None:
        # Hearing only the window you are in, and tabs, need separate windows.
        on = self.windows_choice.GetSelection() > 0  # tabs are those windows too
        self.shown_only_box.Enable(on)
        self.hide_all_box.Enable(on)
        self.no_line_count_box.Enable(on)

    def on_people_toggle(self, event: wx.CommandEvent | None) -> None:
        # What Enter does in the people list only matters with the list on.
        self.people_enter_box.Enable(self.people_box.GetValue())
        self.op_menu_box.Enable(self.people_box.GetValue())
        self.people_notes_box.Enable(self.people_box.GetValue())

    def on_toasts_toggle(self, event: wx.CommandEvent | None) -> None:
        # Showing the message only matters with notifications on.
        self.notes_stay_back_box.Enable(self.toasts_choice.GetSelection() > 0)

    def on_dcc_toggle(self, event: wx.CommandEvent | None) -> None:
        # The folder, ports and address only matter with DCC on.
        on = self.dcc_box.GetValue()
        for control in (self.folder_box, self.folder_button, self.ports_box, self.address_box):
            control.Enable(on)

    def on_keyring_toggle(self, event: wx.CommandEvent | None) -> None:
        """Ticking it tries the keyring at once, so you know now if it cannot be used."""
        if not self.keyring_box or not self.keyring_box.GetValue():
            return
        from simple_irc.settings import linux_keyring

        linux_keyring.forget()
        with wx.BusyCursor():
            found = linux_keyring.key(create=True)
        if found is None:
            self.keyring_box.SetValue(False)
            wx.MessageBox(
                "The desktop's keyring could not be used, so passwords still will not be saved. "
                "It needs GNOME Keyring, KDE Wallet or another keyring running, and libsecret installed.",
                "Keyring",
                wx.OK | wx.ICON_WARNING,
                self,
            )

    def on_browse_folder(self, event: wx.CommandEvent) -> None:
        with wx.DirDialog(
            self, "Choose the folder for files you receive", self.folder_box.GetValue()
        ) as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                self.folder_box.SetValue(dialog.GetPath())
        self.folder_box.SetFocus()

    def problem(self) -> tuple[str, wx.TextCtrl | None]:
        """What is wrong with what was typed, and the box it is in; ("", None) if nothing.
        With DCC off its boxes cannot be reached, so anything wrong there is just not kept."""
        if not self.dcc_box.GetValue():
            return "", None
        for text, check in (
            (self.folder_box, folder_problem),
            (self.ports_box, ports_problem),
            (self.address_box, address_problem),
        ):
            problem = check(text.GetValue())
            if problem:
                return problem, text
        return "", None

    def on_ok(self, event: wx.CommandEvent) -> None:
        """Check the boxes before closing. If something is wrong, say so and stay open there."""
        problem, box = self.problem()
        if box is not None:
            self.notebook.SetSelection(TABS.index("DCC"))
            wx.MessageBox(problem, "Check your settings", wx.OK | wx.ICON_WARNING, self)
            box.SetFocus()
            return
        event.Skip()  # everything is fine, so let the dialog close

    def refresh_servers(self, select: int | None = None) -> None:
        self.server_list.Set([describe(p) for p in self.servers])
        if select is not None and self.servers:
            self.server_list.SetSelection(min(select, len(self.servers) - 1))
        self.on_select(None)
        self.refresh_friend_servers()

    # ---- the friends list (Friends tab) -----------------------------------

    def friend_server_id(self) -> str | None:
        index = self.friend_server.GetSelection()
        return self.servers[index].id if 0 <= index < len(self.servers) else None

    def refresh_friend_servers(self) -> None:
        """The servers to choose from follow the Servers tab, keeping the one chosen."""
        chosen = self.friend_server_id()
        self.friend_server.Set([p.name for p in self.servers])
        ids = [p.id for p in self.servers]
        if self.servers:
            self.friend_server.SetSelection(ids.index(chosen) if chosen in ids else 0)
        self.refresh_friends()

    def friend_names(self) -> list[str]:
        server = self.friend_server_id()
        return [nick for where, nick in self.friends if where == server]

    def refresh_friends(self, select: int | None = None) -> None:
        names = self.friend_names()
        self.friend_list.Set(names or ["Nobody yet"])
        if names:
            self.friend_list.SetSelection(min(select or 0, len(names) - 1))
        has_server = self.friend_server_id() is not None
        for control in (self.friend_server, self.friend_list, self.friend_name, self.friend_add_button):
            control.Enable(has_server)
        self.on_friend_select()

    def on_friend_select(self) -> None:
        self.friend_remove_button.Enable(bool(self.friend_names()) and self.friend_list.GetSelection() >= 0)

    def on_friend_key(self, event: wx.KeyEvent) -> None:
        if event.GetKeyCode() in (wx.WXK_DELETE, wx.WXK_NUMPAD_DELETE):
            self.on_friend_remove(None)
        else:
            event.Skip()

    def friend_problem(self, nick: str) -> str:
        if not nick:
            return "Type the nickname to add first."
        problem = nick_problem(nick)
        if problem:
            return problem
        names = self.friend_names()
        if any(irc_lower(name) == irc_lower(nick) for name in names):
            return f"{nick} is already on the list."
        if len(names) >= MAX_NOTIFY:
            return f"The list for this server is full, at {MAX_NOTIFY} names."
        return ""

    def on_friend_add(self, event: wx.CommandEvent | None) -> None:
        server = self.friend_server_id()
        if server is None:
            return
        nick = self.friend_name.GetValue().strip().lstrip("@+%&~")
        problem = self.friend_problem(nick)
        if problem:
            wx.MessageBox(problem, "Friends", wx.OK | wx.ICON_WARNING, self)
        else:
            self.friends.append((server, nick))
            self.friend_name.SetValue("")
            self.refresh_friends(len(self.friend_names()) - 1)
        self.friend_name.SetFocus()

    def on_friend_remove(self, event: wx.CommandEvent | None) -> None:
        names = self.friend_names()
        index = self.friend_list.GetSelection()
        if not names or not 0 <= index < len(names):
            return
        server = self.friend_server_id()
        self.friends.remove((server, names[index]))  # pyright: ignore[reportArgumentType]
        self.refresh_friends(index)
        self.friend_list.SetFocus()

    def kept_friends(self) -> tuple[tuple[str, str], ...]:
        """The friends list, without servers removed on the Servers tab."""
        removed = {p.id for p in self.original.servers} - {p.id for p in self.servers}
        return tuple(item for item in self.friends if item[0] not in removed)

    def on_select(self, event: wx.CommandEvent | None) -> None:
        has_choice = self.server_list.GetSelection() != wx.NOT_FOUND
        self.edit_button.Enable(has_choice)
        self.remove_button.Enable(has_choice)

    def names_except(self, index: int) -> list[str]:
        return [p.name for k, p in enumerate(self.servers) if k != index]

    def on_add(self, event: wx.CommandEvent) -> None:
        nick = "" if self.servers else self.original.first_nick  # the one you chose the first time
        new = ServerProfile(nick=nick) if nick else None
        dialog = ServerDialog(self, new, self.names_except(-1), "Add server")
        if dialog.ShowModal() == wx.ID_OK and dialog.result is not None:
            self.servers.append(replace(dialog.result, id=new_profile_id()))
            self.refresh_servers(len(self.servers) - 1)
        dialog.Destroy()
        self.server_list.SetFocus()

    def chosen_speech(self) -> str:
        return speech.CHOICE_KEYS[max(0, self.speak_with.GetSelection())]

    def chosen_voice(self) -> str:
        index = self.voice_choice.GetSelection()
        return self.voice_names[index - 1] if 0 < index <= len(self.voice_names) else ""

    def fill_voices(self) -> None:
        """The voices of the Windows voice chosen in Speak with (release 2.11)."""
        if hasattr(self, "voice_names"):
            self.saved_voice = self.chosen_voice()
        choice = self.chosen_speech()
        names = speech.voice_names(choice)
        if self.saved_voice and self.saved_voice not in names:
            names.insert(0, self.saved_voice)  # kept, even if this computer does not have it
        self.voice_names = names
        engine = choice in speech.ENGINES
        first = "Its own default voice" if engine else "The screen reader's own voice"
        self.voice_choice.Set([first, *names])
        self.voice_choice.SetSelection(names.index(self.saved_voice) + 1 if self.saved_voice in names else 0)

    def on_test_voice(self, event: wx.CommandEvent | None) -> None:
        problem = speech.preview(
            self.chosen_speech(),
            self.chosen_voice(),
            self.rate_box.GetValue(),
            "This is how new messages will sound.",
        )
        if problem:
            wx.MessageBox(problem, "Try this voice", wx.OK | wx.ICON_WARNING, self)
        self.test_voice_button.SetFocus()

    def on_backup(self, event: wx.CommandEvent | None) -> None:
        """Back up the settings as last saved (release 2.10)."""
        frame = self.GetParent()
        backups = getattr(frame, "backups", None)
        if backups is not None:
            backups.back_up(parent=self)
        self.backup_button.SetFocus()

    def on_restore(self, event: wx.CommandEvent | None) -> None:
        """Close this window without saving, then choose a backup to restore."""
        self.restore_requested = True
        self.EndModal(wx.ID_CANCEL)

    def on_add_network(self, event: wx.CommandEvent | None) -> None:
        """Choose a network from the list, then check its details in the server window.
        The nickname is the one on the chosen server, or the first."""
        network = choose_network(self, "Choose a network to add.")
        if network is not None:
            index = self.server_list.GetSelection()
            known = self.servers[index] if 0 <= index < len(self.servers) else None
            known = known or (self.servers[0] if self.servers else None)
            nick = known.nick if known else self.original.first_nick or DEFAULT_PROFILE.nick
            profile = network.profile(nick, network.channel)
            dialog = ServerDialog(self, profile, self.names_except(-1), "Add server")
            if dialog.ShowModal() == wx.ID_OK and dialog.result is not None:
                self.servers.append(replace(dialog.result, id=new_profile_id()))
                self.refresh_servers(len(self.servers) - 1)
            dialog.Destroy()
        self.server_list.SetFocus()

    def on_edit(self, event: wx.CommandEvent) -> None:
        index = self.server_list.GetSelection()
        if index == wx.NOT_FOUND:
            return
        dialog = ServerDialog(self, self.servers[index], self.names_except(index), "Edit server")
        if dialog.ShowModal() == wx.ID_OK and dialog.result is not None:
            # the same server, with new details
            changed = self.ask_about_locked(carry_locked(self.servers[index], dialog.result))
            self.servers[index] = replace(changed, id=self.servers[index].id)
            self.refresh_servers(index)
        dialog.Destroy()
        self.server_list.SetFocus()

    def ask_about_locked(self, profile: ServerProfile) -> ServerProfile:
        """A saved password that could not be unlocked is kept when its box is blank. Ask, so it
        can be cleared too (release 9.74)."""
        blank = {"password_locked": ("password", profile.password)}
        blank["connect_commands_locked"] = ("commands to send after connecting", profile.connect_commands)
        kept = [key for key, _saved, _before in profile.still_locked if key in blank and not blank[key][1]]
        if not kept:
            return profile
        what = " and ".join(blank[key][0] for key in kept)
        answer = wx.MessageBox(
            f"The saved {what} for {profile.name} could not be unlocked this time, so the box is blank. "
            "Keep what is saved, for when it can be unlocked? No deletes it.",
            "Saved, but locked",
            wx.YES_NO | wx.ICON_QUESTION,
            self,
        )
        if answer != wx.NO:
            return profile
        return replace(profile, still_locked=tuple(t for t in profile.still_locked if t[0] not in kept))

    def going_on(self, ident: str) -> list[str]:
        """File transfers and direct chats going on with one server."""
        servers = getattr(self.GetParent(), "servers", None)
        connections = servers.connections if servers is not None else []
        return [each for conn in connections if conn.profile.id == ident for each in conn.dcc.going_on()]

    def on_remove(self, event: wx.CommandEvent) -> None:
        index = self.server_list.GetSelection()
        if index == wx.NOT_FOUND:
            return
        name = self.servers[index].name
        going = self.going_on(self.servers[index].id)
        stops = f" This stops what is still going on there: {', '.join(going)}." if going else ""
        answer = wx.MessageBox(f"Remove {name}?{stops}", "Remove server", wx.YES_NO | wx.ICON_QUESTION, self)
        if answer == wx.YES:
            del self.servers[index]
            self.refresh_servers(index)
        self.server_list.SetFocus()

    # ---- the Sounds tab ------------------------------------------------------------

    def chosen_pack(self) -> str:
        return self.pack_values[max(self.pack_choice.GetSelection(), 0)]

    def event_line(self, event: str) -> str:
        choice = dict(self.chosen_sounds).get(event, "")
        return f"{SPOKEN[event]}: " + ("same as the sound pack" if choice == "" else shown(choice))

    def selected_event(self) -> str:
        return EVENTS[max(self.event_list.GetSelection(), 0)]

    def show_play_choice(self) -> None:
        """The Plays box, for the event the list is on."""
        choice = dict(self.chosen_sounds).get(self.selected_event(), "")
        values = with_missing(self.play_values, choice)
        self.play_choice.Set(["Same as the sound pack" if v == "" else shown(v) for v in values])
        self.play_choice.SetSelection(index_of(values, choice))
        self.shown_play_values = values

    def play(self, event: str) -> None:
        """Play what event would play with what this window has chosen, even with sounds off,
        as you are choosing them."""
        if self.standard_sounds is None:
            self.standard_sounds = sounds.make_sound_files()
        path = sounds.choose(event, self.chosen_pack(), self.chosen_sounds, self.standard_sounds)
        if path is not None:
            sounds.play_file(sounds.at_volume(path, volume_of(self.volumes, sounds.pack_of(path))))

    def sample(self) -> str:
        """An event the chosen pack has its own sound for, to hear it by."""
        pack = self.chosen_pack()
        return next((e for e in EVENTS if pack and sounds.pack_file(pack, e)), "message")

    def on_pack_chosen(self, event: wx.CommandEvent | None) -> None:
        self.volume_box.SetValue(volume_of(self.volumes, self.chosen_pack()))
        self.play(self.sample())

    def on_volume(self, event: wx.CommandEvent | None) -> None:
        self.volumes = with_pack_volume(self.volumes, self.chosen_pack(), self.volume_box.GetValue())
        self.play(self.sample())

    def on_event_moved(self, event: wx.CommandEvent | None) -> None:
        self.show_play_choice()
        self.play(self.selected_event())

    def on_play_chosen(self, event: wx.CommandEvent | None) -> None:
        name = self.selected_event()
        choice = self.shown_play_values[max(self.play_choice.GetSelection(), 0)]
        self.chosen_sounds = with_event_sound(self.chosen_sounds, name, choice)
        self.event_list.SetString(EVENTS.index(name), self.event_line(name))
        self.play(name)

    def get_settings(self) -> Settings:
        # Start from the settings as they were, so a switch this window does
        # not show is kept, never reset.
        return replace(
            self.original,
            servers=tuple(self.servers),
            **self.switch_values(),
            always_label=self.label_box.GetValue(),
            sounds=self.sounds_box.GetValue(),
            sound_words=self.sound_words_box.GetValue(),
            pack_own_sounds=self.pack_own_box.GetValue(),
            scripts=self.scripts_box.GetValue(),
            review_buffer=self.review_box.GetValue(),
            own_in_buffers=self.own_in_buffers_box.GetValue(),
            repeat_copies=self.repeat_copies_box.GetValue(),
            speak_own=self.own_box.GetValue(),
            say_parts=self.parts_box.GetValue(),
            speak_with=self.chosen_speech(),
            voice_name=self.chosen_voice(),
            voice_rate=self.rate_box.GetValue(),
            braille=self.braille_box.GetValue(),
            read_formatting=self.formatting_box.GetValue(),
            ask_paste=self.paste_box.GetValue(),
            short_links=self.short_links_box.GetValue(),
            quiet_own=self.quiet_own_box.GetValue(),
            ctcp_replies=self.ctcp_box.GetValue(),
            claude_usage=self.claude_usage_box.GetValue(),
            plain_usage_link=self.plain_link_box.GetValue(),
            dcc=self.dcc_box.GetValue(),
            dcc_folder=clean_folder(self.folder_box.GetValue()),
            dcc_ports=clean_ports(self.ports_box.GetValue()),
            dcc_address=clean_address(self.address_box.GetValue()),
            mention_words=clean_mention_words(self.words_box.GetValue()),
            say_as=say_as.clean(self.say_as_box.GetValue()),
            show_times=self.times_box.GetValue(),
            chat_logs=self.logs_box.GetValue(),
            scripts_ask_raw=self.raw_box.GetValue(),
            speak_shown_only=self.shown_only_box.GetValue(),
            people_list=self.people_box.GetValue(),
            people_enter_query=self.people_enter_box.GetValue(),
            people_notes=self.people_notes_box.GetValue(),
            ask_close=self.ask_close_box.GetValue(),
            start_where_left=self.start_where_left_box.GetValue(),
            rejoin_all=self.rejoin_all_box.GetValue(),
            actions_flat=self.actions_flat_box.GetValue(),
            hide_all_messages=self.hide_all_box.GetValue(),
            text_colours=TEXT_COLOURS[max(0, self.colours_choice.GetSelection())],
            help_window=self.help_window_box.GetValue(),
            title_place=self.title_place_box.GetValue(),
            no_line_count=self.no_line_count_box.GetValue(),
            op_menu_when_op=self.op_menu_box.GetValue(),
            bouncers=self.bouncers_box.GetValue(),
            whois_window=self.whois_window_box.GetValue(),
            chat_history=self.history_box.GetValue(),
            echo_messages=self.echo_box.GetValue(),
            multiline=self.multiline_box.GetValue(),
            replies=self.replies_box.GetValue(),
            reactions=self.reactions_box.GetValue(),
            redaction=self.redaction_box.GetValue(),
            server_notes=self.server_notes_box.GetValue(),
            channel_renames=self.renames_box.GetValue(),
            account_registration=self.registration_box.GetValue(),
            real_names=self.real_names_box.GetValue(),
            keep_reminders=self.keep_reminders_box.GetValue(),
            keep_drafts=self.keep_drafts_box.GetValue(),
            profiles=self.profiles_box.GetValue(),
            account_notices=self.account_notices_box.GetValue(),
            invite_notices=self.invite_notices_box.GetValue(),
            mark_bots=self.bots_box.GetValue(),
            channel_context=self.context_box.GetValue(),
            join_count=self.join_count_box.GetValue(),
            noise_default=NOISE_MODES[max(0, self.noise_choice.GetSelection())],
            noise_hidden=tuple(k for i, k in enumerate(NOISE_KINDS) if self.hidden_list.IsChecked(i)),
            topic_on_move=self.topic_on_move_box.GetValue(),
            history_per_place=self.typed_history_box.GetValue(),
            keep_typed=self.keep_typed_box.GetValue(),
            actions_without_star=self.star_box.GetValue(),
            short_repeats=self.repeats_box.GetValue(),
            name_once=self.name_once_box.GetValue(),
            tab_commands=self.tab_commands_box.GetValue(),
            tab_channels=self.tab_channels_box.GetValue(),
            escape_clears=self.escape_clears_box.GetValue(),
            warn_not_here=self.warn_not_here_box.GetValue(),
            suggest_commands=self.suggest_commands_box.GetValue(),
            forgot_slash=self.forgot_slash_box.GetValue(),
            refused_back=self.refused_back_box.GetValue(),
            ask_split=self.ask_split_box.GetValue(),
            bot_buffer=self.bot_buffer_box.GetValue(),
            bot_quiet=self.bot_quiet_box.GetValue(),
            bot_names=clean_channel_list(self.bot_names_box.GetValue()),
            say_ago=self.say_ago_box.GetValue(),
            skip_short=self.skip_short_box.GetValue(),
            quiet_reading=self.quiet_reading_box.GetValue(),
            jump_first_unread=self.jump_first_box.GetValue(),
            say_number=self.say_number_box.GetValue(),
            shift_enter_action=self.shift_enter_box.GetValue(),
            skip_hushed=self.skip_hushed_box.GetValue(),
            ask_big=self.ask_big_box.GetValue(),
            ask_repeat=self.ask_repeat_box.GetValue(),
            say_gap=self.say_gap_box.GetValue(),
            ctrl_backspace=self.ctrl_backspace_box.GetValue(),
            enter_reads=self.enter_reads_box.GetValue(),
            skip_hidden=self.skip_hidden_box.GetValue(),
            away_skip=clean_channel_list(self.away_skip_box.GetValue()),
            away_also=clean_channel_list(self.away_also_box.GetValue()),
            away_said=own_wording(self.away_said_box.GetValue(), AWAY_SAID),
            back_said=own_wording(self.back_said_box.GetValue(), BACK_SAID, BACK_STATS_SAID),
            back_stats=self.back_stats_box.GetValue(),
            answer_there=self.answer_there_box.GetValue(),
            list_follows=self.list_follows_box.GetValue(),
            say_arrived=self.say_arrived_box.GetValue(),
            link_titles=self.link_titles_box.GetValue(),
            hear_typing=self.hear_typing_box.GetValue(),
            typing_name=TYPING_NAMES[max(0, self.typing_name_choice.GetSelection())],
            channel_wakes=self.channel_wakes_box.GetValue(),
            move_counts=self.move_counts_box.GetValue(),
            place_once=self.place_once_box.GetValue(),
            emoji_names=self.emoji_names_box.GetValue(),
            calm_capitals=self.calm_capitals_box.GetValue(),
            emoji_codes=self.emoji_codes_box.GetValue(),
            wait_to_send=self.wait_to_send_box.GetValue(),
            capital_start=self.capital_start_box.GetValue(),
            tab_words=self.tab_words_box.GetValue(),
            note_on_join=self.note_on_join_box.GetValue(),
            reply_mentions=self.reply_mentions_box.GetValue(),
            share_typing=self.share_typing_box.GetValue(),
            read_markers=self.read_markers_box.GetValue(),
            lock_more=self.lock_more_box.GetValue(),
            linux_keyring=(self.keyring_box.GetValue() if self.keyring_box else self.original.linux_keyring),
            check_updates=(self.updates_box.GetValue() if self.updates_box else self.original.check_updates),
            offer_download=(
                self.offer_download_box.GetValue()
                if self.offer_download_box
                else self.original.offer_download
            ),
            development_updates=(
                self.development_box.GetValue() if self.development_box else self.original.development_updates
            ),
            sound_pack=self.pack_values[max(self.pack_choice.GetSelection(), 0)],
            event_sounds=self.chosen_sounds,
            pack_volumes=self.volumes,
            spell_check=self.spell_box.GetValue(),
            notify_list=self.kept_friends(),
            notify_speak=self.notify_speak_box.GetValue(),
            notify_first=self.notify_first_box.GetValue(),
            notes_stay_back=self.notes_stay_back_box.GetValue(),
            cursor_to_typing=self.cursor_to_typing_box.GetValue(),
            flash_taskbar=self.flash_box.GetValue(),
            tray=self.tray_box.GetValue(),
            song_changes=self.song_changes_box.GetValue(),
            fastplay_window=(
                self.fastplay_window_box.GetValue()
                if self.fastplay_window_box is not None
                else self.original.fastplay_window
            ),
            hourly_time=self.hourly_time_box.GetValue(),
            away_minutes=self.away_minutes_box.GetValue(),
            missed_summary=self.missed_box.GetValue(),
            away_reply=self.away_reply_box.GetValue(),
            back_on_talk=self.back_on_talk_box.GetValue(),
            away_on_lock=self.away_on_lock_box.GetValue(),
            away_message=clean_away_message(self.away_message_box.GetValue()),
        )


def with_missing(values: list[str], kept: str) -> list[str]:
    """values, with kept added if it is a pack no longer in the sounds folder, so it is not lost."""
    return values if any(v.casefold() == kept.casefold() for v in values) else [*values, kept]


def index_of(values: list[str], kept: str) -> int:
    return next(i for i, v in enumerate(values) if v.casefold() == kept.casefold())
