# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Spelling on Linux, with Enchant: the library most Linux desktops have for it,
which uses whichever dictionaries are installed (release 9.49.3). It is reached
through ctypes, so it is not needed to run the program. It uses your Linux language,
or another kind of it (en_GB for en_AU), or else American English. Nothing is added
to Enchant's own word list: your own words are kept by spelling.py."""

from __future__ import annotations

import ctypes
import os
import unicodedata
from ctypes import POINTER, byref, c_char_p, c_int, c_size_t, c_ssize_t, c_void_p

from simple_irc.ui.windows_spelling import MAX_SUGGESTIONS, Misspelt

LIBRARY = "libenchant-2.so.2"
MAX_FOUND = 1000
NO_LIBRARY = "Linux needs its Enchant package for that, and a dictionary, such as hunspell for English"
NO_DICTIONARY = (
    "Linux has no spelling dictionary for your language. Install one, such as hunspell for English"
)
APOSTROPHES = "'\u2019"
Describe = ctypes.CFUNCTYPE(None, c_char_p, c_char_p, c_char_p, c_char_p, c_void_p)


def load_library():
    """Enchant, ready to call. Raises OSError or AttributeError if it is not there."""
    library = ctypes.CDLL(LIBRARY)
    for name, result, arguments in (
        ("enchant_broker_init", c_void_p, ()),
        ("enchant_broker_list_dicts", None, (c_void_p, Describe, c_void_p)),
        ("enchant_broker_request_dict", c_void_p, (c_void_p, c_char_p)),
        ("enchant_dict_check", c_int, (c_void_p, c_char_p, c_ssize_t)),
        ("enchant_dict_suggest", POINTER(c_char_p), (c_void_p, c_char_p, c_ssize_t, POINTER(c_size_t))),
        ("enchant_dict_free_string_list", None, (c_void_p, POINTER(c_char_p))),
    ):
        function = getattr(library, name)
        function.restype, function.argtypes = result, arguments
    return library


def your_language() -> str:
    """Such as en_AU, from what Linux was told; "" if it was told nothing useful."""
    for name in ("LC_ALL", "LC_CTYPE", "LANG"):
        if value := os.environ.get(name, ""):
            code = value.split(".")[0].split("@")[0]
            return "" if code in ("C", "POSIX") else code
    return ""


def best_language(installed: list[str], wanted: str) -> str:
    """The dictionary to use: yours, another kind of your language, or English. "" for none."""
    by_code = {tag.replace("-", "_").lower(): tag for tag in sorted(installed)}
    for language in (wanted or "en_US", "en_US"):
        code = language.replace("-", "_").lower()
        short = code.split("_")[0]
        if found := by_code.get(code) or by_code.get(short):
            return found
        for other, tag in by_code.items():
            if other.startswith(short + "_"):
                return tag
    return ""


def words_in(text: str) -> list[Misspelt]:
    """Where each word is. Words with a number or _ in them are left out."""
    found: list[Misspelt] = []
    start = None
    for index in range(len(text) + 1):
        character = text[index] if index < len(text) else " "
        inside = character == "_" or unicodedata.category(character)[0] in "LMN"
        if not inside and character in APOSTROPHES and start is not None:
            after = text[index + 1 : index + 2]
            inside = after.isalpha()  # as in don't, but not a closing quote mark
        if inside and start is None:
            start = index
        elif not inside and start is not None:
            word = text[start:index]
            if not any(c == "_" or unicodedata.category(c)[0] == "N" for c in word):
                found.append(Misspelt(start, index - start))
            start = None
    return found


def as_bytes(word: str) -> bytes:
    return word.replace("\u2019", "'").encode("utf-8")


class LinuxSpelling:
    """One spell checker, for your Linux language. Use it on the window's thread."""

    def __init__(self) -> None:
        self.dictionary: int | None = None
        self.language = ""
        self.problem = ""
        try:
            self.library = load_library()
            self.broker = self.library.enchant_broker_init()
        except (AttributeError, OSError):
            self.problem = NO_LIBRARY
            return
        self.language = best_language(self.installed(), your_language())
        if self.language:
            self.dictionary = self.library.enchant_broker_request_dict(self.broker, self.language.encode())
        if not self.dictionary:
            self.problem = NO_DICTIONARY

    def installed(self) -> list[str]:
        tags: list[str] = []

        def note(tag, _name, _description, _file, _data) -> None:
            tags.append(tag.decode("utf-8", "replace"))

        self.library.enchant_broker_list_dicts(self.broker, Describe(note), None)
        return tags

    @property
    def ready(self) -> bool:
        return bool(self.dictionary)

    def check(self, text: str) -> list[Misspelt]:
        """Where the misspelt words are in text."""
        if not self.dictionary:
            return []
        found: list[Misspelt] = []
        for place in words_in(text):
            word = as_bytes(place.word(text))
            # More than 0 is misspelt; less is Enchant not managing, which is no mistake of yours.
            if self.library.enchant_dict_check(self.dictionary, word, len(word)) > 0:
                found.append(place)
                if len(found) == MAX_FOUND:
                    break
        return found

    def suggest(self, word: str) -> list[str]:
        """Spellings Enchant suggests for word, best first."""
        if not self.dictionary or not word:
            return []
        count = c_size_t()
        data = as_bytes(word)
        words = self.library.enchant_dict_suggest(self.dictionary, data, len(data), byref(count))
        if not words:
            return []
        try:
            return [
                (words[index] or b"").decode("utf-8", "replace")
                for index in range(min(count.value, MAX_SUGGESTIONS))
            ]
        finally:
            self.library.enchant_dict_free_string_list(self.dictionary, words)
