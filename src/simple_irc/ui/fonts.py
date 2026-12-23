# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Fonts for parts of the window (release 9.21): /fonts, or Fonts in the File menu, opens a
window listing the message list, the people list, the typing box and the windows list. Choose
one, then "Choose font" picks its font and size with the system's font window, and "Default"
puts it back. Nothing changes until you choose a font: every part keeps the usual font.

Text size (release 9.22): Control+Shift+Up and Down, or /textsize bigger, smaller or normal,
make the text of all four parts bigger or smaller together, chosen fonts included.

Colours (release 9.24): "Colours of the text" on the Window tab, or /textcolours, gives the four
parts strong colours, such as yellow on black. The usual colours at first."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import wx

from simple_irc.settings.settings_store import TEXT_COLOURS, ZOOM_BIGGEST, ZOOM_SMALLEST, ZOOM_STEP

if TYPE_CHECKING:
    from simple_irc.ui.main_window import MainFrame

# (name kept in settings, what it is called)
PARTS = (
    ("messages", "Message list"),
    ("people", "People list"),
    ("input", "Typing box"),
    ("windows", "Windows list"),
)
PART_NAMES = tuple(name for name, _ in PARTS)
LABEL_ZOOM = 6  # the most points the words above the parts grow, so the parts keep their room


COLOUR_VALUES = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "yellow": (255, 255, 0),
    "green": (0, 255, 0),
}


def colours_of(name: str) -> tuple[wx.Colour, wx.Colour] | None:
    """The text and background colours of a choice such as "yellow on black"; None for usual."""
    text, _, background = name.partition(" on ")
    if text not in COLOUR_VALUES or background not in COLOUR_VALUES:
        return None
    return wx.Colour(*COLOUR_VALUES[text]), wx.Colour(*COLOUR_VALUES[background])


def colour_label(name: str) -> str:
    return name or "usual colours"


def controls(frame: MainFrame) -> dict[str, list[wx.Window]]:
    """The window's controls for each part. The windows list can also be tabs."""
    return {
        "messages": [frame.messages],
        "people": [frame.people_list],
        "input": [frame.input_box],
        "windows": [frame.windows_list, frame.window_tabs],
    }


def labels(frame: MainFrame) -> list[wx.Window]:
    """The words above each part, such as "Messages". They grow with the text size and take
    its colours too (release 9.68.2)."""
    return [frame.windows_label, frame.messages_label, frame.people_label, frame.input_label]


def make_room(frame: MainFrame) -> None:
    """Give the tabs, the windows list and the people list room for bigger text (release
    9.68.2), but never so much that the messages have none. At the usual size, as before."""
    width, height = frame.GetClientSize()
    tabs, windows, people = frame.window_tabs, frame.windows_list, frame.people_list
    around = 22 if sys.platform == "linux" else 16  # GTK draws a line under the chosen tab
    tabs.SetMinSize((-1, max(frame.FromDIP(32), tabs.GetCharHeight() + frame.FromDIP(around))))
    three_lines = windows.GetCharHeight() * 3 + frame.FromDIP(12)
    windows.SetMinSize((-1, max(frame.FromDIP(90), min(three_lines, height // 3))))
    name = people.GetTextExtent("a_long_nickname, voice")[0] + frame.FromDIP(24)
    people_width = max(frame.FromDIP(200), min(name, width * 2 // 5))
    people.SetMinSize((people_width, -1))
    # Big words above the people list never make it wider: only their end is out of sight, and
    # a screen reader still has them all.
    frame.people_label.SetMinSize((people_width if frame.settings.text_zoom > 0 else -1, -1))


def font_from(text: str) -> wx.Font | None:
    """A saved font, or None if it cannot be made."""
    font = wx.Font()
    if not text or not font.SetNativeFontInfoUserDesc(text) or not font.IsOk():
        return None
    return font


def describe(font: wx.Font) -> str:
    """How a font is said: its name and size, such as "Arial, 14 points, bold"."""
    parts = [font.GetFaceName() or "a font", f"{font.GetPointSize()} points"]
    if font.GetWeight() >= wx.FONTWEIGHT_BOLD:
        parts.append("bold")
    if font.GetStyle() == wx.FONTSTYLE_ITALIC:
        parts.append("italic")
    return ", ".join(parts)


def saved(frame: MainFrame, part: str) -> str:
    return dict(frame.settings.part_fonts).get(part, "")


def apply(frame: MainFrame) -> None:
    """Give every part its chosen font, or the usual one."""
    usual = frame.GetFont()
    zoom = frame.settings.text_zoom
    for part, windows in controls(frame).items():
        font = font_from(saved(frame, part)) or usual
        if zoom:
            font = wx.Font(font)
            font.SetPointSize(max(4, font.GetPointSize() + zoom))
        for window in windows:
            window.SetFont(font)
    label_font = wx.Font(usual)
    label_font.SetPointSize(max(4, usual.GetPointSize() + min(zoom, LABEL_ZOOM)))
    for window in labels(frame):
        window.SetFont(label_font)
    bar = frame.GetStatusBar()  # sounds as words
    if bar is not None:
        bar.SetFont(label_font)
        bar.SetMinHeight(bar.GetCharHeight())
    make_room(frame)
    colours = colours_of(frame.settings.text_colours)
    # Release 9.68.2: the window around the parts too, so none of it stays bright.
    for window in [*labels(frame), frame.windows_label.GetParent()]:
        window.SetForegroundColour(colours[0] if colours else wx.NullColour)
        window.SetBackgroundColour(colours[1] if colours else wx.NullColour)
        window.Refresh()
    for part, windows in controls(frame).items():
        if part == "windows":
            windows = windows[:1]  # Windows draws tabs its own way
        for window in windows:
            window.SetForegroundColour(colours[0] if colours else wx.NullColour)
            window.SetBackgroundColour(colours[1] if colours else wx.NullColour)
            window.Refresh()
    frame.Layout()


def ask_font(parent: wx.Window, current: wx.Font) -> wx.Font | None:
    """The system's font window. None if you cancel."""
    data = wx.FontData()
    data.SetInitialFont(current)
    data.EnableEffects(False)
    with wx.FontDialog(parent, data) as dialog:
        if dialog.ShowModal() != wx.ID_OK:
            return None
        font = dialog.GetFontData().GetChosenFont()
    return font if font.IsOk() else None


def set_font(frame: MainFrame, part: str, font: wx.Font | None) -> bool:
    """Keep a part's font (None for the usual one), use it, and save. True if saved."""
    kept = [(name, text) for name, text in frame.settings.part_fonts if name != part]
    if font is not None:
        kept.append((part, font.GetNativeFontInfoUserDesc()))
    kept.sort(key=lambda pair: PART_NAMES.index(pair[0]))
    done = frame.change_settings(part_fonts=tuple(kept))
    apply(frame)
    return done


class FontsDialog(wx.Dialog):
    """Choose a part, then a font for it, or the usual font back."""

    def __init__(self, frame: MainFrame) -> None:
        super().__init__(frame, title="Fonts")
        self.frame = frame
        label = wx.StaticText(self, label="&Parts of the window")
        self.part_list = wx.ListBox(self, name="Parts of the window", size=self.FromDIP(wx.Size(480, 120)))
        self.choose_button = wx.Button(self, label="&Choose font...")
        self.default_button = wx.Button(self, label="&Default")
        self.close_button = wx.Button(self, wx.ID_CANCEL, "C&lose")
        self.choose_button.SetDefault()
        self.choose_button.Bind(wx.EVT_BUTTON, self.on_choose)
        self.default_button.Bind(wx.EVT_BUTTON, self.on_default)
        self.part_list.Bind(wx.EVT_LISTBOX_DCLICK, self.on_choose)
        buttons = wx.BoxSizer(wx.HORIZONTAL)
        for button in (self.choose_button, self.default_button):
            buttons.Add(button, 0, wx.RIGHT, 8)
        buttons.Add(self.close_button, 0)
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.LEFT | wx.TOP | wx.RIGHT, 10)
        sizer.Add(self.part_list, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(buttons, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        self.SetSizerAndFit(sizer)
        self.fill(0)
        self.part_list.SetFocus()

    def fill(self, index: int) -> None:
        """Each part and its font: "People list: Arial, 14 points", or "usual font"."""
        lines = []
        for part, name in PARTS:
            font = font_from(saved(self.frame, part))
            lines.append(f"{name}: {describe(font) if font else 'usual font'}")
        self.part_list.Set(lines)
        self.part_list.SetSelection(index)

    def chosen(self) -> int:
        return max(self.part_list.GetSelection(), 0)

    def on_choose(self, event: wx.CommandEvent | None = None) -> None:
        index = self.chosen()
        part = PARTS[index][0]
        current = font_from(saved(self.frame, part)) or controls(self.frame)[part][0].GetFont()
        font = ask_font(self, current)
        if font is not None:
            set_font(self.frame, part, font)
        self.fill(index)
        self.part_list.SetFocus()

    def on_default(self, event: wx.CommandEvent | None = None) -> None:
        index = self.chosen()
        set_font(self.frame, PARTS[index][0], None)
        self.fill(index)
        self.part_list.SetFocus()


def text_size(frame: MainFrame, argument: str) -> None:
    """/textsize bigger, smaller or normal (release 9.22), and /textsize to hear it."""
    word = argument.strip().lower()
    zoom = frame.settings.text_zoom
    if word in ("bigger", "up", "+", "larger"):
        zoom = min(ZOOM_BIGGEST, zoom + ZOOM_STEP)
    elif word in ("smaller", "down", "-"):
        zoom = max(ZOOM_SMALLEST, zoom - ZOOM_STEP)
    elif word in ("normal", "reset", "0"):
        zoom = 0
    elif word:
        frame.add_message("Usage: /textsize bigger, /textsize smaller or /textsize normal.", speak=True)
        return
    if word and zoom == frame.settings.text_zoom:
        if zoom == 0:
            said = "The text is already its normal size."
        else:
            said = "The text is as " + ("big" if zoom > 0 else "small") + " as it goes."
        frame.add_message(said, speak=True)
        return
    if word:
        frame.change_settings(text_zoom=zoom)
        apply(frame)
    size = frame.messages.GetFont().GetPointSize()
    if zoom == 0:
        said = f"Text size normal, {size} points."
    else:
        way = "bigger" if zoom > 0 else "smaller"
        said = f"Text size {size} points, {abs(zoom)} points {way} than normal."
    frame.add_message(said, speak=True)


def colours_command(frame: MainFrame, argument: str) -> None:
    """/textcolours says the colours; /textcolours next, or a name such as /textcolours yellow on black,
    or /textcolours usual, chooses them (release 9.24)."""
    wanted = " ".join(argument.lower().split())
    current = frame.settings.text_colours
    if not wanted:
        names = ", ".join(colour_label(name) for name in TEXT_COLOURS)
        frame.add_message(f"The text is in {colour_label(current)}. Choices: {names}.", speak=True)
        return
    if wanted == "next":
        chosen = TEXT_COLOURS[(TEXT_COLOURS.index(current) + 1) % len(TEXT_COLOURS)]
    elif wanted in ("usual", "usual colours", "normal", "off"):
        chosen = ""
    elif wanted in TEXT_COLOURS:
        chosen = wanted
    else:
        usage = "Usage: /textcolours next, /textcolours usual, or a choice such as yellow on black."
        frame.add_message(usage, speak=True)
        return
    frame.change_settings(text_colours=chosen)
    apply(frame)
    frame.add_message(f"The text is now in {colour_label(chosen)}.", speak=True)


def open_fonts(frame: MainFrame) -> None:
    """/fonts."""
    with FontsDialog(frame) as dialog:
        dialog.ShowModal()
