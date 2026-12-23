# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""The documents: USER-GUIDE.md is what docs/guide makes, the change log has one
section for each version, and no link between the documents leads nowhere."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import join_guide  # noqa: E402

LINK = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")


def links(document: Path) -> list[str]:
    """The .md files a document links to, as it writes them, leaving out web addresses."""
    found = LINK.findall(document.read_text(encoding="utf-8"))
    return [link for link in found if "://" not in link]


class GuideTests(unittest.TestCase):
    def test_the_guide_matches_its_topics(self):
        guide = join_guide.GUIDE.read_text(encoding="utf-8")
        self.assertTrue(
            guide == join_guide.joined(),
            "USER-GUIDE.md does not match docs/guide. Change the file in docs/guide, "
            "then run: python join_guide.py",
        )

    def test_every_topic_is_in_the_contents(self):
        topics = {path.name for path in join_guide.TOPICS.glob("*.md")} - {"README.md"}
        listed = [link for link in links(join_guide.TOPICS / "README.md") if "/" not in link]
        self.assertEqual(sorted(listed), sorted(topics))


class ChangeLogTests(unittest.TestCase):
    def test_each_version_has_one_section_newest_first(self):
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        versions = re.findall(r"^## Added in ([\d.]+)", text, re.M)
        numbers = [tuple(int(part) for part in version.split(".")) for version in versions]
        self.assertIn((1, 0), numbers)
        self.assertEqual(numbers, sorted(set(numbers), reverse=True))


class LinkTests(unittest.TestCase):
    def test_every_link_leads_somewhere(self):
        documents = [*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md")]
        for document in documents:
            for link in links(document):
                with self.subTest(document=document.name, link=link):
                    self.assertTrue((document.parent / link).is_file())


if __name__ == "__main__":
    unittest.main()
