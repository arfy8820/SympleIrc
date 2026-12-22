# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 1.0: the first run asks for your nickname (first_run.py), the nickname
check, and the USER line made from the nickname. Release 9.59: adding your own
server the first time, and starting with none."""

import os
import tempfile
import unittest
from unittest import mock

import wx

import support  # noqa: F401  (sets up a test settings folder)

from simple_irc.protocol.irc_protocol import nick_problem, user_line
from simple_irc.settings import settings_store
from simple_irc.settings.networks import NETWORKS
from simple_irc.settings.settings_store import (
    read_settings,
    validate_profile,
)
from simple_irc.ui import first_run, network_choice
from simple_irc.ui.server_dialog import ServerDialog

APP = wx.App.Get() or wx.App()


class NickTests(unittest.TestCase):
    def test_good_nicknames(self):
        for nick in ("Apple", "a", "[away]", "x_y-2", "Guest1234", "`^{}|\\"):
            with self.subTest(nick):
                self.assertEqual(nick_problem(nick), "")

    def test_bad_nicknames(self):
        for nick in ("", "a b", "2fast", "-dash", "bad!", "é", "a" * 31, "a,b", "a:b"):
            with self.subTest(nick):
                self.assertNotEqual(nick_problem(nick), "")

    def test_server_window_uses_the_check(self):
        boxes = {"name": "Libera", "server": "irc.libera.chat", "port": "6697", "nick": "2fast"}
        profile, problem, box = validate_profile(boxes, [])
        self.assertIsNone(profile)
        self.assertEqual(box, "nick")
        self.assertIn("cannot start with a digit", problem or "")

    def test_user_line(self):
        self.assertEqual(user_line("Apple"), "USER apple 0 * :Apple")
        self.assertEqual(user_line("[Lisa_99]"), "USER lisa99 0 * :[Lisa_99]")
        self.assertEqual(user_line("Averyveryverylongname"), "USER averyveryv 0 * :Averyveryverylongname")
        self.assertEqual(user_line("[]"), "USER user 0 * :[]")


class FakeDialog:
    """Stands in for wx.TextEntryDialog: answers from a list, (button, text)."""

    answers: list[tuple[int, str]] = []
    questions: list[str] = []

    def __init__(self, parent, question, title, value):
        FakeDialog.questions.append(question)
        self.button, self.text = FakeDialog.answers.pop(0)

    def ShowModal(self):
        return self.button

    def GetValue(self):
        return self.text

    def Destroy(self):
        pass


class FakeChoice:
    """Stands in for wx.SingleChoiceDialog: answers (button, index), or cancels."""

    answer: tuple[int, int] = (wx.ID_CANCEL, 0)
    then: list[tuple[int, int]] = []  # the answers after that
    shown = 0
    first_chosen = -1
    choices: list[str] = []

    def __init__(self, parent, question, title, choices):
        FakeChoice.choices = choices
        self.chosen = -1

    def SetSelection(self, index):
        self.chosen = FakeChoice.first_chosen = index

    def ShowModal(self):
        button, index = FakeChoice.answer
        FakeChoice.shown += 1
        if FakeChoice.then:
            FakeChoice.answer = FakeChoice.then.pop(0)
        if button == wx.ID_OK:
            self.chosen = index
        return button

    def GetSelection(self):
        return self.chosen

    def Destroy(self):
        pass


class FirstRunTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp(prefix="firstrun-", dir=support.TEST_APPDATA)
        patcher = mock.patch.dict(os.environ, {"APPDATA": folder})
        patcher.start()
        self.addCleanup(patcher.stop)
        dialog = mock.patch.object(first_run.wx, "TextEntryDialog", FakeDialog)
        dialog.start()
        self.addCleanup(dialog.stop)
        choice = mock.patch.object(network_choice.wx, "SingleChoiceDialog", FakeChoice)
        choice.start()
        self.addCleanup(choice.stop)
        FakeDialog.questions = []
        FakeChoice.answer = (wx.ID_CANCEL, 0)
        FakeChoice.then = []
        FakeChoice.shown = 0

    def answer(self, *answers):
        FakeDialog.answers = list(answers)

    def test_first_run_only_until_saved(self):
        self.assertTrue(settings_store.is_first_run())
        self.answer((wx.ID_OK, "Lisa"))
        self.assertEqual(first_run.welcome(), "Lisa")
        self.assertFalse(settings_store.is_first_run())
        settings, _ = read_settings()
        self.assertEqual(settings.servers, (), "cancelled: no server is chosen for you")
        self.assertEqual(settings.first_nick, "Lisa", "kept for when you add one")

    def own_server(self, *windows):
        """Choose "Add your own server". Each of windows is what happens in the Add server
        window: None cancels it, or an address to type. Gives the windows' nicknames."""
        FakeChoice.answer = (wx.ID_OK, 0)
        left = list(windows)
        nicks = []

        def show(dialog):
            nicks.append(dialog.nick_box.GetValue())
            self.assertEqual((dialog.name_box.GetValue(), dialog.server_box.GetValue()), ("", ""))
            address = left.pop(0)
            if address is None:
                return wx.ID_CANCEL
            dialog.name_box.SetValue("Stormux")
            dialog.server_box.SetValue(address)
            dialog.on_ok(mock.Mock())
            return wx.ID_OK

        self.answer((wx.ID_OK, "Lisa"))
        with mock.patch.object(ServerDialog, "ShowModal", show), mock.patch.object(ServerDialog, "EndModal"):
            first_run.welcome()
        return nicks

    def test_your_own_server(self):
        self.assertEqual(self.own_server("irc.example.org"), ["Lisa"])
        self.assertEqual(FakeChoice.choices[0], network_choice.OWN)
        self.assertEqual(FakeChoice.first_chosen, 0, "adding your own is what is chosen at first")
        (server,) = read_settings()[0].servers
        self.assertEqual((server.name, server.server, server.nick), ("Stormux", "irc.example.org", "Lisa"))
        self.assertEqual(server.channels, "")
        self.assertTrue(server.id)

    def test_cancelling_your_own_goes_back_to_the_list(self):
        FakeChoice.then = [(wx.ID_OK, 0)]
        self.assertEqual(self.own_server(None, "irc.example.org"), ["Lisa", "Lisa"])
        self.assertEqual(FakeChoice.shown, 2)
        self.assertEqual(len(read_settings()[0].servers), 1)

    def test_choosing_a_network_and_its_channel(self):
        oftc = [n.name for n in NETWORKS].index("OFTC") + 1  # after "Add your own server"
        FakeChoice.answer = (wx.ID_OK, oftc)
        self.answer((wx.ID_OK, "Lisa"), (wx.ID_OK, "#oftc"))
        first_run.welcome()
        self.assertTrue(FakeChoice.choices[1].startswith("Libera.Chat: "))
        self.assertIn("#oftc is OFTC's own channel", FakeDialog.questions[1])
        server = read_settings()[0].servers[0]
        self.assertEqual(
            (server.name, server.server, server.port, server.nick, server.channels),
            ("OFTC", "irc.oftc.net", 6697, "Lisa", "#oftc"),
        )
        self.assertTrue(server.autoconnect)

    def test_no_channel(self):
        for answer in ((wx.ID_OK, "  "), (wx.ID_CANCEL, "#libera")):
            with self.subTest(answer):
                FakeChoice.answer = (wx.ID_OK, 0)
                self.answer(answer)
                self.assertEqual(network_choice.ask_channel(None, NETWORKS[0]), "")

    def test_a_channel_is_tidied(self):
        self.answer((wx.ID_OK, "libera, python"))
        self.assertEqual(network_choice.ask_channel(None, NETWORKS[0]), "#libera, #python")

    def test_bad_nickname_asks_again_saying_why(self):
        self.answer((wx.ID_OK, "2fast"), (wx.ID_OK, " Lisa "))
        self.assertEqual(first_run.ask_nickname(), "Lisa")
        self.assertEqual(len(FakeDialog.questions), 2)
        self.assertTrue(FakeDialog.questions[1].startswith("A nickname can use letters"))

    def test_cancel_or_blank_gives_a_guest(self):
        for answer in ((wx.ID_CANCEL, "Lisa"), (wx.ID_OK, "  ")):
            with self.subTest(answer):
                self.answer(answer)
                nick = first_run.ask_nickname()
                self.assertRegex(nick, r"^Guest\d{4}$")
                self.assertEqual(nick_problem(nick), "")


if __name__ == "__main__":
    unittest.main()
