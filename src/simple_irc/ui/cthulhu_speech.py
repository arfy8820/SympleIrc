# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Send speech straight to Cthulhu's own D-Bus service (release 9.61).

No Prism Orca compatibility backend or extra package is needed. The Cthulhu service
already uses the current session bus and GTK/AT-SPI desktop session.
"""

from __future__ import annotations

from collections.abc import Sequence

from simple_irc.ui.linux_idle import Ask, bus_ask

SERVICE = "org.stormux.Cthulhu1.Service"
PATH = "/org/stormux/Cthulhu1/Service"


def _ask(ask: Ask, method: str, arguments: Sequence[object] = ()) -> object:
    return ask(False, SERVICE, PATH, SERVICE, method, arguments)


def available(ask: Ask | None = None) -> bool:
    """Whether the native Cthulhu D-Bus service answers without being started."""
    ask = ask or bus_ask
    try:
        return isinstance(_ask(ask, "GetVersion"), str)
    except OSError:
        return False


class CthulhuSpeaker:
    """A small speaker backed by Cthulhu's native D-Bus commands."""

    name = "Cthulhu"

    def __init__(self, ask: Ask | None = None) -> None:
        self.ask = ask or bus_ask
        ask = self.ask
        if not isinstance(_ask(ask, "GetVersion"), str):
            raise OSError("Cthulhu did not give its version")

    def call(self, method: str, arguments: Sequence[object] = ()) -> None:
        """Call a native Cthulhu method and raise if it declines the request."""
        if _ask(self.ask, method, arguments) is not True:
            raise OSError(f"Cthulhu did not accept {method}")

    def speak(self, text: str, interrupt: bool = False) -> None:
        self.call("SpeakText", (text, interrupt))

    def output(self, text: str, interrupt: bool = False) -> None:
        if interrupt:
            self.stop()
        self.call("PresentMessage", (text,))

    def stop(self) -> None:
        self.call("CancelSpeech")
