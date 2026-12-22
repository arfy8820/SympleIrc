# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Names for Linux screen readers through GTK 3, ATK and AT-SPI (release 9.49.2).

NVDA is told the name a list or box was made with. On Linux wxPython keeps that name
to itself, so here each one is passed on as its window is made. Orca and Cthulhu both
read those names through AT-SPI. If GTK or ATK is missing, they only miss the names."""

from __future__ import annotations

import ctypes
from functools import lru_cache

import wx

# The names wxPython gives a control that was not given one: they tell nobody anything.
PLAIN_NAMES = frozenset(
    {"", "text", "listBox", "choice", "comboBox", "wxSpinCtrl", "notebook", "checkListBox", "control"}
)
NAMED = (wx.TextCtrl, wx.ListBox, wx.Choice, wx.SpinCtrl, wx.Notebook)
Callback = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p)


class Toolkit:
    """The few GTK and ATK functions used here."""

    def __init__(self) -> None:
        gtk, atk = ctypes.CDLL("libgtk-3.so.0"), ctypes.CDLL("libatk-1.0.so.0")
        objects = ctypes.CDLL("libgobject-2.0.so.0")
        widget, text, number, kind = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_size_t

        def function(library, name, result, *arguments):
            found = getattr(library, name)
            found.restype, found.argtypes = result, arguments
            return found

        self.accessible = function(gtk, "gtk_widget_get_accessible", widget, widget)
        self.can_focus = function(gtk, "gtk_widget_get_can_focus", number, widget)
        self.focused = function(gtk, "gtk_window_get_focus", widget, widget)
        self.children = function(gtk, "gtk_container_forall", None, widget, Callback, widget)
        self.container = function(gtk, "gtk_container_get_type", kind)
        self.scrolled = function(gtk, "gtk_scrolled_window_get_type", kind)
        self.is_a = function(objects, "g_type_check_instance_is_a", number, widget, kind)
        self.label_kind = function(gtk, "gtk_label_get_type", kind)
        self.key_goes_to = function(gtk, "gtk_label_set_mnemonic_widget", None, widget, widget)
        self.set_name = function(atk, "atk_object_set_name", None, widget, text)
        self.get_name = function(atk, "atk_object_get_name", text, widget)

    def focusable(self, widget: int) -> int | None:
        """The part the cursor goes to: a list sits inside a pane that scrolls it.

        GTK says that pane can be focused too, so it is passed over (release 9.50)."""
        if self.can_focus(widget) and not self.is_a(widget, self.scrolled()):
            return widget
        if not self.is_a(widget, self.container()):
            return None
        inside: list[int] = []
        self.children(widget, Callback(lambda child, _data: inside.append(child)), None)
        for child in inside:
            if (found := self.focusable(child)) is not None:
                return found
        return None


@lru_cache(maxsize=1)
def toolkit() -> Toolkit | None:
    try:
        return Toolkit()
    except (AttributeError, OSError):
        return None


def name_for(control: wx.Window) -> str:
    """The name a control was made with, or else the words just before it. If those
    words start with its name, such as "People in #test, 2 people" before the list
    named People, the words: a screen reader says the words and the name, so not twice (release 9.53)."""
    name = control.GetName()
    before = control.GetPrevSibling()
    words = before.GetLabelText() if isinstance(before, wx.StaticText) else ""
    if name not in PLAIN_NAMES:
        return words if name and words.lower().startswith(name.lower()) else name
    return words


def label(control: wx.Window, name: str) -> bool:
    """Give the control an ATK name that Orca and Cthulhu can read."""
    tools = toolkit()
    widget = int(control.GetGtkWidget() or 0) if tools else 0
    if tools is None or not widget:
        return False
    part = tools.focusable(widget) or widget
    tools.set_name(tools.accessible(part), name.encode("utf-8"))
    return True


def aim_key(control: wx.Window) -> bool:
    """Make the Alt key of the words before a control go to the part the cursor uses.

    wxPython aims it at the pane around a list, where the arrow keys do not move
    through the list (release 9.50). A notebook is its own focus target. Drop-down
    boxes keep their own mnemonic, since screen readers use its words for their name."""
    tools = toolkit()
    before = control.GetPrevSibling()
    while before is not None and not isinstance(before, wx.StaticText):
        before = before.GetPrevSibling()
    if tools is None or not isinstance(before, wx.StaticText):
        return False
    widget, words = int(control.GetGtkWidget() or 0), int(before.GetGtkWidget() or 0)
    if not widget:
        return False
    if isinstance(control, wx.Notebook):
        part = widget
    elif tools.is_a(widget, tools.scrolled()):
        part = tools.focusable(widget)
    else:
        return False
    if part is None or not words or not tools.is_a(words, tools.label_kind()):
        return False
    tools.key_goes_to(words, part)
    return True


def on_made(event: wx.WindowCreateEvent) -> None:
    event.Skip()
    control = event.GetEventObject()
    if isinstance(control, NAMED) and (name := name_for(control)):
        label(control, name)
    if isinstance(control, NAMED):
        aim_key(control)


def start(app: wx.AppConsole) -> None:
    """From now on, name everything in every window as it is made."""
    app.Bind(wx.EVT_WINDOW_CREATE, on_made)
