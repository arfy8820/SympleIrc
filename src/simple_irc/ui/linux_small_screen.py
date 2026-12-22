# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Windows too tall for a small screen, on Linux (release 9.58).

On a screen 768 dots high, such as many laptops have, the window for adding a server lost
its OK and Cancel buttons off the bottom, and the last controls of some settings tabs were
cut off. With this the middle of the window scrolls, following the keys, and the buttons
stay on show. A window that fits is left exactly as it was."""

import sys

import wx


def fit_small_screen(dialog: wx.Dialog) -> None:
    """Let a window scroll if it is too tall for the screen. Call it before it is shown."""
    if sys.platform == "linux":
        dialog.SetLayoutAdaptationMode(wx.DIALOG_ADAPTATION_MODE_ENABLED)
