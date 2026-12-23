# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Make USER-GUIDE.md from the files in docs/guide, from the project folder:

    python join_guide.py          write USER-GUIDE.md
    python join_guide.py --check  only say whether it is up to date

The guide is written in docs/guide, one file for each topic. The program comes with
the whole guide as one file, so this joins them. The contents page,
docs/guide/README.md, gives the order: its headings with two # signs become the
guide's parts, and each link brings in that topic. Its headings with three # signs
only group the list, and are left out.

tests/test_documents.py fails if USER-GUIDE.md is not what this makes.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOPICS = ROOT / "docs" / "guide"
GUIDE = ROOT / "USER-GUIDE.md"
TOPIC_LINK = re.compile(r"^- \[.+\]\(([\w-]+\.md)\)$")


def joined() -> str:
    """The whole guide, as USER-GUIDE.md should be."""
    pieces: list[str] = []
    in_a_part = False
    for line in (TOPICS / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            pieces.append(line)
            in_a_part = True
        elif link := TOPIC_LINK.match(line):
            topic = (TOPICS / link[1]).read_text(encoding="utf-8").strip()
            # The topic's own heading has one # sign. In the guide, the first is the
            # guide's title, and the rest go under it, or under their part.
            signs = "" if not pieces else "##" if in_a_part else "#"
            # Links out of docs/guide start from the project folder in the guide.
            pieces.append(signs + topic.replace("](../../", "]("))
    return "\n\n\n".join(pieces) + "\n"


def main() -> int:
    guide = joined()
    if GUIDE.is_file() and GUIDE.read_text(encoding="utf-8") == guide:
        print("USER-GUIDE.md is up to date.")
        return 0
    if "--check" in sys.argv[1:]:
        print("USER-GUIDE.md does not match docs/guide. Run: python join_guide.py")
        return 1
    GUIDE.write_text(guide, encoding="utf-8", newline="\n")
    print("USER-GUIDE.md is made again from docs/guide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
