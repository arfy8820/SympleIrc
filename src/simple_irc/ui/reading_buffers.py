"""Moving between the six reading buffers (release 9.49).

Every message people, bots and services send, and every line about someone coming or
going, is in a reading buffer that cannot be seen, in this order:
- chat: the channel or conversation you are in now;
- mentions: messages in any channel that name you;
- private: private messages, from everyone;
- services: NickServ, ChanServ and the like;
- bots: bots, notices, and the people and channels you named with /bots add;
- members: people joining, leaving and changing their name.

Alt+Home and Alt+End, or /buffer back and /buffer next, go from one to the next.
Alt+Shift+Left and Right, or /buffer earlier and /buffer later, read in the one you
are in, as every other reading key does (review_buffer.py, which also keeps the messages;
network/message_kinds.py decides which buffer each is for)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from simple_irc.ui.review_buffer import BUFFERS

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

USAGE = (
    "Usage: /buffer back, next, earlier or later, or /buffer and a name: "
    "chat, mentions, private, services, bots or members. "
    "/buffer mine on or off: your own messages in chat and private."
)


class ReadingBuffers:
    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame

    def command(self, argument: str) -> None:
        """/buffer, with back, next, earlier, later or a buffer's name; on its own, what is in each.
        /buffer mine on or off is for your own messages."""
        word = " ".join(argument.lower().split())
        review = self.frame.review
        names = list(BUFFERS)
        if not word:
            self.say_state()
        elif word in ("back", "next"):
            here = names.index(review.buffer)
            self.go_to(names[(here + (1 if word == "next" else -1)) % len(names)])
        elif word in ("earlier", "later"):
            review.step("chat", 1 if word == "later" else -1)
        elif word in ("mine", "mine on", "mine off"):
            self.mine(word.removeprefix("mine").strip())
        elif word in names:
            self.go_to(word)
        else:
            review.speak_now(USAGE)

    def mine(self, word: str) -> None:
        """/buffer mine on or off: whether what you send is in the chat and private buffers
        too, as the box in Settings does; /buffer mine says which."""
        saved = not word or self.frame.change_settings(own_in_buffers=word == "on")
        on = self.frame.settings.own_in_buffers
        said = (
            "Your own messages are in the Chat and Private messages buffers"
            if on
            else "Your own messages are not in the reading buffers"
        )
        if on and word:
            said += ", from now on"
        self.frame.review.speak_now(said + "." + ("" if saved else " This could not be saved."))

    def go_to(self, buffer: str) -> None:
        review = self.frame.review
        said = self.describe(buffer)  # first, as going there makes nothing in it new
        review.open_buffer(buffer)
        review.last_step = "chat"
        review.speak_now(said)

    def describe(self, buffer: str) -> str:
        """ "Services, 2 new." or "Services, 5 messages." or "Services, empty." """
        review = self.frame.review
        new, count = review.new_in(buffer), len(review.places_in(buffer))
        if new:
            many = f"{new} new"
        elif count:
            many = f"{count} message{'s' if count != 1 else ''}"
        else:
            many = "empty"
        conn = self.frame.servers.active
        where = f" in {conn.channel}" if buffer == "chat" and conn is not None and conn.channel else ""
        return f"{BUFFERS[buffer]}{where}, {many}."

    def say_state(self) -> None:
        here = self.frame.review.buffer
        others = " ".join(self.describe(buffer) for buffer in BUFFERS if buffer != here)
        self.frame.review.speak_now(f"You are in {self.describe(here)} {others}")
