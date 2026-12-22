# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The window's keyboard shortcuts.

Action shortcuts run a slash command, exactly as if you had typed it, so anything
you can do with a key you can also type, and a script can do it too. Pane-focus
keys do the same as /focus input or /focus windows. test_window.py checks the
action shortcuts, so a key cannot be added without its command.

Which key runs which command is in settings/key_bindings.py: the keys the
program comes with, and your own (/keys, /bind, /unbind). A command ending in
" ..." is put in the typing box for you to finish instead of being run.

Control+1 to 9 and Control+0 (/repeat) can be switched off in settings, and the
window keys (Control+Tab, Alt+0 to 9) are only on with separate windows.

The arrow keys for the review buffer (review_buffer.py), and Up, Down and Tab in
the typing box (typing_helpers.py), move through what is in front of you rather
than doing something, so they are keys only."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import wx

from simple_irc.settings.key_bindings import FINISH, key_table, mac_key

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

MODIFIER_FLAGS = {"Ctrl": wx.ACCEL_CTRL, "Alt": wx.ACCEL_ALT, "Shift": wx.ACCEL_SHIFT}
KEY_CODES = {"PageUp": wx.WXK_PAGEUP, "PageDown": wx.WXK_PAGEDOWN, "Tab": wx.WXK_TAB, "Enter": wx.WXK_RETURN}
KEY_CODES["Delete"] = wx.WXK_DELETE
KEY_CODES |= {"Up": wx.WXK_UP, "Down": wx.WXK_DOWN}  # release 9.22
KEY_CODES |= {"Home": wx.WXK_HOME, "End": wx.WXK_END}  # release 9.49
KEY_CODES |= {f"F{n}": getattr(wx, f"WXK_F{n}") for n in range(1, 13)}


def wx_key(key: str) -> tuple[int, int]:
    """The flags and key code for a key written as "Ctrl+Shift+J"."""
    if sys.platform == "darwin":
        key = mac_key(key)
    *mods, name = key.split("+")
    flags = wx.ACCEL_NORMAL
    for mod in mods:
        flags |= wx.ACCEL_RAW_CTRL if mod == "RawCtrl" else MODIFIER_FLAGS[mod]
    return flags, KEY_CODES.get(name) or ord(name)


class Shortcuts:
    def __init__(self, frame: MainFrame) -> None:
        self.frame = frame
        self.commands: dict[int, str] = {}  # each shortcut's id, and the command it runs
        self.keys: dict[int, str] = {}  # each shortcut's id, and its key ("Ctrl+J")
        self.repeat_entries: list[wx.AcceleratorEntry] = []
        self.always_entries: list[wx.AcceleratorEntry] = []
        self.window_entries: list[wx.AcceleratorEntry] = []
        self.pane_focus_entries: list[wx.AcceleratorEntry] = []
        self.pane_focus_ids: list[wx.WindowIDRef] = []
        for key, pane in (("N", "windows"), ("T", "input")):
            item_id = wx.NewIdRef()
            self.pane_focus_ids.append(item_id)
            self.frame.Bind(
                wx.EVT_MENU,
                lambda event, name=pane: self.frame.focus_pane(name),
                id=item_id,
            )
            self.pane_focus_entries.append(wx.AcceleratorEntry(wx.ACCEL_ALT, ord(key), item_id))
        # The ids themselves are kept, not only their numbers: wx gives a let-go id
        # to the next control that wants one, and then the key would reach that instead.
        self.id_refs: list[wx.WindowIDRef] = []
        self.build()

    def build(self) -> None:
        """Make every key from the table, again after you change one."""
        for item_id in self.commands:
            self.frame.Unbind(wx.EVT_MENU, id=item_id)
        self.commands, self.keys = {}, {}
        # Hold the old ids until the new ones are made, so wx cannot give an old one back.
        old_refs, self.id_refs = self.id_refs, []
        self.repeat_entries, self.always_entries, self.window_entries = [], [], []
        groups = {"repeat": self.repeat_entries, "window": self.window_entries, "": self.always_entries}
        for key, command, group in key_table(self.frame.settings.key_bindings):
            flags, code = wx_key(key)
            entry = self.add(flags, code, command)
            self.keys[entry.GetCommand()] = key
            groups[group].append(entry)
        del old_refs
        self.apply()

    def add(self, flags: int, key: int, command: str) -> wx.AcceleratorEntry:
        """A shortcut that runs a slash command, as if you had typed it."""
        item_id = wx.NewIdRef()
        self.id_refs.append(item_id)
        self.commands[int(item_id)] = command
        self.frame.Bind(wx.EVT_MENU, lambda event: self.run(command), id=item_id)
        return wx.AcceleratorEntry(flags, key, item_id)

    def run(self, command: str) -> None:
        if command.endswith(FINISH):
            self.frame.commands.start_typing(command[: -len(FINISH)])
        else:
            self.frame.commands.handle(command)

    def apply(self) -> None:
        """Switch the repeat and window shortcuts on or off to match the settings."""
        entries = list(self.always_entries)
        if self.frame.settings.repeat_shortcuts:
            entries += self.repeat_entries
        if self.frame.settings.separate_windows:
            entries += self.window_entries
            if sys.platform == "linux":
                entries += self.pane_focus_entries
        self.frame.SetAcceleratorTable(wx.AcceleratorTable(entries))
