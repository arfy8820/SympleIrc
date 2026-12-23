# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Speaking with Linux screen readers without holding up the program (release 9.50, Linux only).

The screen reader asks this program questions while it answers it: after a key press,
where is the cursor now? If the program waited for the reader at that moment, each
waited for the other for two and a half seconds, and what was to be said could be lost.
So the words go to the screen reader from a thread of their own, one at a time and in order."""

from __future__ import annotations

import queue
import threading
from collections.abc import Callable


class OrcaQueue:
    def __init__(self) -> None:
        self.waiting: queue.Queue[Callable[[], None]] = queue.Queue()
        self.report: Callable[[str], None] | None = None  # told of a real speech error
        self.thread: threading.Thread | None = None

    def add(self, speak: Callable[[], None], interrupt: bool) -> None:
        """Call speak soon. interrupt: what is still waiting is not said any more."""
        while interrupt:
            try:
                self.waiting.get_nowait()
            except queue.Empty:
                break
            self.waiting.task_done()
        self.waiting.put(speak)
        if self.thread is None:
            self.thread = threading.Thread(target=self.run, name="Linux screen reader speech", daemon=True)
            self.thread.start()

    def run(self) -> None:
        while True:
            speak = self.waiting.get()
            try:
                speak()
            except Exception as error:
                if self.report is not None:
                    self.report(str(error))
            finally:
                self.waiting.task_done()
