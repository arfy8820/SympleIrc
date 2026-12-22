# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.49.3: spelling on Linux, with the Enchant library. A pretend one is used
here, so these run on any system; where Linux really has it, it is tried too."""

import ctypes
import os
import sys
import unittest
from unittest import mock

import support  # noqa: F401  (finds the program)

from simple_irc.ui import linux_spelling
from simple_irc.ui.linux_spelling import LinuxSpelling, best_language, words_in, your_language
from simple_irc.ui.spelling import Spelling


class PretendEnchant:
    """Knows three words, and gives back every list it lends."""

    known = (b"hello", b"don't", b"caf\xc3\xa9")

    def __init__(self, *tags):
        self.tags, self.asked, self.lent = tags, None, 0

    def enchant_broker_init(self):
        return 1

    def enchant_broker_list_dicts(self, _broker, tell, _data):
        for tag in self.tags:
            tell(tag, b"pretend", b"", b"", None)

    def enchant_broker_request_dict(self, _broker, tag):
        self.asked = tag
        return 2

    def enchant_dict_check(self, _dictionary, word, length):
        assert length == len(word)
        return -1 if word == b"broken" else int(word not in self.known)

    def enchant_dict_suggest(self, _dictionary, _word, _length, count):
        words = [f"word{n}".encode() for n in range(20)]
        ctypes.cast(count, ctypes.POINTER(ctypes.c_size_t))[0] = len(words)
        self.lent += 1
        return (ctypes.c_char_p * len(words))(*words)

    def enchant_dict_free_string_list(self, _dictionary, _words):
        self.lent -= 1


def checker(library):
    with (
        mock.patch.object(linux_spelling, "load_library", return_value=library),
        mock.patch.dict(os.environ, {"LC_ALL": "en_AU.UTF-8"}),
    ):
        return LinuxSpelling()


class LinuxSpellingTests(unittest.TestCase):
    def test_finds_the_misspelt_words(self):
        library = PretendEnchant(b"fr_FR", b"en_GB")
        spelling = checker(library)
        self.assertTrue(spelling.ready)
        self.assertEqual(library.asked, b"en_GB", "the nearest to Australian")
        text = "hello teh caf\u00e9, don\u2019t 'hello' broken \U0001f389 wrold"
        self.assertEqual([m.word(text) for m in spelling.check(text)], ["teh", "wrold"])
        self.assertEqual(spelling.check(""), [])

    def test_suggestions_are_given_back(self):
        library = PretendEnchant(b"en_AU")
        self.assertEqual(checker(library).suggest("teh"), [f"word{n}" for n in range(10)])
        self.assertEqual(library.lent, 0)

    def test_what_is_a_word(self):
        text = "it's 'quoted' mp3 a_b rock'n'roll dogs' 42 x"
        self.assertEqual(
            [w.word(text) for w in words_in(text)], ["it's", "quoted", "rock'n'roll", "dogs", "x"]
        )

    def test_nothing_installed(self):
        with mock.patch.object(linux_spelling, "load_library", side_effect=OSError):
            spelling = LinuxSpelling()
        self.assertFalse(spelling.ready)
        self.assertIn("Enchant", spelling.problem)
        self.assertEqual((spelling.check("teh"), spelling.suggest("teh")), ([], []))
        spelling = checker(PretendEnchant())
        self.assertFalse(spelling.ready)
        self.assertIn("no spelling dictionary", spelling.problem)

    def test_which_dictionary(self):
        self.assertEqual(best_language(["en_GB", "en_AU"], "en_AU"), "en_AU")
        self.assertEqual(best_language(["en-US", "de"], "de_AT"), "de")
        self.assertEqual(best_language(["en_US"], "fi_FI"), "en_US")
        self.assertEqual(best_language(["en_GB"], ""), "en_GB")
        self.assertEqual(best_language(["fr_FR"], "fi_FI"), "")

    def test_your_language(self):
        for value, language in (("en_AU.UTF-8", "en_AU"), ("de_DE@euro", "de_DE"), ("C.UTF-8", "")):
            with mock.patch.dict(os.environ, {"LC_ALL": value}):
                self.assertEqual(your_language(), language)

    def test_control_d_uses_it_on_linux(self):
        library = PretendEnchant(b"en_AU")
        with (
            mock.patch.object(sys, "platform", "linux"),
            mock.patch.object(linux_spelling, "load_library", return_value=library),
        ):
            self.assertIsInstance(Spelling(mock.Mock()).get_checker(), LinuxSpelling)

    @unittest.skipUnless(sys.platform == "linux", "Enchant is only on Linux")
    def test_the_real_one(self):
        spelling = LinuxSpelling()
        if not spelling.ready:
            self.skipTest(spelling.problem)
        text = "I definately like the weather, don't you?"
        self.assertEqual([m.word(text) for m in spelling.check(text)], ["definately"])
        self.assertIn("definitely", spelling.suggest("definately"))


if __name__ == "__main__":
    unittest.main()
