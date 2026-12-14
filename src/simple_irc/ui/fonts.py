"""Fonts for parts of the window (release 9.21): /fonts, or Fonts in the File menu, opens a
window listing the message list, the people list, the typing box and the windows list. Choose
one, then "Choose font" picks its font and size with the system's font window, and "Default"
puts it back. Nothing changes until you choose a font: every part keeps the usual font."""

from __future__ import annotations

from typing import TYPE_CHECKING

import wx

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


def controls(frame: MainFrame) -> dict[str, list[wx.Window]]:
    """The window's controls for each part. The windows list can also be tabs."""
    return {
        "messages": [frame.messages],
        "people": [frame.people_list],
        "input": [frame.input_box],
        "windows": [frame.windows_list, frame.window_tabs],
    }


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
    for part, windows in controls(frame).items():
        font = font_from(saved(frame, part)) or usual
        for window in windows:
            window.SetFont(font)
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
        self.part_list = wx.ListBox(self, name="Parts of the window", size=(480, 120))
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


def open_fonts(frame: MainFrame) -> None:
    """/fonts."""
    with FontsDialog(frame) as dialog:
        dialog.ShowModal()
