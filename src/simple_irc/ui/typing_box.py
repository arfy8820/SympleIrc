# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The box you type messages in."""

from __future__ import annotations

import sys

import wx

USES_UTF16_OFFSETS = sys.platform in ("win32", "darwin")


def to_box(text: str, position: int) -> int:
    """Convert a character index to a UTF-16 offset, preserving negative sentinels."""
    return position + sum(character > "\uffff" for character in text[: max(position, 0)])


def from_box(text: str, position: int) -> int:
    """Convert a UTF-16 offset to a Python character index."""
    counted = 0
    for index, character in enumerate(text):
        if counted >= position:
            return index
        counted += 2 if character > "\uffff" else 1
    return len(text)


class TypingBox(wx.TextCtrl):
    """Expose cursor and selection positions as Python character indices."""

    def GetInsertionPoint(self) -> int:  # noqa: N802 (wxPython's names, here and below)
        if sys.platform == "win32":
            # wxMSW gets the caret through GetSelection, which already converts the offset.
            return self.GetSelection()[0]
        place = super().GetInsertionPoint()
        return from_box(self.GetValue(), place) if USES_UTF16_OFFSETS else place

    def SetInsertionPoint(self, pos: int) -> None:  # noqa: N802
        super().SetInsertionPoint(to_box(self.GetValue(), pos) if USES_UTF16_OFFSETS else pos)

    def SetInsertionPointEnd(self) -> None:  # noqa: N802
        # Pass a character index when wx calls back into our SetInsertionPoint.
        end = len(self.GetValue())
        if self.GetInsertionPoint() != end:
            self.SetInsertionPoint(end)

    def GetSelection(self) -> tuple[int, int]:  # noqa: N802
        start, end = super().GetSelection()
        if USES_UTF16_OFFSETS:
            text = self.GetValue()
            start, end = from_box(text, start), from_box(text, end)
        return start, end

    def SetSelection(self, from_: int, to_: int) -> None:  # noqa: N802
        if USES_UTF16_OFFSETS:
            text = self.GetValue()
            from_, to_ = to_box(text, from_), to_box(text, to_)
        super().SetSelection(from_, to_)

    def GetStringSelection(self) -> str:  # noqa: N802
        # wx on macOS reads a character range using native selection offsets.
        start, end = self.GetSelection()
        return self.GetValue()[start:end]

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
