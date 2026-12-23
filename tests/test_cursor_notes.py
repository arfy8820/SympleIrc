# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.15: the cursor goes to the typing box when you come back (cursor_to_typing),
and choosing a notification can leave the program behind (notes_stay_back). Both off at first."""

from dataclasses import replace
from unittest import mock

import support  # noqa: F401  (a throwaway settings folder)

from simple_irc.ui.alerts import Alert
from test_window import WindowTestCase, settle


class CursorAndNotesTests(WindowTestCase):
    def test_off_at_first(self):
        self.assertFalse(self.frame.settings.cursor_to_typing)
        self.assertFalse(self.frame.settings.notes_stay_back)

    def test_notification_comes_forward_at_first(self):
        conn = self.sign_in()
        with mock.patch.object(self.frame.alerts, "bring_back") as bring_back:
            self.frame.alerts.go_to(Alert("Mention", "hi", conn.profile.id, "#test"))
            settle()
        bring_back.assert_called_once()

    def test_notification_stays_back(self):
        conn = self.sign_in()
        self.frame.settings = replace(self.frame.settings, notes_stay_back=True)
        with mock.patch.object(self.frame.alerts, "bring_back") as bring_back:
            self.frame.alerts.go_to(Alert("Mention", "hi", conn.profile.id, "#test"))
            settle()
        bring_back.assert_not_called()

    def test_cursor_left_alone_when_off(self):
        with mock.patch.object(self.frame.input_box, "SetFocus") as set_focus:
            self.frame.cursor_to_typing()
        set_focus.assert_not_called()
