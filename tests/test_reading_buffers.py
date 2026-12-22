# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.49: the six reading buffers (/buffer), what is done with bots and services
(/bots), and copying and pasting with Control+1 to 0 (/repeat copy, /repeat paste)."""

from dataclasses import replace
from unittest import mock

import wx

import support  # a throwaway settings folder

from simple_irc.settings.key_bindings import DEFAULT_KEYS, refused
from simple_irc.settings.settings_store import DEFAULT_SETTINGS, settings_from_data
from simple_irc.ui import review_buffer
from simple_irc.ui.reading_buffers import READING_KEYS
from simple_irc.ui.settings_dialog import SettingsDialog
from test_window import WindowTestCase, settle


class BufferTestCase(WindowTestCase):
    def setUp(self):
        super().setUp()
        self.conn = self.sign_in()

    def choose(self, **changes):
        self.frame.settings = replace(self.frame.settings, **changes)

    def say(self, *lines):
        for line in lines:
            self.conn.handle_line(line)
        settle()

    def typed(self, text):
        self.frame.commands.handle(text)
        return self.speaker.spoken[-1]

    def kept(self, buffer):
        review = self.frame.review
        return [review.history[place] for place in review.places_in(buffer)]


class ReadingBufferTests(BufferTestCase):
    def test_each_message_is_in_its_buffer(self):
        self.say(
            ":carol!u@h PRIVMSG #test :a person",
            ":carol!u@h PRIVMSG #test :hi apple",
            ":carol!u@h PRIVMSG Apple :a secret",
            ":NickServ!u@h NOTICE Apple :a service",
            ":ChanServ!u@h PRIVMSG Apple :a service",
            ":helper!u@h NOTICE #test :a bot",
            ":idle!u@h PRIVMSG #idlerpg :a bot",
            "@bot :marked!u@h PRIVMSG #test :a bot",
            ":dave!u@h JOIN #test",
        )
        self.conn.switch_to("#test")
        self.assertEqual([t.rsplit(": ", 1)[-1] for t in self.kept("chat")[-2:]], ["a person", "hi apple"])
        self.assertTrue(self.kept("mentions")[-1].endswith("hi apple"))
        self.assertEqual(len(self.kept("private")), 1)
        self.assertTrue(self.kept("private")[0].endswith("a secret"))
        self.assertEqual([text.endswith("a service") for text in self.kept("services")], [True, True])
        self.assertEqual([text.endswith("a bot") for text in self.kept("bots")], [True, True, True])
        self.assertEqual(len(self.kept("members")), 1)
        self.assertIn("dave", self.kept("members")[0])

    def test_the_servers_lines_are_in_none(self):
        count = len(self.frame.review.history)
        self.say(":irc.example.com NOTICE Apple :from the server")
        self.assertEqual(len(self.frame.review.history), count)

    def test_coming_and_going(self):
        self.say(
            ":dave!u@h JOIN #test",
            ":dave!u@h NICK :david",
            ":david!u@h PART #test",
            ":erin!u@h JOIN #test",
            ":bob!u@h KICK #test erin :bye",
            ":frank!u@h JOIN #test",
            ":frank!u@h QUIT :gone",
        )
        who = self.frame.review.history_who
        places = self.frame.review.places_in("members")
        self.assertEqual(
            [who[place] for place in places], ["dave", "david", "david", "erin", "erin", "frank", "frank"]
        )
        self.typed("/buffer members")
        self.assertIn("frank", self.typed("/buffer earlier"))

    def test_hidden_joins_are_still_in_members(self):
        self.frame.show_message("dave joined.", False, hidden=True, who=("dave", ""), kind="members")
        self.assertEqual(self.kept("members")[-1], "dave joined.")
        self.assertNotIn("dave joined.", self.lines())

    def test_going_round(self):
        self.say(":NickServ!u@h NOTICE Apple :one", ":NickServ!u@h NOTICE Apple :two")
        said = [self.typed("/buffer next").split(",")[0] for _ in range(6)]
        self.assertEqual(
            said, ["Mentions", "Private messages", "Services", "Bots", "Members", "Chat in #test"]
        )
        self.assertEqual(self.typed("/buffer back").split(",")[0], "Members")

    def test_new_counts(self):
        self.typed("/buffer services")
        self.assertEqual(self.speaker.spoken[-1], "Services, empty.")
        self.assertEqual(self.typed("/buffer earlier"), "Nothing in Services yet.")
        self.typed("/buffer chat")
        self.say(":NickServ!u@h NOTICE Apple :one", ":NickServ!u@h NOTICE Apple :two")
        self.assertIn("Services, 2 new.", self.typed("/buffer"))
        self.assertEqual(self.typed("/buffer services"), "Services, 2 new.")
        self.typed("/buffer bots")
        self.assertEqual(self.typed("/buffer services"), "Services, 2 messages.")
        self.assertTrue(self.typed("/buffer").startswith("You are in Services, 2 messages. Chat in #test, "))

    def test_each_keeps_its_place(self):
        self.say(
            ":carol!u@h PRIVMSG #test :c1",
            ":carol!u@h PRIVMSG #test :c2",
            ":h!u@h NOTICE #test :b1",
            ":h!u@h NOTICE #test :b2",
        )
        self.typed("/buffer earlier")
        self.assertTrue(self.typed("/buffer earlier").endswith("c1"))
        self.typed("/buffer bots")
        self.assertTrue(self.typed("/buffer earlier").endswith("b2"))
        self.assertTrue(self.typed("/buffer earlier").endswith("b1"))
        self.assertTrue(self.typed("/buffer earlier").startswith("Oldest. "))
        self.typed("/buffer chat")
        self.assertTrue(self.typed("/buffer later").endswith("c2"))
        self.assertEqual(self.typed("/buffer later"), "End of messages.")
        self.typed("/buffer bots")
        self.assertTrue(self.typed("/buffer later").endswith("b2"))
        self.assertEqual(self.typed("/buffer later"), "End of Bots.")

    def test_every_reading_key_works_in_the_buffer(self):
        self.say(":h!u@h NOTICE #test :see https://bot.example.org", ":h!u@h NOTICE #test :last")
        self.typed("/buffer bots")
        self.assertTrue(self.typed("/linkback").endswith("bot.example.org"))
        self.assertTrue(self.typed("/newest").endswith("last"))
        self.assertTrue(self.typed("/repeat 2").endswith("bot.example.org"))

    def test_full_buffers_forget_their_own_oldest(self):
        """Talkative bots never push out what people said, and places stay on their message."""
        self.say(":carol!u@h PRIVMSG #test :c1", ":h!u@h NOTICE #test :b1", ":h!u@h NOTICE #test :b2")
        self.typed("/buffer earlier")
        self.typed("/buffer bots")
        self.typed("/buffer earlier")
        with mock.patch.object(review_buffer, "MAX_HISTORY", 2):
            self.say(":h!u@h NOTICE #test :b3")
        review = self.frame.review
        self.assertEqual([text[-2:] for text in self.kept("bots")], ["b2", "b3"])
        self.assertTrue(review.history[review.chat_pos or 0].endswith("b2"))
        self.typed("/buffer chat")
        self.assertTrue(review.history[review.chat_pos or 0].endswith("c1"))

    def test_usage(self):
        for wrong in ("/buffer sideways", "/buffer next now"):
            self.assertTrue(self.typed(wrong).startswith("Usage: "))

    def test_the_keys(self):
        keys = {key: command for key, command, _ in DEFAULT_KEYS}
        self.assertFalse({"Alt+PageUp", "Alt+PageDown"} & set(keys))  # Alt+Shift+Left and Right do it
        wanted = {"Home": "back", "End": "next"}
        for key, word in wanted.items():
            self.assertEqual(keys["Alt+" + key], "/buffer " + word)
            self.assertIsNone(refused("Alt+" + key))


class OwnMessageTests(BufferTestCase):
    """Your own messages in the chat and private buffers, if you chose that."""

    def own(self, buffer):
        return [text.removeprefix("Local, ") for text in self.kept(buffer) if "You" in text]

    def test_off_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.own_in_buffers)
        self.conn.switch_to("#test")
        self.conn.show_own("You: hi", "#test")
        settle()
        self.assertEqual(self.own("chat"), [])

    def test_the_command(self):
        self.assertEqual(self.typed("/buffer mine"), "Your own messages are not in the reading buffers.")
        self.assertTrue(self.typed("/buffer mine on").endswith("buffers, from now on."))
        self.assertTrue(self.frame.settings.own_in_buffers)
        self.assertTrue(self.typed("/buffer mine").endswith("Private messages buffers."))
        self.typed("/buffer mine off")
        self.assertFalse(self.frame.settings.own_in_buffers)
        self.assertTrue(self.typed("/buffer mine sideways").startswith("Usage: "))

    def test_beside_what_people_say(self):
        self.choose(own_in_buffers=True)
        self.conn.switch_to("#test")
        self.say(":carol!u@h PRIVMSG #test :question")
        self.typed("/buffer mentions")
        self.conn.show_own("You: my answer", "#test")
        self.conn.show_own("You to carol: psst", "carol")
        self.conn.show_own("You to NickServ: identify secret", "NickServ")
        settle()
        self.assertEqual(self.own("chat"), ["You: my answer"])
        self.assertEqual(self.own("private"), ["You to carol: psst"])
        for buffer in ("mentions", "services", "bots", "members"):
            self.assertEqual(self.own(buffer), [])
        self.assertNotIn("new", self.typed("/buffer private"), "yours are not new to you")
        self.assertEqual(self.typed("/buffer earlier"), "Local, You to carol: psst")
        self.typed("/usethis")
        self.assertEqual(self.frame.input_box.GetValue(), "psst")
        self.typed("/buffer chat")
        self.assertEqual(self.typed("/buffer earlier"), "Local, You: my answer")
        self.assertEqual(self.typed("/answerthis"), "That is your own message.")
        self.assertEqual(self.typed("/repeat 1"), "Local, You: my answer")
        self.assertTrue(self.typed("/repeat 2").endswith("question"))
        self.typed("/repeat paste 1")
        self.assertEqual(self.frame.input_box.GetValue(), "my answer")
        self.typed("/mark")
        self.typed("/buffer bots")
        self.assertEqual(self.typed("/gomark"), "Chat. Local, You: my answer")
        self.choose(own_in_buffers=False)
        self.assertEqual(self.own("chat"), [])
        self.assertTrue(self.typed("/repeat 1").endswith("question"), "Control+1 is for other people")

    def test_as_the_server_sends_them_back(self):
        """With echo-message, yours are shown when they come back: the number row has them too."""
        self.choose(own_in_buffers=True, echo_messages=True)
        self.say(":srv CAP Apple ACK :echo-message")
        self.assertTrue(self.conn.echoing())
        self.conn.switch_to("#test")
        self.say(":carol!u@h PRIVMSG #test :question")
        self.say(f":{self.conn.nick}!u@h PRIVMSG #test :my answer")
        self.assertEqual(self.typed("/repeat 1"), "Local, You: my answer")
        self.typed("/buffer private")
        self.say(f":{self.conn.nick}!u@h PRIVMSG carol :psst")
        self.assertEqual(self.typed("/repeat 1"), "Local, You to carol: psst")


class RepeatTests(BufferTestCase):
    def setUp(self):
        super().setUp()
        self.say(":carol!u@h PRIVMSG #test :older", ":carol!u@h PRIVMSG #test :newest one")
        self.copied = []
        patch = mock.patch.object(self.frame.review, "copy_text", self.copied.append)
        patch.start()
        self.addCleanup(patch.stop)

    def press(self, command, *times):
        for when in times:
            with mock.patch.object(review_buffer.time, "monotonic", return_value=when):
                self.frame.commands.handle(command)

    def test_the_commands(self):
        self.typed("/repeat copy 2")
        self.assertTrue(self.copied[-1].endswith("carol: older"))
        self.typed("/repeat copy mention")
        self.assertTrue(self.copied[-1].endswith("apple"))
        self.typed("/repeat paste 1")
        self.assertEqual(self.frame.input_box.GetValue(), "newest one")

    def test_number_and_mention_repeats_follow_the_server_switch(self):
        other = self.frame.servers.connections[1]
        other.channel = "#room"
        self.frame.review.record(
            "Other: target mention", True, True, who="Other", where=(other, "#room"), kind="channel"
        )
        self.frame.review.record(
            "Local: old mention", True, True, who="Local", where=(self.conn, "#test"), kind="channel"
        )
        self.frame.review.open_buffer("mentions")

        self.frame.servers.set_active(other)

        self.assertEqual(self.frame.review.buffer, "chat")
        self.assertEqual(self.typed("/repeat 1"), "Other: target mention")
        self.assertEqual(self.typed("/repeat mention"), "Other: target mention")

    def test_off_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.repeat_copies)
        self.press("/repeat 1", 10.0, 10.2, 10.4)
        self.assertEqual(self.copied, [])
        self.assertEqual(self.frame.input_box.GetValue(), "")

    def test_twice_copies_and_three_times_pastes(self):
        self.choose(repeat_copies=True)
        self.press("/repeat 1", 10.0)
        self.assertEqual(self.copied, [])
        self.say(":bob!u@h PRIVMSG #test :just came")
        self.press("/repeat 1", 10.3)
        self.assertTrue(self.copied[-1].endswith("newest one"), "the one the first press read")
        self.press("/repeat 1", 10.6)
        self.assertEqual(self.frame.input_box.GetValue(), "newest one")

    def test_slow_held_or_different_keys_only_read(self):
        self.choose(repeat_copies=True)
        self.press("/repeat 1", 10.0, 11.0, 11.03, 11.06)
        self.press("/repeat 2", 11.2)
        self.press("/repeat 1", 11.4)
        self.assertEqual(self.copied, [])


class BotTests(BufferTestCase):
    def assert_nowhere_else(self, words):
        """Release 9.48.2: not in the list, any window, or any other reading key's lines."""
        frame, review = self.frame, self.frame.review
        windows = [frame.buffers.all, *frame.buffers.others.values()]
        unread = [
            line for conn in frame.connections for lines in conn.unread_lines.values() for line in lines
        ]
        places = {
            "list": frame.messages.GetStrings(),
            "windows": [line for window in windows for line in window.lines],
            "all": review.all_lines,
            "chat": self.kept("chat"),
            "mentions": self.kept("mentions") + review.mentions,
            "missed": [line.shown for line in frame.missed.lines],
            "peek": [line for lines in frame.peek.recent.values() for line in lines],
            "unread": unread,
        }
        for name, lines in places.items():
            self.assertFalse([line for line in lines if words in line], name)

    def test_nowhere_else(self):
        self.typed("/bots on")
        self.conn.unread.clear()
        self.say(
            ":idle!u@h PRIVMSG #idlerpg :Apple has reached level 41",
            "@bot :marked!u@h PRIVMSG Apple :level 42",
            ":NickServ!u@h NOTICE Apple :level 43",
            "@bot :marked!u@h PRIVMSG #test :\x01ACTION gains level 44\x01",
        )
        self.assertEqual((len(self.kept("bots")), len(self.kept("services"))), (3, 1))
        for number in range(41, 45):
            self.assert_nowhere_else(f"level {number}")
        self.assertEqual(self.conn.unread, {})
        self.assertNotIn("idlerpg", str(list(self.frame.buffers.others)))
        self.typed("/bots off")
        self.say(":idle!u@h PRIVMSG #idlerpg :Apple has reached level 45")
        self.assertIn("level 45", self.frame.review.all_lines[-1])
        self.assertIn("level 45", self.frame.missed.lines[-1].shown)
        self.assertIn("#idlerpg", self.conn.unread)

    def test_off_at_first(self):
        self.assertFalse(DEFAULT_SETTINGS.bot_buffer)
        self.say(":helper!u@h NOTICE #test :a notice")
        self.assertTrue(self.frame.review.all_lines[-1].endswith("Notice from helper: a notice"))
        self.assertTrue(self.kept("bots")[-1].endswith("Notice from helper: a notice"))

    def test_the_settings_file(self):
        self.assertEqual(settings_from_data({}).bot_names, ("#idlerpg",))
        self.assertEqual(settings_from_data({"bot_names": []}).bot_names, ())
        self.assertEqual(settings_from_data({"bot_names": ["a", "A", 3]}).bot_names, ("a",))

    def test_a_mention_from_a_bot_is_still_spoken(self):
        self.choose(bot_buffer=True, bot_quiet=True)
        self.say(":idle!u@h PRIVMSG #idlerpg :Apple has reached level 5")
        self.assertIn("level 5", self.kept("bots")[-1])
        self.assertIn("level 5", self.speaker.spoken[-1])

    def test_quiet(self):
        self.say(":idle!u@h PRIVMSG #idlerpg :bob has reached level 5")
        self.assertIn("level 5", self.speaker.spoken[-1])
        self.assertIn("not spoken", self.typed("/bots quiet"))
        count = len(self.speaker.spoken)
        with mock.patch.object(self.frame, "play_sound") as sound:
            self.say(":idle!u@h PRIVMSG #idlerpg :level 6", ":helper!u@h NOTICE #test :hi")
        sound.assert_not_called()
        self.assertEqual(len(self.speaker.spoken), count)
        self.assertEqual(len(self.kept("bots")), 3)
        self.say(":NickServ!u@h NOTICE Apple :Wrong password")  # to you alone: still said
        self.assertIn("Wrong password", self.speaker.spoken[-1])
        self.typed("/bots aloud")
        self.say(":idle!u@h PRIVMSG #idlerpg :level 7")
        self.assertIn("level 7", self.speaker.spoken[-1])

    def test_names_and_state(self):
        self.assertIn("helper go in the bots buffer.", self.typed("/bots add helper"))
        self.assertEqual(self.frame.settings.bot_names, ("#idlerpg", "helper"))
        self.assertIn("only in their reading buffers", self.typed("/bots on"))
        self.typed("/bots add HELPER")
        self.assertEqual(self.frame.settings.bot_names, ("#idlerpg", "helper"))
        self.assertIn("only in their own reading buffers, and are spoken", self.typed("/bots"))
        self.typed("/bots remove Helper")
        self.typed("/bots remove #idlerpg")
        self.assertEqual(self.frame.settings.bot_names, ())
        self.assertIn("nobody", self.typed("/bots"))
        self.assertEqual(self.typed("/bots remove bob"), "bob was not on the list.")
        for wrong in ("/bots sideways", "/bots add", "/bots on now", "/bots back"):
            self.assertTrue(self.typed(wrong).startswith("Usage: "))
        self.typed("/bots off")
        self.assertFalse(self.frame.settings.bot_buffer)

    def press(self, code, keys):
        """Press an arrow, and say what it stepped through: "all", "chat", or None."""
        event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
        event.SetKeyCode(code)
        event.SetControlDown(support.MAC or keys == "ctrl")
        event.SetAltDown(support.MAC or keys == "alt+shift")
        event.SetShiftDown((keys == "ctrl") if support.MAC else (keys == "alt+shift"))
        with (
            mock.patch.object(self.frame.review, "step") as step,
            mock.patch.object(self.frame.review, "follow") as follow,
        ):
            self.frame.review.on_key(event)
        if follow.called:
            return "follow"
        return step.call_args.args if step.called else None

    def test_which_keys_read_the_buffer(self):
        """Release 9.49.1: /buffer keys, and what each key then does."""
        up, left = (wx.WXK_UP, "ctrl"), (wx.WXK_LEFT, "alt+shift")
        for word, up_does, left_does, numbers in (
            ("updown", "chat", None, False),
            ("leftright", None, "chat", False),
            ("numbers", None, None, True),
            ("all", "chat", "chat", True),
            ("none", None, None, False),
            ("usual", "all", "chat", True),
        ):
            with self.subTest(word):
                with mock.patch.object(self.frame.shortcuts, "apply") as applied:
                    said = self.typed(f"/buffer keys {word}")
                applied.assert_called_once_with()
                self.assertEqual(self.typed("/buffer keys"), said)
                self.assertEqual(self.press(*up), (up_does, -1) if up_does else None)
                self.assertEqual(self.press(*left), (left_does, -1) if left_does else None)
                self.assertEqual(self.frame.settings.repeat_shortcuts, numbers)
                follows = "follow" if up_does or left_does else None
                self.assertEqual(self.press(wx.WXK_UP, "alt+shift"), follows)
                self.assertEqual("read everything printed" in said, up_does == "all")
        self.assertEqual(self.frame.settings, replace(self.frame.settings, **READING_KEYS["usual"][1]))
        for wrong in ("/buffer keys sideways", "/buffer usual", "/buffer keysall"):
            self.assertTrue(self.typed(wrong).startswith("Usage: "), wrong)

    def test_up_and_down_without_everything_printed(self):
        self.choose(review_buffer=False)
        self.assertIsNone(self.press(wx.WXK_UP, "ctrl"))
        self.typed("/buffer keys updown")
        self.assertEqual(self.press(wx.WXK_DOWN, "ctrl"), ("chat", 1))

    def test_the_keys_box(self):
        for index, (_, switches) in enumerate(READING_KEYS.values()):
            dialog = SettingsDialog(self.frame, replace(self.frame.settings, **switches))
            try:
                self.assertEqual(dialog.buffer_keys_choice.GetSelection(), index)
            finally:
                dialog.Destroy()
        self.assertEqual(
            {name: getattr(DEFAULT_SETTINGS, name) for name in READING_KEYS["usual"][1]},
            READING_KEYS["usual"][1],
            "as it always was, at first",
        )

    def test_the_keys_box_switches_the_others_off(self):
        """Release 9.49.4: "Only the number row" used to leave Control+Up and Down on."""
        words = list(READING_KEYS)
        for before in (True, False):
            self.choose(review_buffer=before)
            dialog = SettingsDialog(self.frame, self.frame.settings)

            def pick(word, dialog=dialog):
                dialog.buffer_keys_choice.SetSelection(words.index(word))
                event = wx.CommandEvent(wx.EVT_CHOICE.typeId, dialog.buffer_keys_choice.GetId())
                dialog.buffer_keys_choice.GetEventHandler().ProcessEvent(event)
                return dialog.review_box.GetValue()

            try:
                for word in ("leftright", "numbers", "none"):
                    self.assertFalse(pick(word), word)
                self.assertEqual(pick("all"), before)
                self.assertEqual(pick("usual"), before, "back where it started")
            finally:
                dialog.Destroy()

    def test_settings_opens_on_a_tab(self):
        for typed, tab in (("buffers", "Buffers"), ("  Speech ", "Speech"), ("reading", "Reading keys")):
            with mock.patch.object(self.frame, "open_settings") as opened:
                self.frame.commands.handle(f"/settings {typed}")
            opened.assert_called_once_with(tab=tab)
        with mock.patch.object(self.frame, "open_settings") as opened:
            self.assertIn("no settings tab called pickles", self.typed("/settings pickles"))
            opened.assert_not_called()
            self.frame.commands.handle("/settings")
            opened.assert_called_once_with(tab="")
        dialog = SettingsDialog(self.frame, self.frame.settings)
        try:
            with mock.patch.object(dialog.buffer_keys_choice, "SetFocus") as focused:
                dialog.show_tab("Buffers")
            self.assertEqual(dialog.notebook.GetPageText(dialog.notebook.GetSelection()), "Buffers")
            focused.assert_called_once_with()
        finally:
            dialog.Destroy()

    def test_the_settings_boxes(self):
        settings = replace(
            self.frame.settings, bot_buffer=True, bot_quiet=True, bot_names=("a", "#b"), repeat_copies=True
        )
        settings = replace(settings, own_in_buffers=True, review_buffer=False)
        dialog = SettingsDialog(self.frame, settings)
        try:
            found = dialog.get_settings()
            self.assertEqual((found.bot_buffer, found.bot_quiet, found.bot_names), (True, True, ("a", "#b")))
            self.assertTrue(found.repeat_copies)
            self.assertTrue(found.own_in_buffers)
            self.assertTrue(dialog.buffer_keys_choice.IsEnabled(), "its keys do not need Control+Up and Down")
            dialog.bot_buffer_box.SetValue(False)
            dialog.bot_names_box.SetValue("")
            dialog.repeat_copies_box.SetValue(False)
            found = dialog.get_settings()
            self.assertEqual((found.bot_buffer, found.bot_names, found.repeat_copies), (False, (), False))
        finally:
            dialog.Destroy()
