# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Read FastPlay's VoiceOver status field through the macOS Accessibility API."""

from __future__ import annotations

from ctypes import CDLL, POINTER, byref, c_bool, c_char_p, c_float, c_int, c_ulong, c_void_p

from simple_irc.ui.fastplay_media import TITLE_PREFIX, playback
from simple_irc.ui.mac_accessibility import method, ns_string, runtime

_P = c_void_p
APP_ID = "com.fastplay.macos"


class Accessibility:
    def __init__(self) -> None:
        system = CDLL("/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices")
        self.trusted = system.AXIsProcessTrusted
        self.trusted.argtypes, self.trusted.restype = (), c_bool
        self.app = system.AXUIElementCreateApplication
        self.app.argtypes, self.app.restype = (c_int,), _P
        self.timeout = system.AXUIElementSetMessagingTimeout
        self.timeout.argtypes, self.timeout.restype = (_P, c_float), c_int
        self.copy = system.AXUIElementCopyAttributeValue
        self.copy.argtypes, self.copy.restype = (_P, _P, POINTER(_P)), c_int
        cf = CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        self.release = cf.CFRelease
        self.release.argtypes, self.release.restype = (_P,), None

    def attribute(self, element: int, key: str) -> int | None:
        value = _P()
        return value.value if self.copy(element, ns_string(key), byref(value)) == 0 else None

    def text(self, element: int, key: str) -> str:
        if not (value := self.attribute(element, key)):
            return ""
        try:
            responds = method(b"respondsToSelector:", c_bool, _P)
            utf8 = runtime().sel_registerName(b"UTF8String")
            if responds(value, utf8):
                return (method(b"UTF8String", c_char_p)(value) or b"").decode("utf-8", "replace")
            return ""
        finally:
            self.release(value)

    def children(self, element: int, key: str, limit: int):
        if not (array := self.attribute(element, key)):
            return
        try:
            count = method(b"count", c_ulong)(array)
            at = method(b"objectAtIndex:", _P, c_ulong)
            for index in range(min(limit, count)):
                yield at(array, index)
        finally:
            self.release(array)

    def window_playback(self, window: int) -> tuple[str, str] | None:
        title = self.text(window, "AXTitle")
        if not title.startswith(TITLE_PREFIX):
            return None
        for status in self.static_texts(window, depth=3):
            # The status field includes the volume and playback state. Other
            # static text includes the track title and must never be read as state.
            if "Vol:" in status and (found := playback(title, status)):
                return found
        return None

    def static_texts(self, element: int, depth: int):
        if not depth:
            return
        for child in self.children(element, "AXChildren", limit=16):
            if self.text(child, "AXRole") == "AXStaticText":
                yield self.text(child, "AXValue")
            else:
                yield from self.static_texts(child, depth - 1)


def current() -> tuple[str, str] | None:
    """Return FastPlay's local playback state, or raise for denied access."""
    objc = runtime()
    pool = method(b"new", _P)(objc.objc_getClass(b"NSAutoreleasePool"))
    try:
        cls = objc.objc_getClass(b"NSRunningApplication")
        running = method(b"runningApplicationsWithBundleIdentifier:", _P, _P)(cls, ns_string(APP_ID))
        if not method(b"count", c_ulong)(running):
            return None
        ax = Accessibility()
        if not ax.trusted():
            raise OSError("FastPlay reporting needs macOS Accessibility permission for Simple IRC.")
        player = method(b"objectAtIndex:", _P, c_ulong)(running, 0)
        pid = method(b"processIdentifier", c_int)(player)
        app = ax.app(pid)
        if not app:
            return None
        try:
            ax.timeout(app, 0.3)
            for window in ax.children(app, "AXWindows", limit=4):
                if found := ax.window_playback(window):
                    return found
        finally:
            ax.release(app)
        return None
    finally:
        method(b"drain", None)(pool)
