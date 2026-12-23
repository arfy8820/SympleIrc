# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Bring every open pull request up to date, from the project folder:

    python update_prs.py          do it
    python update_prs.py --check  only say what it would do

Run after every push to main and every published release (release 9.29). For
each open pull request it:

- merges the newest main into its branch, like GitHub's "Update branch" button.
  That works only if the person ticked "Allow edits by maintainers", and not
  when main and the branch change the same lines; then it says so and goes on.
- changes the version in your own comments that say "the latest release is now
  X", so they name the newest version. Not for a development version, such as
  9.41.1: the latest release is still the stable one.

It does the second for the merged pull requests in FOLLOWED too, such as 24, where
the Mac versions are talked about. Their branches are left alone.

It uses the gh program with your GitHub sign-in, and changes nothing else.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = "liseo21/SympleIrc"
OWNER = "liseo21"
FOLLOWED = (24,)  # merged, but people still read your comments there: the Mac builds
LATEST = re.compile(r"latest release is now (\d+\.\d+)", re.I)


def current_version() -> str:
    text = (ROOT / "src" / "simple_irc" / "app_info.py").read_text(encoding="utf-8")
    found = re.search(r'^VERSION = "([\d.]+)"', text, re.M)
    if not found:
        raise SystemExit("No VERSION in app_info.py.")
    return found.group(1)


def new_body(body: str, version: str) -> str | None:
    """The comment with the newest version, or None if it needs no change. Only the old
    "latest" version changes, not other versions it names, such as where a feature came."""
    if version.count(".") > 1:
        return None  # a development version, such as 9.41.1, is not the latest release
    found = LATEST.search(body)
    if not found or found.group(1) == version:
        return None
    old = re.escape(found.group(1))
    return re.sub(rf"(?<![\d.]){old}(?!\d)", version, body)


def gh(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", check=False)


def gh_json(*args: str) -> list[dict]:
    result = gh(*args)
    if result.returncode:
        raise SystemExit(result.stderr.strip() or "gh failed.")
    return json.loads(result.stdout or "[]")


def update_comments(number: str, version: str, checking: bool) -> int:
    """Correct the version in your comments on one pull request. Returns how many failed."""
    failed = 0
    comments = gh_json("api", f"repos/{REPO}/issues/{number}/comments", "--paginate")
    for comment in comments:
        if comment["user"]["login"] != OWNER:
            continue
        body = new_body(comment["body"], version)
        if body is None:
            continue
        if checking:
            print(f"  would change comment {comment['id']} to say {version}")
            continue
        path = f"repos/{REPO}/issues/comments/{comment['id']}"
        result = gh("api", "-X", "PATCH", path, "-f", f"body={body}")
        if result.returncode:
            failed += 1
            print(f"  comment {comment['id']} not changed: {result.stderr.strip()}")
        else:
            print(f"  comment {comment['id']} now says {version}")
    return failed


def main(argv: list[str]) -> int:
    checking = "--check" in argv
    version = current_version()
    prs = gh_json("pr", "list", "--repo", REPO, "--state", "open", "--json", "number,title")
    if not prs:
        print("No open pull requests.")
    failed = 0
    for pr in prs:
        number = str(pr["number"])
        print(f"Pull request {number}: {pr['title']}")
        if checking:
            print("  would merge the newest main into its branch")
        else:
            result = gh("pr", "update-branch", number, "--repo", REPO)
            if result.returncode:
                failed += 1
                reason = (result.stderr or result.stdout).strip().splitlines()
                print(f"  branch not updated: {reason[-1] if reason else 'no reason given'}")
            else:
                print("  branch up to date with main")
        failed += update_comments(number, version, checking)
    done = {pr["number"] for pr in prs}
    for followed in FOLLOWED:
        if followed not in done:
            print(f"Pull request {followed}, merged: only your comments are looked at")
            failed += update_comments(str(followed), version, checking)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
