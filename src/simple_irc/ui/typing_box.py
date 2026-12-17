"""The box you type messages in."""

from __future__ import annotations

import sys

import wx


def to_box(text: str, position: int) -> int:
    """A place in text, counted as Windows counts: an emoji, and any other character
    past the first 65,536, takes two places there."""
    return position + sum(character > "\uffff" for character in text[: max(position, 0)])


def from_box(text: str, position: int) -> int:
    """The other way: Windows' place, counted in characters, as Python does."""
    counted = 0
    for index, character in enumerate(text):
        if counted >= position:
            return index
        counted += 2 if character > "\uffff" else 1
    return len(text)


class TypingBox(wx.TextCtrl):
    """Places in it are counted in characters on every system (release 9.49.3). Windows
    counts an emoji twice, so after one, Tab, and spelling used the wrong place."""

    def GetInsertionPoint(self) -> int:  # noqa: N802 (wxPython's names, here and below)
        place = super().GetInsertionPoint()
        return from_box(self.GetValue(), place) if sys.platform == "win32" else place

    def SetInsertionPoint(self, pos: int) -> None:  # noqa: N802
        super().SetInsertionPoint(to_box(self.GetValue(), pos) if sys.platform == "win32" else pos)

    def GetSelection(self) -> tuple[int, int]:  # noqa: N802
        start, end = super().GetSelection()
        if sys.platform == "win32":
            text = self.GetValue()
            start, end = from_box(text, start), from_box(text, end)
        return start, end

    def SetSelection(self, from_: int, to_: int) -> None:  # noqa: N802
        if sys.platform == "win32":  # -1 and -1, for everything, stay as they are
            text = self.GetValue()
            from_, to_ = to_box(text, from_), to_box(text, to_)
        super().SetSelection(from_, to_)

    def SetFocus(self) -> None:  # noqa: N802
        """Go to the box, leaving the cursor where it was. Linux selects everything in a
        box as it gets the focus, so the next key typed replaced it all (release 9.49.2)."""
        if sys.platform != "linux":
            super().SetFocus()
            return
        start, end = self.GetSelection()
        cursor = self.GetInsertionPoint()
        super().SetFocus()
        if start == end:
            self.SetInsertionPoint(cursor)
        else:
            self.SetSelection(start, end)
