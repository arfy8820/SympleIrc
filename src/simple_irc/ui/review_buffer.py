"""The hidden review buffer: Ctrl+1 to 9 and Ctrl+0 repeat recent messages, and
Ctrl with the arrow keys steps through history.

Since release 9.49 the messages are in six reading buffers: the channel or conversation
you are in, mentions, private messages, services, bots and members. Every reading key
works in the buffer you are in, and each buffer keeps its own place. They are one list,
with the kind of each message; ui/reading_buffers.py has the keys and commands."""

from __future__ import annotations

import re
import sys
import time
from bisect import bisect_left, bisect_right
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Literal

import wx

from simple_irc.network.message_kinds import kept_apart
from simple_irc.protocol.irc_protocol import irc_lower
from simple_irc.protocol.links import LinkRecord, find_links
from simple_irc.settings.say_as import has_any
from simple_irc.settings.settings_store import MAX_PLACE_NOTE, place_note, place_voice, with_place_note
from simple_irc.ui import links_support, speech, their_time, typed_kept
from simple_irc.ui.finding_support import how_long_ago

if TYPE_CHECKING:
    from simple_irc.network.message_kinds import Kind
    from simple_irc.network.server_connection import ServerConnection
    from simple_irc.ui.main_window import MainFrame

    Where = tuple[ServerConnection, str]  # the server and channel or conversation of a message

MAX_LINES = 2000  # lines kept for Ctrl+Up and Ctrl+Down
SHORT = 3  # messages this long or shorter, such as "ok" and "lol", can be skipped (release 4.56)
JUMP = 10  # how many messages Shift+F5 and F6 move (release 4.72)
LONG = 200  # messages longer than this are found by Alt+F7 and F8 (release 4.77)
GAP = 600  # seconds of quiet in a place before a message starts a new conversation (release 4.78)
# "* bob waves", at the start or after where it was (release 4.76).
ACTION = re.compile(r"(^|, )\* (?=\S)")
# "You: hi" or "You to bob: hi", at the start or after where it was (release 4.75).
# "bob: yes" or "bob, yes": the name a message starts with, the one it answers (release 4.85).
LEADING_NAME = re.compile(r"^([^\s:,]+)[:,]\s")
# "#python-help" in a message, not "C#" or "#1" on its own; a full stop after it is left off (release 4.82).
CHANNEL_NAME = re.compile(r"(?<![\w#&])[#&][^\s,:;!?'\"()<>\x07]*[^\s,:;!?'\"()<>\x07.]")
YOURS = re.compile(r"(^|, )You( to [^:]+)?: ")
MAX_HISTORY = 1000  # messages kept of each kind: channel, private, services, bots, members, own
CHAT = ("channel", "private")  # the kinds that are people talking
BUFFERS = {
    "chat": "Chat",
    "mentions": "Mentions",
    "private": "Private messages",
    "services": "Services",
    "bots": "Bots",
    "members": "Members",
}
TWICE = 0.45  # seconds between presses of Control+1 to 0 that count as one after another
HELD = 0.08  # a press sooner than this is the key held down, not pressed again
MAX_MENTIONS = 50
MAX_READ_ON = 100  # messages Alt+Shift+G reads at most, the newest ones


def short_ago(when: datetime, now: datetime) -> str:
    """How long ago, the short way, after a message (release 4.51): "5 minutes ago"."""
    minutes = int((now - when).total_seconds()) // 60
    if minutes < 1:
        return "Just now"
    if minutes < 60:
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    days = hours // 24
    return f"{days} day{'s' if days != 1 else ''} ago"


def quiet_for(seconds: float) -> str:
    """How long a quiet spell was, the short way (release 4.80): "25 minutes", "2 hours"."""
    minutes = int(seconds) // 60
    if minutes < 60:
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hour{'s' if hours != 1 else ''}"
    days = hours // 24
    return f"{days} day{'s' if days != 1 else ''}"


@dataclass
class ReadingPlace:
    """Where you are in one buffer, and what had come when you were last in it."""

    place: int | None
    since: int
    seen: int


@dataclass
class Tap:
    """The last press of Control+1 to 0, for pressing it again (release 9.49)."""

    choice: str
    count: int
    when: float
    text: str
    words: str  # without who said it, for the typing box


class ReviewBuffer:
    """Everything the window printed, and your reading places in it."""

    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame
        self.all_lines: list[str] = []  # everything the client prints
        self.all_times: list[datetime] = []  # when each of them arrived, for Control+T
        self.history: list[str] = []  # recent chat messages from other people
        self.history_times: list[datetime] = []
        self.history_who: list[str] = []  # who sent each, for Alt+Shift+Up and Down (release 4.25)
        self.history_mention: list[bool] = []  # which name you, for Control+Shift+Page Up and Down (4.29)
        self.history_kind: list[Kind] = []  # which buffer each is for (release 9.49)
        self.history_number: list[int] = []  # each one's number, counting from the start
        self.newest_number = 0
        self.buffer = "chat"  # the one of BUFFERS you are in
        self.history_where: list[Where | None] = []  # where each was said (release 4.34)
        self.mentions: list[str] = []  # messages that mention you, and private messages
        self.mentions_who: list[str] = []
        self.tap: Tap | None = None
        # Your reading places. None means "past the newest line", which is
        # where you are until you start stepping back.
        self.review_pos: int | None = None
        self.to_who = ""  # whose answers Control+F1 and F3 follow (release 4.79)
        self.to_place: int | None = None  # where they last landed
        # /betweenback and /betweennext (release 5.5): the two people, and where they last landed.
        self.between_pair: tuple[str, str] = ("", "")
        self.between_place: int | None = None
        self._chat_pos: int | None = None  # chat_pos, below
        self.since = 0  # the newest message's number when you started reading back (release 4.43)
        self.saved_places: dict[tuple[str, str, str], ReadingPlace] = {}  # each buffer's (4.44, 9.49)
        self.spoke_at: dict[tuple[str, str], datetime] = {}  # when you last spoke in each place (4.63)
        self.asked: dict[tuple[str, str], tuple[datetime, str]] = {}  # your last question there (6.3)
        self.place_key = ("chat", "", "")  # the buffer, server and channel whose place chat_pos is
        self.mark_pos: int | None = None  # the message you marked with Alt+Shift+X (release 4.31)
        self.before_jump: int | None = None  # where you were before a jump, for Alt+Shift+Z (4.39)
        self.before_buffer = "chat"
        self.jumped = False
        self.last_step: Literal["all", "chat"] | None = None  # which of them you used last

    @property
    def chat_pos(self) -> int | None:
        """Your place in the buffer you are in, for Alt+Shift+Left and Right and the other
        reading keys. Moving it moves the message list too, if you chose that (release 4.42)."""
        self.sync_place()
        return self._chat_pos

    @chat_pos.setter
    def chat_pos(self, value: int | None) -> None:
        self.sync_place()
        if self._chat_pos is None or value is None:
            self.since = self.newest_number  # leaving the newest, or back at it: count again
        self._chat_pos = value
        if value is not None:
            self.select_in_list(value)

    def select_in_list(self, place: int) -> None:
        """Select the message you are on in the message list, so the keys for the line you
        are on there act on it, if you chose that (release 4.42). Focus stays where it is."""
        if not self.frame.settings.list_follows or not 0 <= place < len(self.history):
            return
        frame = self.frame
        wanted = frame.with_time(self.history[place], self.history_times[place])
        messages = frame.messages
        for index in range(messages.GetCount() - 1, -1, -1):
            if messages.GetString(index) == wanted:
                messages.SetSelection(index)
                return

    def sync_place(self) -> None:
        """Each buffer keeps its own place, and so does each channel in the chat buffer: swap
        places when you have moved to another (releases 4.44 and 9.49)."""
        key = self.key_of(self.buffer)
        if key == self.place_key:
            return
        self.saved_places[self.place_key] = ReadingPlace(self._chat_pos, self.since, self.newest_number)
        self.place_key = key
        kept = self.saved_places.get(key)
        self._chat_pos = kept.place if kept else None
        self.since = kept.since if kept else self.newest_number

    def server_changed(self) -> None:
        """Control+number keys follow the newly selected server's current chat."""
        self.sync_place()
        self.buffer = "chat"
        self.sync_place()
        self.tap = None

    def key_of(self, buffer: str) -> tuple[str, str, str]:
        conn = self.frame.servers.active
        if buffer != "chat" or conn is None or not conn.channel:
            return (buffer, "", "")
        return (buffer, conn.profile.id, irc_lower(conn.channel))

    def new_in(self, buffer: str) -> int:
        """How many messages came in a buffer since you were last in it (release 9.49)."""
        self.sync_place()
        key = self.key_of(buffer)
        if key == self.place_key:
            return 0
        kept = self.saved_places.get(key)
        seen = kept.seen if kept else 0
        return self.came_since(self.places_in(buffer), seen)

    def came_since(self, places: list[int], number: int) -> int:
        """How many of these messages came after the one with a number, not counting yours."""
        return sum(
            1 for place in places if self.history_number[place] > number and self.history_kind[place] != "own"
        )

    def places_in(self, buffer: str) -> list[int]:
        return [place for place in range(len(self.history)) if self.in_buffer(place, buffer)]

    def in_buffer(self, place: int, buffer: str) -> bool:
        """Whether a message is in a buffer. Each is in one only, but for a channel message
        that names you: that is in its channel's chat, and in mentions (release 9.49)."""
        kind = self.history_kind[place]
        where = self.history_where[place]
        if kind == "own":  # yours, if you chose to have them beside what people say
            if not self.frame.settings.own_in_buffers or where is None:
                return False
            return self.is_here(where) if buffer == "chat" else buffer == self.talk_kind(place)
        if buffer == "chat":
            return kind in CHAT and (where is None or self.is_here(where))
        if buffer == "mentions":
            return kind == "channel" and self.history_mention[place]
        return kind == buffer

    def talk_kind(self, place: int) -> str:
        """A message's kind, where one of yours counts as where you said it: "channel" or "private"."""
        kind, where = self.history_kind[place], self.history_where[place]
        if kind != "own":
            return kind
        return "private" if where and where[1][:1] not in ("#", "&") else "channel"

    def no_person(self, place: int | None) -> str:
        own = place is not None and place < len(self.history) and self.history_kind[place] == "own"
        return "That is your own message." if own else "That message is not from one person."

    def is_here(self, where: Where) -> bool:
        conn = self.frame.servers.active
        return conn is not None and bool(conn.channel) and self.same_place(where, (conn, conn.channel or ""))

    def open_buffer(self, buffer: str) -> str:
        """Go to a buffer, saying nothing. Gives its name to say first, or "" if you were in it."""
        if buffer == self.buffer:
            return ""
        self.sync_place()  # first, as you may have changed channel
        self.buffer = buffer
        self.sync_place()
        return f"{BUFFERS[buffer]}. "

    def land(self, place: int) -> str:
        """Put your reading place on a message, going to a buffer that has it if this one does
        not. Gives the buffer's name to say first, if it changed. A channel message from
        somewhere else that does not name you is read from the chat buffer, without moving you."""
        lead = ""
        if not self.in_buffer(place, self.buffer):
            kind, where = self.talk_kind(place), self.history_where[place]
            if kind not in CHAT:
                lead = self.open_buffer(kind)
            elif where is None or self.is_here(where):
                lead = self.open_buffer("chat")
            elif kind == "private":
                lead = self.open_buffer("private")
            else:
                lead = self.open_buffer("mentions" if self.history_mention[place] else "chat")
        self.chat_pos = place
        self.last_step = "chat"
        return lead

    def go(self, place: int, said: str | None = None) -> None:
        """Jump to a message and say it, or said."""
        self.jumping()
        lead = self.land(place)
        self.speak_now(lead + (self.history[place] if said is None else said))

    def empty(self) -> str:
        return "Nothing here yet." if self.buffer == "chat" else f"Nothing in {BUFFERS[self.buffer]} yet."

    def end(self) -> str:
        name = "messages" if self.buffer == "chat" else BUFFERS[self.buffer]
        return f"End of {name}." + self.came_while()

    def came_while(self) -> str:
        """ " 3 came while you were reading.", for "End of messages.", if you chose that (4.43),
        or chose not to hear new messages while reading back (4.64)."""
        settings = self.frame.settings
        if not (settings.say_arrived or settings.quiet_reading) or self._chat_pos is None:
            return ""
        count = self.came_since(self.in_view_places(), self.since)
        return f" {count} came while you were reading." if count else ""

    def reading_back(self) -> bool:
        """Whether your reading place is on an older message, not past the newest."""
        return self._chat_pos is not None

    def record(
        self,
        text: str,
        chat: bool,
        mention: bool,
        when: datetime | None = None,
        who: str = "",
        where: Where | None = None,
        kind: Kind | None = None,
        apart: bool = False,
    ) -> None:
        """Remember a line that was just shown. Your reading place stays on the same line.
        kind: which buffer it is for. apart: it is only there, not with every line printed."""
        when = when or datetime.now()
        if kind is None and chat:
            kind = "private" if where and where[1][:1] not in ("#", "&") else "channel"
        if not apart:
            self.all_lines.append(text)
            self.all_times.append(when)
        if len(self.all_lines) > MAX_LINES:
            self.all_lines.pop(0)
            self.all_times.pop(0)
            if self.review_pos is not None:
                self.review_pos = max(0, self.review_pos - 1)
        if kind is not None:
            self.history.append(text)
            self.history_times.append(when)
            self.history_who.append(who)
            self.history_mention.append(mention)
            self.history_where.append(where)
            self.history_kind.append(kind)
            self.newest_number += 1
            self.history_number.append(self.newest_number)
            if self.history_kind.count(kind) > MAX_HISTORY:
                self.drop(self.history_kind.index(kind))
        if mention and not apart:
            self.mentions.append(text)
            self.mentions_who.append(who)
            self.mentions = self.mentions[-MAX_MENTIONS:]
            self.mentions_who = self.mentions_who[-MAX_MENTIONS:]

    def drop(self, gone: int) -> None:
        """Forget the oldest message of a kind. Every place kept stays on its own message; one
        on this message goes to the next from the same place."""
        kind, where = self.history_kind[gone], self.history_where[gone]
        after = next(
            (
                place
                for place in range(gone + 1, len(self.history))
                if self.history_kind[place] == kind and self.same_where(place, where)
            ),
            None,
        )
        for kept in (
            self.history,
            self.history_times,
            self.history_who,
            self.history_mention,
            self.history_where,
            self.history_kind,
            self.history_number,
        ):
            kept.pop(gone)

        def moved(place: int | None, instead: int | None = None) -> int | None:
            if place == gone:
                place = instead
            return place - 1 if place is not None and place > gone else place

        self._chat_pos = moved(self._chat_pos, after)
        self.before_jump = moved(self.before_jump, after)
        self.mark_pos = moved(self.mark_pos)
        self.to_place = moved(self.to_place)
        self.between_place = moved(self.between_place)
        for saved in self.saved_places.values():
            saved.place = moved(saved.place, after)

    def speak_now(self, text: str, as_written: bool = False) -> None:
        """Speak right away, even if automatic speaking is switched off. as_written: not
        changed by the words you chose to say another way (release 3.22), for /sayas itself."""
        if speech.SPEAKER is None:
            self.frame.append_line("Speech is not available.")
            return
        try:
            said = text if as_written else self.frame.spoken(text)
            speech.say(said, interrupt=True, braille=self.frame.settings.braille)
        except Exception as error:
            self.frame.append_line("Speech error: " + str(error))

    def on_key(self, event: wx.KeyEvent) -> None:
        """Arrow keys step through the hidden review buffer. Control+Up and Down step
        through every line the client printed, or the buffer you are in if you chose
        that (release 9.49.1). Alt+Shift+Left and Right step through
        just the messages from other people (release 3.75: they were Control+Left and
        Right, which now always jump by word, as in any text box)."""
        if self.frame.key_help:  # release 6.9: say what the key does instead
            from simple_irc.ui import key_help_news

            if key_help_news.on_key(self.frame, event):
                return
        settings = self.frame.settings
        code = event.GetKeyCode()
        control, alt, shift = event.CmdDown(), event.AltDown(), event.ShiftDown()
        if sys.platform == "darwin":
            if event.RawControlDown():
                event.Skip()
                return
            if shift and not (control or alt) and code == wx.WXK_F10:
                focused = wx.Window.FindFocus()
                if focused in (self.frame.messages, self.frame.people_list):
                    assert focused is not None
                    menu = wx.ContextMenuEvent(wx.wxEVT_CONTEXT_MENU, focused.GetId())
                    menu.SetEventObject(focused)
                    focused.GetEventHandler().ProcessEvent(menu)
                    return
            all_modifiers = control and alt and shift
            chat_modifiers = control and alt and not shift
        else:
            all_modifiers = control and not alt and not shift
            chat_modifiers = alt and shift and not control
        up_down = settings.buffer_up_down or settings.review_buffer
        if up_down and all_modifiers and code in (wx.WXK_UP, wx.WXK_DOWN):
            # Release 9.49.1: in the reading buffer you are in, if you chose that.
            self.step("chat" if settings.buffer_up_down else "all", -1 if code == wx.WXK_UP else 1)
            return
        chat_key = chat_modifiers and code in (wx.WXK_LEFT, wx.WXK_RIGHT)
        if settings.chat_arrows and chat_key:
            self.step("chat", -1 if code == wx.WXK_LEFT else 1)
            return
        person_key = chat_modifiers and code in (wx.WXK_UP, wx.WXK_DOWN)
        # These go with whichever arrows read the buffer (release 9.49.1).
        arrows = settings.chat_arrows or up_down
        if arrows and person_key:  # release 4.25, also /follow
            self.follow(-1 if code == wx.WXK_UP else 1)
            return
        end_key = chat_modifiers and code in (wx.WXK_HOME, wx.WXK_END)
        if arrows and end_key:  # release 4.28, also /oldest and /newest
            self.go_to_end(code == wx.WXK_END)
            return
        event.Skip()

    def in_view(self, place: int) -> bool:
        """Whether a message counts for the reading keys: it is in the buffer you are in,
        and you did not choose to skip it."""
        return self.in_buffer(place, self.buffer) and self.wanted(place)

    def wanted(self, place: int) -> bool:
        """Whether a message is not one you chose to skip."""
        if self.frame.settings.skip_short and len(self.body_of(place).strip()) <= SHORT:
            return False  # release 4.56
        if self.frame.settings.skip_hushed and self.hushed(place):
            return False  # release 4.69
        return not (self.frame.settings.skip_hidden and self.hidden_by_words(place))  # release 4.92

    def everywhere(self) -> list[int]:
        """What people said in every channel and conversation, for the jumps that look in them all."""
        self.sync_place()
        return [
            place
            for place in range(len(self.history))
            if self.history_kind[place] in CHAT and self.wanted(place)
        ]

    def in_view_places(self) -> list[int]:
        self.sync_place()
        return [place for place in range(len(self.history)) if self.in_view(place)]

    def step(self, which: Literal["all", "chat"], direction: int) -> None:
        """Move one step older (-1) or newer (+1) and speak that line."""
        self.last_step = which
        if which == "all":
            items = self.all_lines
            position = self.review_pos
            shown: Sequence[int] = range(len(items))
        else:
            items = self.history
            shown = self.in_view_places()  # first: it may swap in this channel's place
            position = self.chat_pos

        if not shown:
            self.speak_now(self.empty() if which == "chat" else "Nothing here yet.")
            return

        if position is None or position > len(items):
            position = len(items)
        new_position = self.beside(shown, position, direction)
        if new_position is None and direction < 0:
            new_position = shown[0]
            self.speak_now("Oldest. " + items[new_position])
        elif new_position is None:
            self.speak_now(self.end() if which == "chat" else "End of messages.")
        elif which == "chat" and (
            self.frame.settings.say_ago or self.frame.settings.say_number or self.frame.settings.say_gap
        ):
            extra = []
            quiet = self.gap_before(new_position) if self.frame.settings.say_gap else None
            if quiet is not None and quiet >= GAP:  # release 4.80
                extra.append(f"After {quiet_for(quiet)} of quiet")
            if self.frame.settings.say_ago:  # release 4.51
                extra.append(short_ago(self.history_times[new_position], datetime.now()))
            if self.frame.settings.say_number:  # release 4.68
                extra.append(f"{shown.index(new_position) + 1} of {len(shown)}")
            self.speak_now(f"{items[new_position]}. {'. '.join(extra)}." if extra else items[new_position])
        else:
            self.speak_now(items[new_position])

        if which == "all":
            self.review_pos = new_position
        else:
            self.chat_pos = new_position

    @staticmethod
    def beside(shown: Sequence[int], position: int, direction: int) -> int | None:
        """The one of shown, which is in order, just before (-1) or after (+1) a position."""
        at = bisect_left(shown, position) - 1 if direction < 0 else bisect_right(shown, position)
        return shown[at] if 0 <= at < len(shown) else None

    def follow(self, direction: int) -> None:
        """Alt+Shift+Up and Down, or /follow: the message before (-1) or after (+1)
        from the same person as the chat message you are on, or the newest if you
        are on none (release 4.25). It shares its place with Alt+Shift+Left and Right."""
        items = self.history
        shown = self.in_view_places()
        if not shown:
            self.speak_now(self.empty())
            return
        position = self.chat_pos
        if position is None or position >= len(items):
            position = len(items)  # past the newest: start from the newest message's sender
            who = self.history_who[shown[-1]]
        else:
            who = self.history_who[position]
        if not who:
            self.speak_now(self.no_person(position))
            return
        theirs = [place for place in shown if irc_lower(self.history_who[place]) == irc_lower(who)]
        place = self.beside(theirs, position, direction)
        if place is None:
            self.speak_now(f"No {'earlier' if direction < 0 else 'later'} message from {who}.")
            return
        self.chat_pos = place
        self.last_step = "chat"
        self.speak_now(items[place])

    def go_to_end(self, newest: bool) -> None:
        """Alt+Shift+Home and End, or /oldest and /newest: jump to the oldest or newest
        message from other people, sharing the place of Alt+Shift+Left and Right (release 4.28)."""
        shown = self.in_view_places()
        if not shown:
            self.speak_now(self.empty())
            return
        place = shown[-1] if newest else shown[0]
        self.go(place, ("Newest. " if newest else "Oldest. ") + self.history[place])

    def step_mention(self, direction: int) -> None:
        """Control+Shift+Page Up and Down, or /mentionback and /mentionnext: the message
        before (-1) or after (+1) the one you are on that names you, or is private, in any
        channel, going to the buffer it is in (releases 4.29 and 9.49)."""
        shown = [place for place in self.everywhere() if self.history_mention[place]]
        self.step_among(shown, direction, "No messages that name you yet.", "message that names you")

    def step_question(self, direction: int) -> None:
        """Alt+Shift+F5 and F6, or /questionback and /questionnext: the message before (-1)
        or after (+1) the one you are on that ends with a question mark (release 4.53)."""
        shown = [place for place in self.in_view_places() if self.history[place].rstrip().endswith("?")]
        self.step_among(shown, direction, "No questions yet.", "question")

    def step_link(self, direction: int) -> None:
        """Alt+Shift+F1 and F2, or /linkback and /linknext: the message before (-1) or after
        (+1) the one you are on that has a web address; Alt+Shift+U opens it (release 4.58)."""
        shown = [place for place in self.in_view_places() if find_links(self.history[place])]
        self.step_among(shown, direction, "No messages with links yet.", "message with a link")

    def step_friend(self, direction: int) -> None:
        """Control+Shift+F1 and F2, or /friendback and /friendnext: the message before (-1)
        or after (+1) the one you are on from someone on your friends list (release 4.62)."""
        active = self.frame.servers.active

        def friend(place: int) -> bool:
            who = self.history_who[place]
            where = self.history_where[place]
            conn = where[0] if where else active
            return bool(who) and conn is not None and conn.notify.watching(who)

        shown = [place for place in self.in_view_places() if friend(place)]
        self.step_among(shown, direction, "No messages from your friends yet.", "message from a friend")

    def step_operator(self, direction: int) -> None:
        """Control+Shift+F4 and F5, or /opback and /opnext: the message before (-1) or after
        (+1) the one you are on from an operator of its channel (release 4.65)."""

        def operator(place: int) -> bool:
            who = self.history_who[place]
            where = self.history_where[place]
            return bool(who) and where is not None and where[0].members.is_operator(where[1], who)

        shown = [place for place in self.in_view_places() if operator(place)]
        self.step_among(shown, direction, "No messages from operators yet.", "message from an operator")

    def first_unread(self, conn: ServerConnection, place: str, count: int) -> str | None:
        """Control+J with "goes to the first unread message" on (release 4.66): put your
        reading place on the first of the count newest messages in place, and give it."""
        if count < 1:
            return None
        counted = [
            spot
            for spot in range(len(self.history))
            if self.same_place(self.history_where[spot], (conn, place))
            and self.history_kind[spot] not in ("members", "own")
            and not kept_apart(self.frame.settings, self.history_kind[spot])
            and not self.hidden_by_words(spot)  # not counted as unread either (release 9.68.3)
        ]
        # Some of them may be a bot's, and read in the bots buffer.
        newest = (spot for spot in counted[-count:] if self.history_kind[spot] in CHAT and self.wanted(spot))
        first = next(newest, None)
        if first is None:
            return None
        self.jumping()
        return self.land(first) + self.history[first]

    def spoke(self, conn: ServerConnection, place: str, text: str = "") -> None:
        """You just sent a message in place, for /sincemine (release 4.63). A question
        is kept for /myquestion (release 6.3)."""
        self.spoke_at[(conn.profile.id, irc_lower(place))] = datetime.now()
        if text.rstrip().endswith("?"):
            self.asked[(conn.profile.id, irc_lower(place))] = (datetime.now(), text.strip())

    def my_question(self) -> None:
        """/myquestion: whether anyone answered the last question you asked in the place
        you are in, by starting a message with your name. The first answer becomes your
        reading place (release 6.3)."""
        conn = self.frame.servers.active
        if conn is None or not conn.channel:
            self.speak_now("Go to a channel or conversation first.")
            return
        asked = self.asked.get((conn.profile.id, irc_lower(conn.channel)))
        if asked is None:
            self.speak_now(f"You have not asked a question in {conn.channel} since the program started.")
            return
        when, question = asked
        ago = how_long_ago(when, datetime.now())
        for spot in range(len(self.history)):
            where = self.history_where[spot]
            if self.history_kind[spot] not in CHAT:
                continue
            if self.history_times[spot] < when or where is None or where[0] is not conn:
                continue
            if irc_lower(where[1]) != irc_lower(conn.channel):
                continue
            match = LEADING_NAME.match(self.body_of(spot))
            private = conn.channel[:1] not in ("#", "&")
            if private or (match and irc_lower(match.group(1)) == irc_lower(conn.nick)):
                self.go(spot, f"{self.history_who[spot]} answered: {self.history[spot]}")
                return
        self.speak_now(f"No one has answered yet. You asked at {ago}: {question}")

    def since_mine(self) -> None:
        """Control+Shift+F3, or /sincemine: go to the first message after the last thing you
        said in the channel or conversation you are in (release 4.63)."""
        conn = self.frame.servers.active
        if conn is None or not conn.channel:
            self.speak_now("You are not in a channel or conversation.")
            return
        when = self.spoke_at.get((conn.profile.id, irc_lower(conn.channel)))
        if when is None:
            self.speak_now("You have not said anything here since the program started.")
            return
        here = (conn, conn.channel)
        after = [
            place
            for place in self.everywhere()
            if self.same_place(self.history_where[place], here) and self.history_times[place] > when
        ]
        if not after:
            self.speak_now("Nothing new here since you last spoke.")
            return
        self.go(after[0], f"{len(after)} since you last spoke. {self.history[after[0]]}")

    def step_ten(self, direction: int) -> None:
        """Shift+F5 and F6, or /tenback and /tennext: 10 messages back (-1) or on (+1)
        from your reading place (release 4.72)."""
        shown = self.in_view_places()
        if not shown:
            self.speak_now(self.empty())
            return
        position = self.chat_pos
        index = shown.index(position) if position in shown else len(shown)
        target = index + direction * JUMP
        if direction > 0 and index >= len(shown):
            self.speak_now(self.end())
            return
        self.jumping()
        self.last_step = "chat"
        if target >= len(shown):
            self.speak_now(self.end())
            self.chat_pos = None
            return
        target = max(0, target)
        self.chat_pos = shown[target]
        self.speak_now(("Oldest. " if target == 0 else "") + self.history[shown[target]])

    def step_first(self, direction: int) -> None:
        """Shift+F7 and F8, or /firstback and /firstnext: the message before (-1) or after
        (+1) the one you are on that is the first someone has said since the program
        started, such as a newcomer's hello (release 4.73)."""
        seen: set[str] = set()
        shown = []
        for place in self.in_view_places():
            who = irc_lower(self.history_who[place])
            if who and who not in seen:
                seen.add(who)
                shown.append(place)
        self.step_among(shown, direction, "No messages yet.", "first message from someone")

    def mine(self, text: str) -> bool:
        """Whether a printed line is a message you sent: "You: hi", "You to bob: hi",
        or your own action (release 4.75)."""
        if YOURS.search(text):
            return True
        conn = self.frame.servers.active
        match = ACTION.search(text)
        if conn is None or not conn.nick or not match:
            return False
        return irc_lower(text[match.end() :]).startswith(irc_lower(conn.nick) + " ")

    def step_mine(self, direction: int) -> None:
        """Alt+F1 and F2, or /mineback and /minenext: the line before (-1) or after (+1)
        that is a message you sent. Your own messages are among all the printed lines,
        so Control+Up and Down go on from there (release 4.75)."""
        shown = [place for place, text in enumerate(self.all_lines) if self.mine(text)]
        if not shown:
            self.speak_now("You have not said anything yet.")
            return
        position = self.review_pos if self.last_step == "all" else None
        if position is None or position > len(self.all_lines):
            position = len(self.all_lines)
        found = [place for place in shown if (place < position if direction < 0 else place > position)]
        if not found:
            self.speak_now(f"No {'earlier' if direction < 0 else 'later'} message of yours.")
            return
        place = found[-1] if direction < 0 else found[0]
        self.last_step = "all"
        self.review_pos = place
        self.speak_now(self.all_lines[place])

    def step_action(self, direction: int) -> None:
        """Alt+F5 and F6, or /actionback and /actionnext: the message before (-1) or after
        (+1) the one you are on that is an action, such as "* bob waves" (release 4.76)."""
        shown = [place for place in self.in_view_places() if ACTION.search(self.history[place])]
        self.step_among(shown, direction, "No actions yet.", "action")

    def step_long(self, direction: int) -> None:
        """Alt+F7 and F8, or /longback and /longnext: the message before (-1) or after (+1)
        the one you are on that is longer than LONG letters (release 4.77)."""
        shown = [place for place in self.in_view_places() if len(self.body_of(place)) > LONG]
        self.step_among(shown, direction, "No long messages yet.", "long message")

    def gap_before(self, place: int) -> float | None:
        """Seconds since the message before this one in the same place, or None if it
        is the first there (releases 4.78 and 4.80)."""
        where = self.history_where[place]
        member = self.history_kind[place] == "members"  # people coming and going are not talk
        for earlier in range(place - 1, -1, -1):
            if (self.history_kind[earlier] == "members") == member and self.same_where(earlier, where):
                return (self.history_times[place] - self.history_times[earlier]).total_seconds()
        return None

    def step_gap(self, direction: int) -> None:
        """Alt+F11 and F12, or /gapback and /gapnext: the message before (-1) or after (+1)
        the one you are on that came after GAP seconds or more of quiet in its place,
        where a new conversation often starts (release 4.78)."""
        shown = []
        for place in self.in_view_places():
            quiet = self.gap_before(place)
            if quiet is not None and quiet >= GAP:
                shown.append(place)
        self.step_among(shown, direction, "No quiet spells yet.", "message after a quiet spell")

    def step_to(self, direction: int) -> None:
        """Control+F1 and F3, or /toback and /tonext: the message before (-1) or after (+1)
        the one you are on that starts with the name of whoever sent the one you are on,
        such as "bob: yes", to follow what people said back to them (release 4.79)."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        # On a message this found, keep following the same person.
        name = self.to_who if self.to_who and place == self.to_place else self.history_who[place]
        who = irc_lower(name)
        if not who:
            self.speak_now(self.no_person(place))
            return
        # Only where the message you are on was said (release 5.1).
        where = self.history_where[place]
        shown = []
        for spot in self.in_view_places():
            body = irc_lower(self.body_of(spot))
            if (
                body.startswith(who)
                and body[len(who) : len(who) + 1] in (":", ",")
                and self.same_where(spot, where)
            ):
                shown.append(spot)
        self.step_among(
            shown,
            direction,
            f"No messages to {name} yet.",
            f"message to {name}",
        )
        self.to_who, self.to_place = name, self.chat_pos

    def words_of(self, place: int) -> str:
        """What a chat message said, without who said it, even for an action (release 4.83)."""
        if self.history_kind[place] == "own":
            return self.body_of(place)
        return self.words_in(self.history[place], self.history_who[place])

    @staticmethod
    def words_in(text: str, who: str) -> str:
        match = ACTION.search(text)
        if match and who and text[match.end() :].startswith(who + " "):
            return text[match.end() + len(who) + 1 :]
        return text.split(f"{who}: ", 1)[1] if who and f"{who}: " in text else text

    def join_this(self) -> None:
        """Alt+F9, or /jointhis: join the channel named in the message you are on, on its
        server. If it names several, say them and join the first (release 4.82)."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        names = list(dict.fromkeys(CHANNEL_NAME.findall(self.words_of(place))))
        if not names:
            self.speak_now("That message names no channel.")
            return
        conn = self.server_of(place)
        if conn is None:
            self.speak_now("Not connected.")
            return
        others = f" It also names {', '.join(names[1:])}." if len(names) > 1 else ""
        self.speak_now(f"Joining {names[0]}.{others}")
        conn.handle_command("join", names[0])

    def use_this(self) -> None:
        """Control+F9, or /usethis: put the words of the message you are on in the typing
        box, without who said them, to send on or change (release 4.83). What you had
        typed is kept: Up brings it back."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        self.to_typing_box(self.words_of(place))

    def to_typing_box(self, words: str) -> None:
        words = words.strip()
        box = self.frame.input_box
        if box.GetValue().strip():
            typed_kept.add_to_history(self.frame, box.GetValue())
        box.SetValue(words)
        box.SetInsertionPointEnd()
        box.SetFocus()
        self.speak_now(f"In the typing box: {words}")

    def name_this(self) -> None:
        """Shift+F9, or /namethis: put the name of whoever sent the message you are on in
        the typing box, where the cursor is, partway through what you are typing
        (release 4.84)."""
        if not (found := self.sender_here()):
            return
        place, who = found
        box = self.frame.input_box
        box.WriteText(who)
        box.SetFocus()
        self.speak_now(f"{who} put in the typing box.")

    def who_here(self) -> str:
        """Whoever sent the message you are on, or else whoever last spoke in the
        channel you are in; "" if no one (for phrases' {name}, release 6.8)."""
        place = self.reading_place()
        if place is not None and self.history_who[place]:
            return self.history_who[place]
        conn = self.frame.servers.active
        if conn is None or not conn.channel:
            return ""
        said = list(conn.said_lines.get(irc_lower(conn.channel), ()))
        return next((nick for nick, _, _ in reversed(said) if irc_lower(nick) != irc_lower(conn.nick)), "")

    def name_last(self) -> None:
        """Control+Shift+4, or /namelast: the name of whoever last spoke in the channel you
        are in, to the typing box: "bob: " in an empty box, else just the name where the
        cursor is (release 6.5)."""
        conn = self.frame.servers.active
        if conn is None or not conn.channel:
            self.speak_now("Go to a channel or conversation first.")
            return
        said = list(conn.said_lines.get(irc_lower(conn.channel), ()))
        who = next((nick for nick, _, _ in reversed(said) if irc_lower(nick) != irc_lower(conn.nick)), "")
        if not who:
            self.speak_now(f"No one has spoken in {conn.channel} since the program started.")
            return
        box = self.frame.input_box
        if box.GetValue().strip():
            box.WriteText(who)
        else:
            box.SetValue(f"{who}: ")
            box.SetInsertionPointEnd()
        box.SetFocus()
        self.speak_now(f"{who} put in the typing box.")

    def answered(self) -> None:
        """Shift+F4, or /answered: on a message starting with a name, such as "bob: yes",
        go to the last message from bob before it: the one it answers (release 4.85)."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        match = LEADING_NAME.match(self.body_of(place))
        if not match:
            self.speak_now("That message does not start with a name.")
            return
        name = match.group(1)
        where = self.history_where[place]
        for spot in reversed([spot for spot in self.everywhere() if spot < place]):
            if irc_lower(self.history_who[spot]) == irc_lower(name) and self.same_where(spot, where):
                self.go(spot)
                return
        self.speak_now(f"No earlier message from {name}.")

    def step_asked(self, direction: int) -> None:
        """Alt+F3 and Alt+Shift+F3, or /askedback and /askednext: the message before (-1)
        or after (+1) the one you are on that is a question naming you, or a private one
        (release 4.86)."""
        shown = [
            place
            for place in self.everywhere()
            if self.history_mention[place] and self.history[place].rstrip().endswith("?")
        ]
        self.step_among(shown, direction, "No questions to you yet.", "question to you")

    def unanswered(self) -> None:
        """Control+F5, or /unanswered: the questions naming you, or private ones, that
        came after you last spoke where they were asked (release 4.87)."""
        waiting: list[str] = []
        count = 0
        for place in self.everywhere():
            if not (self.history_mention[place] and self.history[place].rstrip().endswith("?")):
                continue
            where = self.history_where[place]
            if where is not None:
                spoke = self.spoke_at.get((where[0].profile.id, irc_lower(where[1])))
                if spoke is not None and spoke >= self.history_times[place]:
                    continue
            count += 1
            who = self.history_who[place]
            if who and who not in waiting:
                waiting.append(who)
        if not count:
            self.speak_now("No questions to you waiting for an answer.")
            return
        names = f", from {' and '.join(waiting)}" if waiting else ""
        many = "question" if count == 1 else "questions"
        self.speak_now(f"{count} {many} to you not answered yet{names}. Alt+F3 goes to them.")

    def talkers(self) -> None:
        """Shift+F1, or /talkers: who spoke after the message you are on, and how many
        messages each, busiest first (release 4.88)."""
        shown = self.in_view_places()
        position = self.chat_pos
        if position is None or position >= len(self.history):
            self.speak_now("You are past the newest message.")
            return
        counts: dict[str, int] = {}
        names: dict[str, str] = {}
        for place in shown:
            who = self.history_who[place]
            if place > position and who:
                counts[irc_lower(who)] = counts.get(irc_lower(who), 0) + 1
                names.setdefault(irc_lower(who), who)
        if not counts:
            self.speak_now("Nobody has spoken since.")
            return
        busiest = sorted(counts, key=lambda key: -counts[key])
        self.speak_now("Since here: " + ", ".join(f"{names[key]} {counts[key]}" for key in busiest) + ".")

    def step_among(self, shown: list[int], direction: int, nothing: str, noun: str) -> None:
        """Go to the chat message in shown before (-1) or after (+1) your reading place."""
        if not shown:
            self.speak_now(nothing)
            return
        position = self.chat_pos
        if position is None or position > len(self.history):
            position = len(self.history)
        place = self.beside(shown, position, direction)
        if place is None:
            self.speak_now(f"No {'earlier' if direction < 0 else 'later'} {noun}.")
            return
        self.go(place)

    def step_between(self, direction: int) -> None:
        """Control+Shift+1 and 2, or /betweenback and /betweennext: on a message such as
        "erin: carol: yes", step through only erin's and carol's messages in that place,
        the one before (-1) or after (+1) (release 5.5). On a message this found, it
        keeps following the same two."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        if place == self.between_place and all(self.between_pair):
            pair = self.between_pair
        else:
            who = self.history_who[place]
            match = LEADING_NAME.match(self.body_of(place))
            if not who or not match or irc_lower(match.group(1)) == irc_lower(who):
                self.speak_now(
                    "Go to a message that starts with the name of whoever it is to, such as bob: yes."
                )
                return
            pair = (who, match.group(1))
        names = {irc_lower(pair[0]), irc_lower(pair[1])}
        where = self.history_where[place]
        shown = [
            spot
            for spot in self.in_view_places()
            if irc_lower(self.history_who[spot]) in names and self.same_where(spot, where)
        ]
        self.step_among(
            shown, direction, "Nothing between them yet.", f"message between {pair[0]} and {pair[1]}"
        )
        self.between_pair, self.between_place = pair, self.chat_pos

    def sender_here(self) -> tuple[int, str] | None:
        """The message you are on and who sent it, for the commands about that person
        (release 9.66). None, after saying why, when you are on no message, or on one
        that nobody sent."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return None
        who = self.history_who[place]
        if not who:
            self.speak_now(self.no_person(place))
            return None
        return place, who

    def server_of(self, place: int) -> ServerConnection | None:
        """The server a message came from, or the one you are on if it has none."""
        where = self.history_where[place]
        return where[0] if where else self.frame.servers.active

    def links_here(self, number: int) -> tuple[int, list[str]] | None:
        """The message you are on and its links, for /linkthis and /openthis (release 9.66).
        None, after saying why, when you are on no message, it has no link, or it has
        fewer links than number."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return None
        urls = find_links(self.history[place])
        if not urls:
            self.speak_now("That message has no link.")
            return None
        if not 1 <= number <= len(urls):
            self.speak_now(f"That message has only {len(urls)} link{'s' if len(urls) != 1 else ''}.")
            return None
        return place, urls

    def link_this(self, number: int = 1) -> None:
        """Control+Shift+3, or /linkthis: put the link in the message you are on in the
        typing box, where the cursor is; /linkthis 2 its second link (release 5.7)."""
        if not (found := self.links_here(number)):
            return
        place, urls = found
        box = self.frame.input_box
        box.WriteText(urls[number - 1])
        box.SetFocus()
        more = (
            f" It has {len(urls)} links; /linkthis 2 puts the second."
            if number == 1 and len(urls) > 1
            else ""
        )
        self.speak_now(f"Link put in the typing box.{more}")

    def step_speaker(self, direction: int) -> None:
        """Alt+Shift+F7 and F8, or /speakerback and /speakernext: past the messages in a
        row from the person you are on, to where someone else starts talking (release 4.54).
        Back goes to the first of the previous person's messages in a row."""
        shown = self.in_view_places()
        if not shown:
            self.speak_now(self.empty())
            return
        position = self.chat_pos
        index = shown.index(position) if position in shown else len(shown)

        def who(spot: int) -> str:
            return irc_lower(self.history_who[shown[spot]])

        current = who(index) if index < len(shown) else None
        spot = index + direction
        while 0 <= spot < len(shown) and who(spot) == current:
            spot += direction
        if not 0 <= spot < len(shown):
            if direction > 0:
                self.speak_now("Nobody else spoke after this.")
            else:
                self.speak_now("Nobody else spoke before this.")
            return
        if direction < 0:
            while spot > 0 and who(spot - 1) == who(spot):
                spot -= 1
        self.go(shown[spot])

    def position_text(self, now: datetime | None = None) -> str:
        """Where your reading place is: "Message 12 of 40, from bob, 14:05:32, 3 minutes
        ago." Control+Up and Down's place counts lines instead (release 4.30)."""
        now = now or datetime.now()
        if self.last_step == "all" and self.review_pos is not None and self.review_pos < len(self.all_lines):
            place = self.review_pos
            return f"Line {place + 1} of {len(self.all_lines)}, {how_long_ago(self.all_times[place], now)}."
        shown = self.in_view_places()
        place = self.chat_pos
        if place is None or place >= len(self.history):
            if not shown:
                return self.empty()
            return f"After the newest message. There are {len(shown)}."
        who = self.history_who[place]
        sender = f", from {who}" if who else ""
        when = how_long_ago(self.history_times[place], now)
        if place not in shown:  # a jump took you to a message from another channel
            return f"A message from somewhere else{sender}, {when}."
        return f"Message {shown.index(place) + 1} of {len(shown)}{sender}, {when}."

    def reading_place(self) -> int | None:
        """The message your reading place is on, or the buffer's newest if you are on none."""
        place = self.chat_pos
        if place is not None and place < len(self.history):
            return place
        shown = self.in_view_places()
        return shown[-1] if shown else None

    def mark(self) -> None:
        """Alt+Shift+X, or /mark: remember the message you are on (release 4.31)."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        self.mark_pos = place
        self.speak_now("Marked. " + self.history[place])

    def go_to_mark(self) -> None:
        """Alt+Shift+J, or /gomark: go back to the message you marked (release 4.31)."""
        if self.mark_pos is None or self.mark_pos >= len(self.history):
            self.speak_now("No message is marked. Alt+Shift+X marks the one you are on.")
            return
        self.go(self.mark_pos)

    def answer_this(self) -> None:
        """Alt+Shift+Y, or /answerthis: put "bob: " in the typing box for whoever sent
        the message you are on (release 4.32)."""
        if not (found := self.sender_here()):
            return
        place, who = found
        if self.frame.settings.answer_there and not self.go_there(quiet=True):
            return  # release 4.41: answer in the message's own place, or not at all
        box = self.frame.input_box
        box.SetValue(f"{who}: ")
        box.SetInsertionPointEnd()
        box.SetFocus()
        self.speak_now(f"Answering {who}.")

    def copy_this(self) -> None:
        """Alt+Shift+E, or /copythis: copy the message you are on (release 4.33)."""
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        self.copy_text(self.history[place])

    def copy_text(self, text: str) -> None:
        if links_support.copy_to_clipboard(text):
            self.speak_now("Copied: " + text)
        else:
            self.speak_now("The clipboard could not be used. Try again.")

    def open_this(self, number: int = 1) -> None:
        """Alt+Shift+U, or /openthis: open the link in the message you are on, with the
        usual checks; /openthis 2 opens its second link (release 4.35)."""
        if not (found := self.links_here(number)):
            return
        place, urls = found
        if number == 1 and len(urls) > 1:
            self.frame.append_line(f"That message has {len(urls)} links; /openthis 2 opens the second.")
        where = self.history_where[place]
        record = LinkRecord(
            url=urls[number - 1],
            nick=self.history_who[place],
            where=where[1] if where else "",
            server=where[0].name if where else "",
            time=f"{self.history_times[place]:%H:%M}",
        )
        self.frame.links.open_record(record)

    def hushed(self, place: int) -> bool:
        """Whether a chat message is from someone you hushed with /hush."""
        who = self.history_who[place]
        conn = self.server_of(place)
        return bool(who) and conn is not None and conn.is_hushed(who)

    def hidden_by_words(self, place: int) -> bool:
        """Whether /hidewords hides a message: a channel message, not naming you, with one
        of the words (release 4.92)."""
        where = self.history_where[place]
        private = where is not None and where[1][:1] not in ("#", "&")
        words = self.frame.settings.hidden_words
        return (
            bool(words)
            and not private
            and not self.history_mention[place]
            and has_any(words, self.body_of(place))
        )

    def answered_by(self) -> None:
        """Control+Shift+F11, or /answeredby: the next message after the one you are on that
        starts with its sender's name, such as "bob: yes": the answer to it (release 4.95)."""
        if not (found := self.sender_here()):
            return
        place, who = found
        where = self.history_where[place]
        for spot in [spot for spot in self.everywhere() if spot > place]:
            match = LEADING_NAME.match(self.body_of(spot))
            if match and irc_lower(match.group(1)) == irc_lower(who) and self.same_where(spot, where):
                self.go(spot)
                return
        self.speak_now(f"Nobody has answered {who} after this.")

    def note_this(self, text: str = "") -> None:
        """Shift+F12, or /notethis: your /personnote for whoever sent the message you are
        on (release 4.93). /notethis and words saves a note about them (release 4.96)."""
        if not (found := self.sender_here()):
            return
        place, who = found
        conn = self.server_of(place)
        text = " ".join(text.split())
        if text and conn is not None:
            notes = with_place_note(
                self.frame.settings.person_notes, conn.profile.id, who, text[:MAX_PLACE_NOTE]
            )
            conn.noted_people.discard(irc_lower(who))
            told = f"Saved a note about {who}."
            self.speak_now(
                told if self.frame.change_settings(person_notes=notes) else told + " This could not be saved."
            )
            return
        note = place_note(self.frame.settings.person_notes, conn.profile.id, who) if conn else ""
        if note:
            self.speak_now(f"Your note for {who}: {note}", as_written=True)
        else:
            self.speak_now(f"No note for {who}. /personnote {who} and words saves one.")

    def their_time(self) -> None:
        """Alt+Shift+0, or /theirtime this: what time it is for whoever sent the message
        you are on (release 9.42.1)."""
        if not (found := self.sender_here()):
            return
        place, who = found
        conn = self.server_of(place)
        zone = place_note(self.frame.settings.person_times, conn.profile.id, who) if conn else ""
        self.speak_now(their_time.told(who, zone, time.time()) if zone else their_time.not_saved(who))

    def body_of(self, place: int) -> str:
        """What the sender of a chat message said, without the server, channel and name."""
        text = self.history[place]
        who = self.history_who[place]
        if self.history_kind[place] == "own" and (match := YOURS.search(text)):
            return text[match.end() :]
        if who and f"{who}: " in text:
            return text.split(f"{who}: ", 1)[1]
        return text

    def private_this(self) -> None:
        """Alt+Shift+F9, or /privatethis: talk privately with whoever sent the message
        you are on, on its server (release 4.55)."""
        if not (found := self.sender_here()):
            return
        place, who = found
        conn = self.server_of(place)
        if conn is None:
            self.speak_now("You are not connected to a server.")
            return
        if conn is not self.frame.servers.active:
            self.frame.servers.active = conn
        conn.handle_command("query", who)
        self.frame.buffers.follow()

    def forward_this(self, target: str) -> None:
        """/forwardthis bob: send the message you are on to bob, privately, as "carol said
        in #python: are you there?" (release 4.57)."""
        name = target.split()[0] if target.strip() else ""
        if not name:
            self.speak_now("Usage: /forwardthis and a name, such as /forwardthis bob.")
            return
        place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return
        who = self.history_who[place]
        where = self.history_where[place]
        conn = self.server_of(place)
        if conn is None or not conn.connected:
            self.speak_now("You are not connected to that message's server.")
            return
        body = self.body_of(place)
        if who and where and where[1][:1] in ("#", "&"):
            text = f"{who} said in {where[1]}: {body}"
        elif who:
            text = f"{who} said: {body}"
        else:
            text = body
        conn.handle_command("msg", f"{name} {text}")

    def about_this(self, now: datetime | None = None) -> None:
        """Alt+Shift+V, or /aboutthis: whether whoever sent the message you are on is
        still there, and how many of the kept messages are theirs (release 4.36)."""
        self.speak_now(self.about_text(now))

    def about_text(self, now: datetime | None = None) -> str:
        now = now or datetime.now()
        place = self.reading_place()
        if place is None:
            return self.empty()
        who = self.history_who[place]
        if not who:
            return self.no_person(place)
        where = self.history_where[place]
        parts = []
        if where and where[1][:1] in ("#", "&"):
            conn, channel = where
            here = conn.members.channels.get(irc_lower(channel), {})
            state = "is still in" if irc_lower(who) in here else "is no longer in"
            parts.append(f"{who} {state} {channel}.")
        theirs = [
            spot
            for spot in range(len(self.history))
            if irc_lower(self.history_who[spot]) == irc_lower(who)
            and self.history_kind[spot] != "members"
            and (where is None or self.same_place(self.history_where[spot], where))
        ]
        count = f"{len(theirs)} of the messages kept {'is' if len(theirs) == 1 else 'are'} from {who}"
        newest = f", the newest at {how_long_ago(self.history_times[theirs[-1]], now)}" if theirs else ""
        parts.append(f"{count}{newest}.")
        conn = where[0] if where else self.frame.servers.active
        if conn is not None:  # release 4.97: your note about them, and their own voice
            settings = self.frame.settings
            note = place_note(settings.person_notes, conn.profile.id, who)
            voice = place_voice(settings.person_voices, conn.profile.id, who)
            if note:
                parts.append(f"Your note: {note}.")
            if voice is not None:
                parts.append(f"Spoken by {voice[0]}.")
            if conn.members.is_away(irc_lower(who)):  # release 5.4, when the server says
                parts.insert(0, f"{who} is marked away.")
            if where and where[1][:1] in ("#", "&"):  # release 6.2: when they joined, if seen
                joins = [
                    seen
                    for seen, nick, what in list(conn.comings.get(irc_lower(where[1]), ()))
                    if what == "joined" and irc_lower(nick) == irc_lower(who)
                ]
                if joins:
                    parts.append(f"{who} joined at {how_long_ago(datetime.fromtimestamp(joins[-1]), now)}.")
        return " ".join(parts)

    def same_where(self, spot: int, where: Where | None) -> bool:
        """Whether the message at spot was said in where; None (a line from no one place)
        matches only another such line (release 5.1)."""
        other = self.history_where[spot]
        return other is None if where is None else self.same_place(other, where)

    def connected_again(self, old: ServerConnection, new: ServerConnection) -> None:
        """/connect after /disconnect: the messages kept from that server now belong to its
        new connection, so reading, answering and going there all work (release 9.68.1)."""
        self.history_where[:] = [
            (new, where[1]) if where is not None and where[0] is old else where
            for where in self.history_where
        ]

    @staticmethod
    def same_place(one: Where | None, other: Where) -> bool:
        return one is not None and one[0] is other[0] and irc_lower(one[1]) == irc_lower(other[1])

    def go_there(self, quiet: bool = False, place: int | None = None) -> bool:
        """Alt+Shift+Enter, or /gothere: go to the channel or conversation the message you
        are on came from (release 4.40), and read on from it there (release 9.49). True if
        you are there now."""
        if place is None:
            place = self.reading_place()
        if place is None:
            self.speak_now(self.empty())
            return False
        where = self.history_where[place]
        if where is None:
            self.speak_now("That message is not from a channel or conversation.")
            return False
        conn, channel = where
        name = conn.find_place(channel) if conn in self.frame.connections else None
        if not name:
            self.speak_now(f"{channel} is not open any more.")
            return False
        reading = self.chat_pos is not None if self.buffer == "chat" else not quiet
        if reading and self.buffer != "chat":
            self.jumping()  # so Alt+Shift+Z goes back to that buffer
        if conn is not self.frame.servers.active:
            self.frame.servers.active = conn
        conn.switch_to(name)
        self.frame.buffers.follow()
        lead = ""
        if reading and self.talk_kind(place) in CHAT:
            lead = self.open_buffer("chat")
            self.land(place)
        if not quiet:
            self.speak_now(lead + "Now in " + self.frame.places.where(conn, name) + ".")
        return True

    def last_go(self, name: str) -> None:
        """/lastgo bob: go to the channel or conversation where bob last spoke, with your
        reading place on that message, so the reading keys go on from there (release 5.3).
        The server you are on is looked at first."""
        name = name.strip().lstrip("@+%&~")
        if not name or " " in name:
            self.speak_now("Usage: /lastgo and a nickname, such as /lastgo bob.")
            return
        theirs = [
            spot
            for spot in range(len(self.history))
            if irc_lower(self.history_who[spot]) == irc_lower(name) and self.history_kind[spot] != "members"
        ]
        active = self.frame.servers.active
        here = [spot for spot in theirs if (self.history_where[spot] or (None,))[0] is active]
        spots = [spot for spot in (here or theirs) if self.history_where[spot] is not None]
        if not spots:
            self.speak_now(f"Nothing from {name} has been kept.")
            return
        spot = spots[-1]
        buffer, before = self.buffer, self.chat_pos
        if not self.go_there(quiet=True, place=spot):
            return
        self.before_buffer, self.before_jump, self.jumped = buffer, before, True
        lead = self.land(spot)
        conn, channel = self.history_where[spot] or (active, "")
        where = self.frame.places.where(conn, channel) if conn is not None else channel
        self.speak_now(f"Now in {where}. {lead}{self.history[spot]}")

    def jumping(self) -> None:
        """Remember where you were reading before a jump, for Alt+Shift+Z (release 4.39)."""
        self.before_buffer, self.before_jump = self.buffer, self.chat_pos
        self.jumped = True

    def go_back(self) -> None:
        """Alt+Shift+Z, or /return: back to where you were reading before the last jump.
        Pressed again, it goes back to where the jump took you (release 4.39)."""
        if not self.jumped:
            self.speak_now("No jump to go back from.")
            return
        buffer, place = self.before_buffer, self.before_jump
        self.jumping()
        lead = self.open_buffer(buffer)
        self.chat_pos = place
        self.last_step = "chat"
        if place is None or place >= len(self.history):
            self.speak_now(lead + "Back after the newest message.")
        else:
            self.speak_now(lead + self.history[place])

    def read_on(self) -> None:
        """Alt+Shift+G, or /readon: read every message after the one you are on, up to the
        newest, as one long speech that any key stops (release 4.37)."""
        shown = self.in_view_places()
        if not shown:
            self.speak_now(self.empty())
            return
        position = self.chat_pos
        if position is None or position >= len(self.history):
            self.speak_now("You are after the newest message. Step back with Alt+Shift+Left first.")
            return
        after = [place for place in shown if place > position]
        if not after:
            self.speak_now("That is the newest message.")
            return
        after = after[-MAX_READ_ON:]
        self.chat_pos = after[-1]
        self.last_step = "chat"
        self.speak_now("\n".join(self.history[place] for place in after))

    def ago(self, seconds: int, now: datetime | None = None) -> None:
        """/ago 10m: move your reading place to the first message from that long ago or
        later (release 4.38)."""
        now = now or datetime.now()
        shown = self.in_view_places()
        if not shown:
            self.speak_now(self.empty())
            return
        since = now - timedelta(seconds=seconds)
        later = [place for place in shown if self.history_times[place] >= since]
        if not later:
            self.speak_now("Nothing has been said since then. Alt+Shift+Left reads the newest.")
            return
        oldest = "Oldest. " if later[0] == shown[0] else ""
        self.go(later[0], oldest + self.history[later[0]])

    def repeat(self, choice: str, how: str = "read") -> None:
        """Control+1 repeats the newest message in the buffer you are in, Control+2 the one
        before, and so on; Control+0 ("mention") the last message that mentions you. how:
        "read", "copy" it, or "paste" its words in the typing box (release 9.49).

        If you chose it, pressing twice quickly copies, and three times puts the words in the
        typing box: always the message the first press read, even if another came since."""
        now = time.monotonic()
        tap = self.tap
        if how == "read" and self.frame.settings.repeat_copies and tap and tap.choice == choice:
            gap, tap.when = now - tap.when, now
            if gap < HELD:
                return
            if gap < TWICE and tap.count < 3:
                tap.count += 1
                if tap.count == 2:
                    self.copy_text(tap.text)
                else:
                    self.to_typing_box(tap.words)
                return
        self.tap = None
        if choice == "mention":
            conn = self.frame.servers.active
            if conn is None:
                if not self.mentions:
                    self.speak_now("No mentions yet.")
                    return
                text = self.mentions[-1]
                who = self.mentions_who[-1]
            else:
                channel = irc_lower(conn.channel) if conn.channel else ""
                places = [
                    place
                    for place, mention in enumerate(self.history_mention)
                    if mention
                    and (where := self.history_where[place]) is not None
                    and where[0] is conn
                    and (not channel or irc_lower(where[1]) == channel)
                ]
                if not places:
                    if channel:
                        self.speak_now("No mentions in this channel yet.")
                    else:
                        self.speak_now("No mentions on this server yet.")
                    return
                place = places[-1]
                text, who = self.history[place], self.history_who[place]
            words = self.words_in(text, who)
        else:
            shown = self.places_in(self.buffer)  # yours too, if you chose to have them in it (9.49.5)
            if int(choice) > len(shown):
                self.speak_now("No message there yet.")
                return
            place = shown[-int(choice)]
            text, words = self.history[place], self.words_of(place)
        if how == "copy":
            self.copy_text(text)
        elif how == "paste":
            self.to_typing_box(words)
        else:
            self.tap = Tap(choice, 1, now, text, words)
            self.speak_now(text)
