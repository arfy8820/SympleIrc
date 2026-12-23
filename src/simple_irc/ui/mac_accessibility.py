# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Small AppKit bridge for native accessibility labels and spell checking."""

from __future__ import annotations

from ctypes import CDLL, CFUNCTYPE, Structure, c_bool, c_char_p, c_long, c_ulong, c_void_p
from functools import lru_cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import wx

_pointer = c_void_p


@lru_cache(maxsize=1)
def runtime():
    CDLL("/System/Library/Frameworks/AppKit.framework/AppKit")
    objc = CDLL("/usr/lib/libobjc.A.dylib")
    objc.objc_getClass.argtypes = [c_char_p]
    objc.objc_getClass.restype = _pointer
    objc.sel_registerName.argtypes = [c_char_p]
    objc.sel_registerName.restype = _pointer
    return objc


@lru_cache(maxsize=64)
def method(selector: bytes, result, *arguments):
    objc = runtime()
    send = CFUNCTYPE(result, _pointer, _pointer, *arguments)(("objc_msgSend", objc))
    name = objc.sel_registerName(selector)

    def call(receiver, *values):
        return send(receiver, name, *values)

    return call


def ns_string(text: str):
    # Explicit length preserves all UTF-8 bytes, including any embedded NUL.
    data = text.encode("utf-8")
    receiver = runtime().objc_getClass(b"NSString")
    allocated = method(b"alloc", _pointer)(receiver)
    value = method(b"initWithBytes:length:encoding:", _pointer, c_char_p, c_ulong, c_ulong)(
        allocated,
        data,
        len(data),
        4,  # NSUTF8StringEncoding
    )
    return method(b"autorelease", _pointer)(value)


def label(control: wx.Window, name: str) -> None:
    """Give VoiceOver a label on the Cocoa control behind a wx control."""
    if not (view := control.GetHandle()):
        return
    objc = runtime()
    setter = objc.sel_registerName(b"setAccessibilityLabel:")
    # List boxes are hosted in a scroll view. Label its document view too.
    scroll = objc.objc_getClass(b"NSScrollView")
    if method(b"isKindOfClass:", c_bool, _pointer)(view, scroll):
        inner = method(b"documentView", _pointer)(view)
        if inner and method(b"respondsToSelector:", c_bool, _pointer)(inner, setter):
            method(b"setAccessibilityLabel:", None, _pointer)(inner, ns_string(name))
    if method(b"respondsToSelector:", c_bool, _pointer)(view, setter):
        method(b"setAccessibilityLabel:", None, _pointer)(view, ns_string(name))


def label_named_fields(window: wx.Window) -> None:
    """Copy explicit wx field names to Cocoa, which does not expose wx names."""
    import wx

    for child in window.GetChildren():
        if isinstance(child, (wx.TextCtrl, wx.ListBox, wx.Choice, wx.SpinCtrl)):
            name = child.GetName()
            if name and name not in ("text", "listBox", "choice", "wxSpinCtrl"):
                label(child, name)
        else:
            label_named_fields(child)


class Range(Structure):
    _fields_ = [("location", c_ulong), ("length", c_ulong)]


class MacSpelling:
    def __init__(self) -> None:
        checker = runtime().objc_getClass(b"NSSpellChecker")
        self.checker = method(b"sharedSpellChecker", _pointer)(checker)
        self.problem = "" if self.checker else "macOS spelling is unavailable"

    @property
    def ready(self) -> bool:
        return bool(self.checker)

    def check(self, text: str):
        from simple_irc.ui.windows_spelling import Misspelt

        # AppKit uses UTF-16 offsets. Keep the mapping in Python character positions.
        boundaries = {0: 0}
        offset = 0
        for index, character in enumerate(text, 1):
            offset += 1 if ord(character) <= 0xFFFF else 2
            boundaries[offset] = index
        value = ns_string(text)
        check = method(b"checkSpellingOfString:startingAt:", Range, _pointer, c_long)
        found: list[Misspelt] = []
        start = 0
        while start < offset and len(found) < 1000:
            mistake = check(self.checker, value, start)
            end = mistake.location + mistake.length
            if not mistake.length or end <= start or end > offset:
                break
            first, last = boundaries.get(mistake.location), boundaries.get(end)
            if first is not None and last is not None:
                found.append(Misspelt(first, last - first))
            start = end
        return found

    def suggest(self, word: str) -> list[str]:
        value = ns_string(word)
        size = method(b"length", c_ulong)(value)
        language = method(b"language", _pointer)(self.checker)
        guesses = method(
            b"guessesForWordRange:inString:language:inSpellDocumentWithTag:",
            _pointer,
            Range,
            _pointer,
            _pointer,
            c_long,
        )(self.checker, Range(0, size), value, language, 0)
        get = method(b"objectAtIndex:", _pointer, c_ulong)
        utf8 = method(b"UTF8String", c_char_p)
        return [
            utf8(get(guesses, index)).decode("utf-8")
            for index in range(min(10, method(b"count", c_ulong)(guesses)))
        ]
