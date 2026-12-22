# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The actions window (release 2.1): Control+K, or /actions.

A search box first, then every action the program can do (actions.py), each
read as "Make the sound pack louder, Control+F8 (/soundvolume up)". Typing in
the search box narrows the list to actions with every word typed. Down goes to
the list. Enter, in the search box or the list, does the action that is chosen
(the first match, until you choose another), and the window closes; Alt+D does
it too. An action that needs more, such as joining a channel, is put in the
typing box for you to finish, the way its key does.

/actions and some words opens it already searched.

Sections (release 9.25): the actions come in sections you can open and close, such as
Channels and People and nicknames, as a tree: Right or Enter opens a section, Left closes
it. Typing in the search box shows only the matches, with their sections open. With "Show
Control+K's actions as one long list" ticked on the Window tab, it is the one list, as before."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import wx

from simple_irc.ui.actions import Action, all_actions, in_sections, search

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame


class ActionsDialog(wx.Dialog):
    """After ShowModal returns OK, chosen is the action to do."""

    def __init__(
        self, parent: wx.Window | None, actions: list[Action], text: str = "", sections: bool = False
    ) -> None:
        super().__init__(parent, title="Find an action")
        self.actions = actions
        self.found: list[Action] = []
        self.chosen: Action | None = None
        # The Linux screen readers cannot read these sections: wxPython draws them itself.
        self.sections = sections = sections and sys.platform != "linux"

        search_label = wx.StaticText(self, label="&Search for an action")
        self.search_box = wx.TextCtrl(
            self, value=text, style=wx.TE_PROCESS_ENTER, name="Search for an action"
        )
        self.list_label = wx.StaticText(self, label="&Actions")
        self.action_list = wx.ListBox(self, name="Actions", size=self.FromDIP(wx.Size(560, 300)))
        style = wx.TR_HIDE_ROOT | wx.TR_HAS_BUTTONS | wx.TR_LINES_AT_ROOT | wx.TR_SINGLE
        self.action_tree = wx.TreeCtrl(
            self, style=style, name="Actions", size=self.FromDIP(wx.Size(560, 300))
        )
        self.tree_root = self.action_tree.AddRoot("Actions")
        self.action_tree.Show(sections)
        self.action_list.Show(not sections)
        self.do_button = wx.Button(self, label="&Do it")
        self.close_button = wx.Button(self, wx.ID_CANCEL, "C&lose")
        self.do_button.SetDefault()  # Enter in the list does it

        self.search_box.Bind(wx.EVT_TEXT, lambda event: self.show_found())
        self.search_box.Bind(wx.EVT_TEXT_ENTER, lambda event: self.do())
        self.search_box.Bind(wx.EVT_KEY_DOWN, self.on_search_key)
        self.action_list.Bind(wx.EVT_LISTBOX_DCLICK, lambda event: self.do())
        self.action_tree.Bind(wx.EVT_TREE_ITEM_ACTIVATED, lambda event: self.do())
        self.action_tree.Bind(wx.EVT_TREE_SEL_CHANGED, self.on_tree_choice)
        self.do_button.Bind(wx.EVT_BUTTON, lambda event: self.do())

        buttons = wx.BoxSizer(wx.HORIZONTAL)
        buttons.Add(self.do_button, 0, wx.RIGHT, 8)
        buttons.Add(self.close_button, 0)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(search_label, 0, wx.LEFT | wx.TOP | wx.RIGHT, 10)
        sizer.Add(self.search_box, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(self.list_label, 0, wx.LEFT | wx.RIGHT, 10)
        sizer.Add(self.action_list, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(self.action_tree, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(buttons, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        self.SetSizerAndFit(sizer)
        if sys.platform == "darwin":
            from simple_irc.ui.mac_accessibility import label_named_fields

            label_named_fields(self)

        self.show_found()
        self.search_box.SetFocus()
        self.search_box.SetInsertionPointEnd()

    def show_found(self) -> None:
        """Search again, and show the result, with the first match chosen."""
        searching = bool(self.search_box.GetValue().strip())
        self.found = search(self.actions, self.search_box.GetValue())
        if self.sections:
            self.fill_tree(searching)
        else:
            self.action_list.Set([action.describe() for action in self.found])
            if self.found:
                self.action_list.SetSelection(0)
        count = len(self.found)
        if not searching:
            label = f"&Actions: all {count}"
            if self.sections:
                sections = self.action_tree.GetChildrenCount(self.tree_root, False)
                label = f"&Actions: all {count}, in {sections} sections"
        elif count == 0:
            label = "&Actions: none match"
        else:
            label = f"&Actions: {count} match" + ("es" if count != 1 else "")
        self.list_label.SetLabel(label)
        self.update_button()

    def fill_tree(self, searching: bool) -> None:
        """The sections, closed, or with a search only the matches, their sections open."""
        tree = self.action_tree
        tree.DeleteChildren(self.tree_root)
        first = None
        for name, actions in in_sections(self.found):
            section = tree.AppendItem(self.tree_root, f"{name}, {len(actions)}")
            for action in actions:
                item = tree.AppendItem(section, action.describe(), data=action)
                if first is None:
                    first = item
            if searching:
                tree.Expand(section)
        if searching and first is not None:
            tree.SelectItem(first)
        else:
            top, _ = tree.GetFirstChild(self.tree_root)
            if top.IsOk():
                tree.SelectItem(top)

    def chosen_action(self) -> Action | None:
        """The action chosen in the list or tree; None for a section, or nothing."""
        if not self.sections:
            index = self.action_list.GetSelection()
            return self.found[index] if 0 <= index < len(self.found) else None
        item = self.action_tree.GetSelection()
        data = self.action_tree.GetItemData(item) if item.IsOk() else None
        return data if isinstance(data, Action) else None

    def on_tree_choice(self, event: wx.TreeEvent) -> None:
        """A tree changes its choice while the window closes too: then there is nothing to do."""
        if self and self.action_tree and self.do_button and not self.IsBeingDeleted():
            self.update_button()

    def update_button(self) -> None:
        self.do_button.Enable(self.chosen_action() is not None)

    def on_search_key(self, event: wx.KeyEvent) -> None:
        if event.GetKeyCode() == wx.WXK_DOWN and self.found:
            (self.action_tree if self.sections else self.action_list).SetFocus()
        else:
            event.Skip()

    def do(self) -> None:
        """Do the chosen action. On a section, Enter opens it, or closes it if it is open."""
        action = self.chosen_action()
        if action is None:
            item = self.action_tree.GetSelection() if self.sections else None
            if item is not None and item.IsOk() and self.action_tree.ItemHasChildren(item):
                self.action_tree.Toggle(item)
                if self.action_tree.IsExpanded(item):
                    child, _ = self.action_tree.GetFirstChild(item)
                    self.action_tree.SelectItem(child)
                self.action_tree.SetFocus()
            return
        self.chosen = action
        self.EndModal(wx.ID_OK)


def open_actions(frame: MainFrame, text: str = "") -> None:
    """Control+K, or /actions [words]: find an action, and do it once the window has closed."""
    settings = frame.settings
    actions = all_actions(settings.key_bindings, settings.repeat_shortcuts, settings.separate_windows)
    dialog = ActionsDialog(frame, actions, text.strip(), sections=not settings.actions_flat)
    try:
        if dialog.ShowModal() != wx.ID_OK or dialog.chosen is None:
            return
        chosen = dialog.chosen
    finally:
        dialog.Destroy()
        frame.input_box.SetFocus()
    frame.shortcuts.run(chosen.command)
