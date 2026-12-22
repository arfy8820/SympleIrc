# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The real window, built hidden, with every typed command, keyboard shortcut,
menu item and box pushed through the path you would use. This is what the
real-window audits did by hand.

Nothing reaches outside: there is no network (connections only record what
they would send), nothing is spoken, no sound plays, the clipboard, browser
and Explorer are left alone, and a window that would wait for you is answered
straight away. Anything that raises, or writes an error to the log, fails."""

import gc
import logging
import os
import sys
import tempfile
import unittest
from dataclasses import fields, replace
from unittest import mock

import wx

import support
from support import RecordingConnection, make_profile

from simple_irc import app_info
from simple_irc.protocol.links import LinkRecord
from simple_irc.settings import settings_store
from simple_irc.settings.key_bindings import DEFAULT_KEYS
from simple_irc.settings.settings_store import DEFAULT_SETTINGS, ServerProfile, Settings, validate_profile
from simple_irc.ui import (
    links_support,
    main_window,
    saved_window,
    servers_support,
    sounds,
    speech,
    typed_commands,
)
from simple_irc.ui.links_dialog import LinksDialog
from simple_irc.ui.names_dialog import NamesDialog
from simple_irc.ui.server_dialog import ServerDialog
from simple_irc.ui.settings_dialog import TABS, SettingsDialog

APP = wx.GetApp() or wx.App()


class WindowConnection(RecordingConnection):
    """A connection that never touches the network."""

    def start(self) -> None:
        self.add_message("(started)")

    def stop(self) -> None:  # pyright: ignore[reportIncompatibleMethodOverride]
        self.add_message("(stopped)")


class PretendClipboard:
    """Whatever the program copies goes to the test's own list, never to your real
    clipboard, and your real clipboard is never read."""

    def __init__(self, copied: list[str]) -> None:
        self.copied = copied

    def Open(self) -> bool:  # noqa: N802 (wx's own names)
        return True

    def Close(self) -> None:  # noqa: N802
        pass

    def Flush(self) -> bool:  # noqa: N802
        return True

    def SetData(self, data: wx.TextDataObject) -> bool:  # noqa: N802
        self.copied.append(data.GetText())
        return True

    def GetData(self, data: wx.TextDataObject) -> bool:  # noqa: N802
        return False


class FakeSpeaker:
    name = "test speech"

    def __init__(self) -> None:
        self.spoken: list[str] = []

    def speak(self, text: str, interrupt: bool = False) -> None:
        self.spoken.append(text)

    def output(self, text: str, interrupt: bool = False) -> None:
        """Speech and braille (release 2.11)."""
        self.spoken.append(text)
        self.brailled = [*getattr(self, "brailled", []), text]


class ErrorLog(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.ERROR)
        self.records: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(self.format(record))


def settle() -> None:
    """Let the window catch up with everything waiting for it (wx.CallAfter)."""
    for _ in range(3):
        APP.ProcessPendingEvents()
        wx.YieldIfNeeded()


def alt_key(label: str) -> str | None:
    """The letter after a single &, which Alt plus that letter goes to."""
    i = label.replace("&&", "").find("&")
    return label.replace("&&", "")[i + 1].lower() if i >= 0 else None


def press(button: wx.Window) -> None:
    event = wx.CommandEvent(wx.wxEVT_BUTTON, button.GetId())
    event.SetEventObject(button)
    button.GetEventHandler().ProcessEvent(event)


def all_children(window: wx.Window) -> list[wx.Window]:
    found = []
    for child in window.GetChildren():
        found.append(child)
        if not isinstance(child, wx.SpinCtrl):  # Cocoa exposes the spin control’s editing field as a child
            found.extend(all_children(child))
    return found


class WindowTestCase(unittest.TestCase):
    """Builds a fresh hidden window for each test, with two servers set up."""

    settings_changes: dict[str, object] = {}  # settings a test class wants different

    def setUp(self):
        folder = tempfile.mkdtemp(prefix="window-", dir=support.TEST_APPDATA)
        scripts = os.path.join(folder, "SimpleIRC", "scripts")
        os.makedirs(scripts)
        with open(os.path.join(scripts, "hi.mrc"), "w", encoding="utf-8") as handle:
            handle.write("alias hi echo script alias works\nalias rawtest raw PING :fromscript\n")

        self.saved: list[Settings] = []
        self.copied: list[str] = []
        self.opened: list[str] = []
        self.shown: list[str] = []
        self.speaker = FakeSpeaker()
        self.previews = []  # voices tried with the Speech tab's button (release 2.11)
        self.errors = ErrorLog()
        logging.getLogger().addHandler(self.errors)
        self.addCleanup(logging.getLogger().removeHandler, self.errors)
        self.raised: list[str] = []

        servers = (
            make_profile(name="Local", server="127.0.0.1", autoconnect=False, channels="#test", id="loc1"),
            make_profile(name="Other", server="irc.other.net", autoconnect=False, id="oth1"),
        )
        # Scripts are off at first since 9.35; the window tests run the test script (hi.mrc).
        changes = {"scripts": True, **self.settings_changes}
        settings = replace(DEFAULT_SETTINGS, servers=servers, sounds=False, show_times=True, **changes)

        def copy(text):
            self.copied.append(text)
            return True

        def save(new):
            self.saved.append(new)
            return True

        patches = [
            mock.patch.dict(os.environ, {"APPDATA": folder}),
            mock.patch.object(main_window, "read_settings", return_value=(settings, None)),
            mock.patch.object(main_window, "save_settings", side_effect=save),
            mock.patch.object(servers_support, "ServerConnection", WindowConnection),
            mock.patch.object(speech, "SPEAKER", self.speaker),
            # The first show on macOS also tries to initialise speech.
            mock.patch.object(speech, "initialise"),
            # Never the real screen reader or system voices.
            mock.patch.object(speech, "use", side_effect=self.use_speech),
            mock.patch.object(
                speech, "voice_names", lambda choice: ["Zira", "David"] if choice in speech.ENGINES else []
            ),
            mock.patch.object(speech, "preview", side_effect=lambda *args: self.previews.append(args) or ""),
            mock.patch.object(sounds, "available", return_value=False),
            mock.patch.object(sounds, "play_mac"),
            mock.patch.object(wx, "TheClipboard", PretendClipboard(self.copied)),
            mock.patch.object(links_support, "copy_to_clipboard", side_effect=copy),
            mock.patch.object(typed_commands, "copy_to_clipboard", side_effect=copy),
            mock.patch.object(saved_window, "copy_to_clipboard", side_effect=copy),
            mock.patch("webbrowser.open", side_effect=lambda url: self.opened.append(url)),
            *[
                mock.patch(
                    f"simple_irc.ui.{module}.open_folder",
                    side_effect=lambda path: self.opened.append(str(path)),
                )
                for module in ("finding_support", "scripts_support", "sound_support", "typed_commands")
            ],
            mock.patch("wx.MessageBox", side_effect=self.message_box),
            mock.patch.object(sys, "excepthook", lambda *info: self.raised.append(repr(info[1]))),
            mock.patch.object(wx.Dialog, "EndModal", lambda dialog, code: setattr(dialog, "ended", code)),
        ]
        for cls in (wx.Dialog, wx.TextEntryDialog, wx.MessageDialog, wx.FileDialog, wx.SingleChoiceDialog):
            patches.append(mock.patch.object(cls, "ShowModal", lambda dialog: self.show_modal(dialog)))
        for patch in patches:
            self.enterContext(patch)

        self.frame = main_window.MainFrame()
        self.closed = False
        settle()

    def tearDown(self):
        if not self.closed:
            self.frame.Close()
            settle()
        # Clean up the closed window's leftovers now, while it is safe, rather than
        # at a random moment in a later test: that once crashed the tests (release 3.50).
        gc.collect()
        settle()
        self.assertEqual(self.raised, [], "something raised inside the window")
        self.assertEqual(self.errors.records, [], "something wrote an error to the log")

    def use_speech(self, settings):
        self.speech_used = [*getattr(self, "speech_used", []), settings.speak_with]
        return f"Speaking with {settings.speak_with}."

    # ---- answering windows that would wait for you ---------------------------------

    def show_modal(self, dialog):
        """Instead of waiting, answer the way a person might."""
        name = type(dialog).__name__
        self.shown.append(name)
        if isinstance(dialog, LinksDialog):
            press(dialog.copy_button)
            return getattr(dialog, "ended", wx.ID_CANCEL)
        if isinstance(dialog, NamesDialog):
            press(dialog.insert_button)
            return getattr(dialog, "ended", wx.ID_CANCEL)
        if isinstance(dialog, wx.TextEntryDialog):
            dialog.SetValue("script alias")
            return wx.ID_OK
        if isinstance(dialog, SettingsDialog):
            return wx.ID_OK
        return wx.ID_CANCEL

    def message_box(self, message, caption="", style=0, parent=None):
        self.shown.append("MessageBox: " + caption)
        return wx.YES

    # ---- helpers -------------------------------------------------------------------

    def lines(self):
        listbox = self.frame.messages
        return [listbox.GetString(i) for i in range(listbox.GetCount())]

    def sign_in(self) -> WindowConnection:
        """Make the active server look connected and in #test, with a link posted."""
        conn = self.frame.servers.active
        assert isinstance(conn, WindowConnection)
        for line in (
            ":srv 001 Apple :Welcome",
            ":Apple!u@h JOIN #test",
            ":srv 353 Apple = #test :Apple @bob +carol",
            ":srv 366 Apple #test :End",
            ":bob!u@h PRIVMSG #test :see https://example.com apple",
            ":bob!u@h PRIVMSG #other :hello there",
        ):
            conn.handle_line(line)
        settle()
        return conn


class CommandTests(WindowTestCase):
    def test_every_command_runs_with_every_kind_of_argument(self):
        self.sign_in()
        arguments = [
            "",
            "x",
            "#test",
            "bob hello there",
            "Local",
            "1",
            "off",
            "forget hi",
            "\U0001f600 \u202e",
        ]
        for command in sorted(support.typed_command_names() - {"quit"}):
            for argument in arguments:
                before = len(self.lines())
                with self.subTest(command=command, argument=argument):
                    self.frame.commands.handle(f"/{command} {argument}".strip())
                    settle()
                    new = self.lines()[before:]
                    self.assertFalse(
                        [t for t in new if "Unknown command" in t], "a known command was not known"
                    )
                    self.assertEqual(self.raised, [])
                    self.assertEqual(self.errors.records, [])
            if command in ("server", "disconnect", "connect"):
                self.frame.servers.set_active(self.frame.servers.connections[0])

    def test_sharing_a_link_leaves_your_clipboard_alone(self):
        self.sign_in()
        self.frame.commands.handle("/sharelink")
        settle()
        self.assertEqual(self.copied, ["ircs://127.0.0.1:6697/#test"])

    def test_unknown_commands_are_said_to_be_unknown(self):
        self.frame.commands.handle("/nosuchcommand")
        settle()
        self.assertIn("Unknown command", self.lines()[-1])

    def test_typing_a_message_sends_it(self):
        conn = self.sign_in()
        self.frame.input_box.SetValue("plain chat line")
        self.frame.commands.on_enter(None)  # pyright: ignore[reportArgumentType]
        settle()
        self.assertIn("PRIVMSG #test :plain chat line", conn.sent)
        self.assertEqual(self.frame.input_box.GetValue(), "")

    def test_script_alias_and_its_raw_line(self):
        conn = self.sign_in()
        self.frame.commands.handle("/hi")
        self.frame.commands.handle("/rawtest")
        settle()
        self.assertTrue(any(t.endswith("script alias works") for t in self.lines()))
        self.assertIn("MessageBox: A script wants to send a raw line", self.shown)
        self.assertIn("PING :fromscript", conn.sent)
        self.assertEqual(self.saved[-1].scripts_raw_allowed, ("hi.mrc",))

    def test_quit_closes_the_window(self):
        self.frame.commands.handle("/quit")
        settle()
        self.closed = True


class ShortcutTests(WindowTestCase):
    def test_every_shortcut_is_bound_and_runs(self):
        self.sign_in()
        shortcuts = self.frame.shortcuts
        entries = shortcuts.always_entries + shortcuts.repeat_entries
        keys = [(e.GetFlags(), e.GetKeyCode()) for e in entries]
        self.assertEqual(len(keys), len(set(keys)), "two shortcuts use the same keys")
        for entry in entries:
            with self.subTest(key=entry.GetKeyCode(), flags=entry.GetFlags()):
                event = wx.CommandEvent(wx.wxEVT_MENU, entry.GetCommand())
                self.assertTrue(self.frame.ProcessEvent(event), "a shortcut reaches nothing")
                settle()
        # Control+L, Control+N and Control+F opened their windows, and what was
        # chosen in them was acted on.
        for name in ("LinksDialog", "NamesDialog", "TextEntryDialog"):
            self.assertIn(name, self.shown)
        self.assertIn("https://example.com", self.copied)
        # Control+Enter (/addline) kept the name the names window typed, to send with the next line.
        self.assertIn("bob", self.frame.input_box.GetValue() + " ".join(self.frame.several.kept))

    def test_settings_switch_the_repeat_shortcuts(self):
        frame = self.frame
        count = len(frame.shortcuts.always_entries) + len(frame.shortcuts.repeat_entries)
        with mock.patch.object(wx, "AcceleratorTable", wraps=wx.AcceleratorTable) as table:
            frame.settings = replace(frame.settings, repeat_shortcuts=False)
            frame.shortcuts.apply()
            frame.settings = replace(frame.settings, repeat_shortcuts=True)
            frame.shortcuts.apply()
        self.assertEqual([len(c.args[0]) for c in table.call_args_list][-2:], [count - 10, count])

    def test_review_keys_reach_the_review_buffer(self):
        self.sign_in()
        steps = [(code, "ctrl") for code in (wx.WXK_UP, wx.WXK_UP, wx.WXK_DOWN)]
        steps += [(code, "alt+shift") for code in (wx.WXK_LEFT, wx.WXK_RIGHT)]  # release 3.75
        for code, keys in steps:
            spoken = len(self.speaker.spoken)
            event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
            event.SetKeyCode(code)
            event.SetControlDown(support.MAC or keys == "ctrl")
            event.SetAltDown(support.MAC or keys == "alt+shift")
            event.SetShiftDown((keys == "ctrl") if support.MAC else (keys == "alt+shift"))
            with self.subTest(code=code):
                self.frame.ProcessEvent(event)
                settle()
                self.assertGreater(len(self.speaker.spoken), spoken, "the arrow key said nothing")

    def test_control_left_and_right_jump_by_word(self):
        """Release 3.75: Control+Left and Right are left to the typing box, to jump by word."""
        self.sign_in()
        for code in (wx.WXK_LEFT, wx.WXK_RIGHT):
            event = wx.KeyEvent(wx.wxEVT_CHAR_HOOK)
            event.SetKeyCode(code)
            event.SetControlDown(True)
            with mock.patch.object(self.frame.review, "step") as step:
                self.frame.review.on_key(event)
            step.assert_not_called()

    def test_typing_box_keys(self):
        self.sign_in()
        box = self.frame.input_box
        box.SetValue("first thing typed")
        self.frame.commands.on_enter(None)  # pyright: ignore[reportArgumentType]
        for code, expected in ((wx.WXK_UP, "first thing typed"), (wx.WXK_DOWN, "")):
            event = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
            event.SetKeyCode(code)
            event.SetEventObject(box)
            box.GetEventHandler().ProcessEvent(event)
            settle()
            self.assertEqual(box.GetValue(), expected)
        box.SetValue("bo")
        box.SetInsertionPointEnd()
        event = wx.KeyEvent(wx.wxEVT_KEY_DOWN)
        event.SetKeyCode(wx.WXK_TAB)
        event.SetEventObject(box)
        box.GetEventHandler().ProcessEvent(event)
        self.assertTrue(box.GetValue().startswith("bob"), "Tab did not finish the name")


class MenuAndBoxTests(WindowTestCase):
    def menu_items(self):
        bar = self.frame.GetMenuBar()
        for index in range(bar.GetMenuCount()):
            for item in bar.GetMenu(index).GetMenuItems():
                if not item.IsSeparator():
                    yield item

    def test_every_menu_item_is_bound_and_runs(self):
        items = [item for item in self.menu_items() if item.GetId() != wx.ID_EXIT]
        self.assertGreaterEqual(len(items), 3)
        for item in items:
            with self.subTest(item=item.GetItemLabel()):
                event = wx.CommandEvent(wx.wxEVT_MENU, item.GetId())
                self.assertTrue(self.frame.ProcessEvent(event), "a menu item reaches nothing")
                settle()
        self.assertIn("SettingsDialog", self.shown)
        self.assertTrue(any(path.endswith("scripts") for path in self.opened))
        self.assertTrue(any(path.endswith("logs") for path in self.opened))
        self.assertTrue(any(line.endswith("Settings saved.") for line in self.lines()))

    def test_exit_closes_the_window(self):
        event = wx.CommandEvent(wx.wxEVT_MENU, wx.ID_EXIT)
        self.assertTrue(self.frame.ProcessEvent(event))
        settle()
        self.closed = True

    def test_menu_alt_keys_are_different(self):
        items = [item for item in self.menu_items() if not (support.MAC and item.GetId() == wx.ID_EXIT)]
        for item in items:
            with self.subTest(item=item.GetItemLabel()):
                self.assertIsNotNone(alt_key(item.GetItemLabel()), "a menu item has no Alt key")
        keys = [alt_key(item.GetItemLabel()) for item in items]
        self.assertEqual(len(keys), len(set(keys)), "two menu items share an Alt key")

    def test_no_settings_in_the_window_itself(self):
        # Speaking new messages and your own are in settings, on the Speech tab;
        # Alt+S and Alt+W still switch them.
        boxes = [c for c in all_children(self.frame) if isinstance(c, wx.CheckBox)]
        self.assertEqual(boxes, [])
        self.assertIn(("Alt+S", "/speech", ""), DEFAULT_KEYS)
        self.assertIn(("Alt+W", "/speakown", ""), DEFAULT_KEYS)

    def test_speak_own_saves_the_setting(self):
        was = self.frame.settings.speak_own
        self.frame.commands.handle("/speakown")
        settle()
        self.assertEqual(self.frame.settings.speak_own, not was)
        self.assertEqual(self.saved[-1].speak_own, not was)

    def test_window_labels(self):
        check_labels(self, self.frame, extra_keys=[alt_key(self.frame.GetMenuBar().GetMenuLabel(0))])


class EveryKeyHasACommandTests(WindowTestCase):
    """The rule: anything a key or menu item does, a command you can type does
    too. Each shortcut runs its command (shortcuts.py), and these tests make sure
    no key is ever added without one."""

    def known(self, command):
        return command[1:].split(" ", 1)[0].lower() in support.typed_command_names()

    def test_every_shortcut_runs_a_command(self):
        shortcuts = self.frame.shortcuts
        entries = shortcuts.always_entries + shortcuts.repeat_entries + shortcuts.window_entries
        self.assertGreaterEqual(len(entries), 32)
        for entry in entries:
            command = shortcuts.commands.get(entry.GetCommand())
            with self.subTest(key=entry.GetKeyCode(), flags=entry.GetFlags()):
                self.assertIsNotNone(command, "a shortcut with no command")
                assert command is not None
                self.assertTrue(self.known(command), f"{command} is not a command")

    def test_every_menu_item_runs_a_command(self):
        bar = self.frame.GetMenuBar()
        for index in range(bar.GetMenuCount()):
            for item in bar.GetMenu(index).GetMenuItems():
                if item.IsSeparator():
                    continue
                command = self.frame.menu_commands.get(item.GetId())
                with self.subTest(item=item.GetItemLabel()):
                    self.assertIsNotNone(command, "a menu item with no command")
                    assert command is not None
                    self.assertTrue(self.known(command), f"{command} is not a command")

    def test_every_people_list_choice_runs_a_command(self):
        for label, command in self.frame.people.actions:
            with self.subTest(label):
                if label.startswith("&Insert"):
                    self.assertEqual(command, "")  # only changes the typing box
                else:
                    self.assertTrue(self.known(command), f"{command} is not a command")

    def test_shortcuts_are_only_made_in_one_place(self):
        # Every key goes through Shortcuts.add, which takes a command, never a function.
        import inspect
        import pathlib

        from simple_irc.ui.shortcuts import Shortcuts

        self.assertEqual(
            list(inspect.signature(Shortcuts.add).parameters), ["self", "flags", "key", "command"]
        )
        source = pathlib.Path(support.SRC) / "simple_irc"
        makers = [
            p.name for p in source.rglob("*.py") if "AcceleratorEntry(" in p.read_text(encoding="utf-8")
        ]
        self.assertEqual(makers, ["shortcuts.py"])

    # ---- the commands added so every key has one ----------------------------------

    def test_repeat(self):
        self.sign_in()
        self.frame.commands.handle("/repeat 1")
        self.assertTrue(self.speaker.spoken[-1].endswith("apple"))
        self.frame.commands.handle("/repeat 2")
        self.assertIn("No message there", self.speaker.spoken[-1])
        self.frame.commands.handle("/repeat mention")
        self.assertTrue(self.speaker.spoken[-1].endswith("apple"))
        self.frame.commands.handle("/repeat 10")
        settle()
        self.assertIn("Usage: /repeat", self.lines()[-1])

    def test_speech(self):
        self.frame.commands.handle("/speech off")
        settle()
        self.assertFalse(self.frame.settings.speak_new)
        self.assertFalse(self.saved[-1].speak_new)
        self.assertEqual(self.speaker.spoken[-1], "New messages will not be spoken.")
        self.frame.add_message("not heard", speak=True)
        settle()
        self.assertNotEqual(self.speaker.spoken[-1], "not heard")
        self.frame.commands.handle("/speech")
        self.assertTrue(self.frame.settings.speak_new)
        self.frame.add_message("heard", speak=True)
        settle()
        self.assertEqual(self.speaker.spoken[-1], "heard")

    def test_find_on_its_own_asks(self):
        self.sign_in()
        self.frame.commands.handle("/find")
        settle()
        self.assertIn("TextEntryDialog", self.shown)
        self.frame.commands.handle("/findnext")
        self.frame.commands.handle("/findprevious")
        settle()

    def test_the_rest(self):
        self.sign_in()
        self.frame.commands.handle("/people")
        self.assertIn("NamesDialog", self.shown)
        self.frame.commands.handle("/scriptsfolder")
        self.assertTrue(any(path.endswith("scripts") for path in self.opened))
        self.frame.commands.handle("/nextserver")
        settle()
        self.assertEqual(self.frame.servers.active, self.frame.servers.connections[1])
        self.frame.commands.handle("/previousserver")
        settle()
        self.assertEqual(self.frame.servers.active, self.frame.servers.connections[0])
        self.frame.commands.handle("/when")
        self.assertTrue(self.speaker.spoken[-1].startswith("Arrived"))
        self.frame.commands.handle("/jump")
        settle()
        self.assertTrue(any("#other" in line for line in self.lines()[-2:]))


def check_labels(test: unittest.TestCase, window: wx.Window, extra_keys=()) -> None:
    """What a screen reader user relies on: each box has a label just before it,
    which names it, and every Alt key in the window is different. In a window
    with tabs, Alt keys only reach the tab you are on, so each tab is checked
    on its own."""
    tabs = [c for c in window.GetChildren() if isinstance(c, wx.Notebook)]
    for notebook in tabs:
        for index in range(notebook.GetPageCount()):
            with test.subTest(tab=notebook.GetPageText(index)):
                check_labels(test, notebook.GetPage(index), extra_keys)
    if tabs:
        return
    children = all_children(window)
    keys = [k for k in extra_keys if k]
    for i, child in enumerate(children):
        stock = isinstance(child, wx.Button) and child.GetId() in (wx.ID_OK, wx.ID_CANCEL)
        if isinstance(child, (wx.StaticText, wx.CheckBox, wx.Button)) and not stock:
            key = alt_key(child.GetLabel())
            with test.subTest(label=child.GetLabel()):
                test.assertIsNotNone(key, "no Alt key")
            keys.append(key)
        if isinstance(child, (wx.TextCtrl, wx.ListBox)):
            with test.subTest(box=child.GetName()):
                before = children[i - 1] if i else None
                test.assertIsInstance(before, wx.StaticText, "a box has no label just before it")
                assert isinstance(before, wx.StaticText)
                label = before.GetLabel().replace("&", "")
                test.assertTrue(
                    label.startswith(child.GetName()), f"{label!r} does not name {child.GetName()!r}"
                )
    repeated = sorted({k for k in keys if keys.count(k) > 1})  # pyright: ignore[reportArgumentType]
    test.assertEqual(repeated, [], "Alt keys used twice in one window")


class DialogTests(unittest.TestCase):
    """Each window that asks you something, built without being shown."""

    def setUp(self):
        # The Speech tab lists a Windows voice's voices: never the real ones here (release 2.11).
        names = lambda choice: ["Zira", "David"] if choice in speech.ENGINES else []  # noqa: E731
        self.enterContext(mock.patch.object(speech, "voice_names", names))

    def build(self, dialog):
        self.addCleanup(dialog.Destroy)
        return dialog

    def every_value_changed(self):
        """A server with every detail different from the defaults."""
        return ServerProfile(
            name="Mine",
            server="irc.mine.net",
            port=7000,
            nick="Pear",
            channels="#a, #b",
            autoconnect=False,
            account="pearlogin",
            password="pw",
            certificate=os.path.join(support.TEST_APPDATA, "me.pem"),
            proxy="tor",
            id="m1",
            alt_nicks="Pear_, Pear2",
            regain=True,
            connect_commands="/msg ChanServ invite #a\n/mode Pear +i",
            bouncer_network="7",
            scram=True,
            trust_own_certificate=True,
            stay_in_front=True,
        )

    def test_labels_in_every_dialog(self):
        settings = replace(DEFAULT_SETTINGS, servers=(self.every_value_changed(),))
        record = LinkRecord("https://example.com", "bob", "#test", "Libera", "12:00")
        dialogs = [
            SettingsDialog(None, settings),  # pyright: ignore[reportArgumentType]
            ServerDialog(None, self.every_value_changed(), [], "Edit server"),  # pyright: ignore[reportArgumentType]
            LinksDialog(None, [record], True),  # pyright: ignore[reportArgumentType]
            NamesDialog(None, "#test", ["@bob", "carol"], "@+"),  # pyright: ignore[reportArgumentType]
        ]
        for dialog in dialogs:
            with self.subTest(dialog=type(dialog).__name__):
                check_labels(self, self.build(dialog))

    def test_server_window_keeps_every_detail(self):
        # Every detail of a server goes into a box and comes back out on OK.
        profile = self.every_value_changed()
        dialog = self.build(ServerDialog(None, profile, ["Other"], "Edit server"))  # pyright: ignore[reportArgumentType]
        with mock.patch.object(settings_store.client_certificate, "check", return_value=None):
            dialog.ProcessEvent(wx.CommandEvent(wx.wxEVT_BUTTON, wx.ID_OK))
        self.assertEqual(dialog.result, replace(profile, id=""))
        for f in fields(ServerProfile):
            if f.name not in ("id", "still_locked"):  # still_locked has no box (release 9.68.1)
                self.assertNotEqual(getattr(profile, f.name), getattr(ServerProfile(), f.name), f.name)

    def test_every_problem_points_at_a_box_in_the_server_window(self):
        import inspect
        import re

        fields_named = set(re.findall(r'return None, .*?, "(\w+)"', inspect.getsource(validate_profile)))
        self.assertGreaterEqual(len(fields_named), 8)
        dialog = self.build(ServerDialog(None, None, [], "Add server"))  # pyright: ignore[reportArgumentType]
        self.assertEqual(fields_named - set(dialog.boxes), set(), "a problem points at no box")

    def test_settings_window_keeps_every_setting(self):
        # Every setting a different value from its default, including ones the
        # window does not show, so pressing OK never resets one.
        changed = {}
        for f in fields(DEFAULT_SETTINGS):
            value = getattr(DEFAULT_SETTINGS, f.name)
            if isinstance(value, bool):
                changed[f.name] = not value
        changed.update(
            servers=(self.every_value_changed(),),
            ignored=("bob", "eve"),
            scripts_raw_allowed=("hi.mrc",),
            mention_words=("lisa", "pear"),
            away_skip=("#idlerpg", "#quiet"),  # release 9.16
            away_also=("#python",),  # release 9.18
            bot_names=("#idlerpg", "helper"),  # release 9.48.1
            part_fonts=(("people", "Arial 14"),),  # release 9.21
            text_zoom=4,  # release 9.22
            window_size=(900, 600),  # release 9.68.2
            text_colours="yellow on black",  # release 9.24
            noise_default="recent",  # release 9.32
            noise_hidden=("join", "nick"),  # release 9.33
            say_as=(("ty", "thank you"), ("xX_dragon_Xx", "dragon"), ("brb", "")),
            place_mentions=(("m1", "#a", "tea, cake"),),
            place_voices=(("m1", "#a", "70|Microsoft Zira"),),
            phrases=(("hi", "Hello everyone"), ("", "Back soon")),
            quiet_hours="22:00-07:00",
            hushed=("bob", "eve"),
            speak_words=40,
            person_sounds=(("bob", "join"),),
            hidden_words=("spoiler", "crypto"),
            place_notes=(("m1", "#a", "ask about Friday"),),
            pinned=(("m1", "#a", "pin"),),
            now_playing_words="is jamming to",
            todos=("buy milk", "call the bank"),
            recent_emoji=("🎉", "👍"),
            auto_fixes=(("teh", "the"),),
            send_wait=5,
            typing_name="minute",
            typed_lines=("hello", "/whois bob"),
            last_place=("abc", "#python"),
            first_nick="Pear",
            last_channels=(("abc", "#python"),),
            slap_words="hugs {nick}",
            place_speech=(("m1", "#a", "off"),),
            channel_noise=(("m1", "#a", "recent"),),
            key_bindings=(("Ctrl+Shift+H", "/msg nickserv ..."), ("F1", "")),
            # Packs that are not in the sounds folder: kept, not lost.
            sound_pack="Birds",
            dcc_folder=support.DCC_FOLDER,
            dcc_ports="5000-5010",
            dcc_address="203.0.113.7",
            event_sounds=(("mention", "off"), ("join", "Retro"), ("leave", "standard")),
            pack_volumes=(("standard", 60), ("Birds", 150)),
            place_sounds=(("m1", "#busy", "quiet"),),
            notify_list=(("m1", "bob"), ("m1", "Carol")),
            away_minutes=15,
            away_message="Making tea",
            away_said="has gone ({reason})",  # release 4.90
            back_said="returns",
            person_notes=(("m1", "bob", "met at the meetup"),),  # release 4.93
            person_times=(("m1", "bob", "Europe/London"),),  # release 9.42.1
            birthdays=(("Aunt Mary", "03-14"),),  # release 9.42.2
            person_voices=(("m1", "bob", "70|Voice"),),  # release 4.94
            # A voice this computer may not have: kept, not lost (release 2.11).
            speak_with=speech.ENGINES[-1],
            voice_name="Hazel",
            voice_rate=70,
        )
        settings = replace(DEFAULT_SETTINGS, **changed)
        for f in fields(DEFAULT_SETTINGS):
            self.assertNotEqual(getattr(settings, f.name), getattr(DEFAULT_SETTINGS, f.name), f.name)
        dialog = self.build(SettingsDialog(None, settings))  # pyright: ignore[reportArgumentType]
        self.assertEqual(dialog.get_settings(), settings)

    def test_every_switch_has_a_checkbox(self):
        # The update check's checkbox is shown only where there is an address to ask (release 2.0).
        with mock.patch.object(app_info, "UPDATE_ADDRESS", "https://example.org/version.txt"):
            settings = replace(DEFAULT_SETTINGS, servers=(support.make_profile(),))
            dialog = self.build(SettingsDialog(None, settings))  # pyright: ignore[reportArgumentType]
        start = dialog.get_settings()
        switched = []
        for box in [c for c in all_children(dialog) if isinstance(c, wx.CheckBox)]:
            box.SetValue(not box.GetValue())
            changed = [
                f.name
                for f in fields(Settings)
                if getattr(dialog.get_settings(), f.name) != getattr(start, f.name)
            ]
            box.SetValue(not box.GetValue())
            with self.subTest(box=box.GetLabel()):
                self.assertEqual(len(changed), 1, "a checkbox changes no setting, or more than one")
            switched += changed
        self.assertEqual(len(switched), len(set(switched)), "two checkboxes change the same setting")
        switches = {f.name for f in fields(Settings) if isinstance(getattr(DEFAULT_SETTINGS, f.name), bool)}
        if sys.platform != "win32":
            switches.remove("fastplay_window")
        if sys.platform != "linux":
            switches.remove("linux_keyring")  # release 9.52: only Linux has the box
        switches.remove("window_maximized")  # release 9.68.2: kept as you close the window, no box
        # Release 9.26: some pairs of switches are set by one choice box instead.
        for choice, options, _ in dialog.switch_choices:
            in_choice = {name for sets in options for name in sets}
            self.assertFalse(in_choice & set(switched), "a switch with a checkbox and a choice box")
            for index in range(len(options)):
                choice.SetSelection(index)
                for name, value in options[index].items():
                    self.assertEqual(getattr(dialog.get_settings(), name), value, (choice.GetName(), index))
            switched += sorted(in_choice)
        self.assertEqual(set(switched), switches, "the checkboxes differ from the switches on this platform")
        self.assertEqual(len(switched), len(set(switched)), "a switch with two checkboxes")

    def test_settings_tabs(self):
        settings = replace(DEFAULT_SETTINGS, servers=(support.make_profile(),))
        dialog = self.build(SettingsDialog(None, settings))  # pyright: ignore[reportArgumentType]
        notebook = dialog.notebook
        self.assertEqual([notebook.GetPageText(i) for i in range(notebook.GetPageCount())], list(TABS))
        self.assertEqual(notebook.GetSelection(), 0, "opens on Servers")

        def tab_of(control):
            return next(
                notebook.GetPageText(i)
                for i in range(notebook.GetPageCount())
                if control in all_children(notebook.GetPage(i))
            )

        for control, tab in (
            (dialog.server_list, "Servers"),
            (dialog.words_box, "Speech"),
            (dialog.speak_choice, "Speech"),
            (dialog.own_box, "Speech"),
            (dialog.typing_choice, "Speech"),
            (dialog.star_box, "Speech details"),
            (dialog.hear_typing_box, "IRCv3 features"),
            (dialog.windows_choice, "Window"),
            (dialog.shown_only_box, "Window"),  # beside the box it depends on
            (dialog.history_box, "Window"),
            (dialog.rejoin_all_box, "Starting and closing"),
            (dialog.echo_box, "IRCv3 features"),
            (dialog.review_box, "Reading keys"),
            (dialog.skip_hidden_box, "Reading keys"),
            (dialog.buffer_keys_choice, "Buffers"),
            (dialog.own_in_buffers_box, "Buffers"),
            (dialog.bot_names_box, "Buffers"),
            (dialog.repeat_copies_box, "Buffers"),
            (dialog.tab_words_box, "Typing"),
            (dialog.spell_box, "Typing"),
            (dialog.pack_choice, "Sounds"),
            (dialog.friend_list, "Friends"),
            (dialog.scripts_box, "Scripts"),
            (dialog.raw_box, "Scripts"),
            (dialog.ctcp_box, "Privacy"),
            (dialog.share_typing_box, "Privacy"),
            (dialog.read_markers_box, "Privacy"),
            (dialog.logs_box, "Privacy"),
            (dialog.dcc_box, "DCC"),
            (dialog.ports_box, "DCC"),
        ):
            with self.subTest(tab):
                self.assertEqual(tab_of(control), tab)
        for i in range(notebook.GetPageCount()):
            self.assertTrue(all_children(notebook.GetPage(i)), "an empty tab")

    def test_dcc_tab(self):
        settings = replace(DEFAULT_SETTINGS, servers=(support.make_profile(),))
        dialog = self.build(SettingsDialog(None, settings))  # pyright: ignore[reportArgumentType]
        boxes = (dialog.folder_box, dialog.folder_button, dialog.ports_box, dialog.address_box)
        self.assertFalse(any(box.IsEnabled() for box in boxes), "they only matter with DCC on")
        dialog.dcc_box.SetValue(True)
        dialog.on_dcc_toggle(None)
        self.assertTrue(all(box.IsEnabled() for box in boxes))
        self.assertEqual(dialog.problem(), ("", None))
        dialog.ports_box.SetValue(" 5000 - 5010 ")
        dialog.address_box.SetValue("203.0.113.7")
        chosen = dialog.get_settings()
        self.assertEqual(
            (chosen.dcc, chosen.dcc_ports, chosen.dcc_address), (True, "5000-5010", "203.0.113.7")
        )
        for box, typed, said in (
            (dialog.folder_box, "\\\\pc\\share", "on this computer"),
            (dialog.folder_box, "Documents", "full path"),
            (dialog.ports_box, "80", "1024"),
            (dialog.address_box, "127.0.0.1", "not one other people can reach"),
        ):
            with self.subTest(typed):
                box.SetValue(typed)
                problem, where = dialog.problem()
                self.assertIn(said, problem)
                self.assertIs(where, box)
                box.SetValue("")

    def test_mention_words_box(self):
        settings = replace(DEFAULT_SETTINGS, servers=(support.make_profile(),))
        dialog = self.build(SettingsDialog(None, settings))  # pyright: ignore[reportArgumentType]
        dialog.words_box.SetValue("Lisa, pear ,, ")
        self.assertEqual(dialog.get_settings().mention_words, ("Lisa", "pear"))


if __name__ == "__main__":
    unittest.main()
