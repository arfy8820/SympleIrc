# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Release 9.29: update_prs.py changes only the "latest release" version in your comments."""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import update_prs  # noqa: E402


class NewBodyTests(unittest.TestCase):
    def test_the_latest_version_changes(self):
        body = (
            "Mac support came in version 9.20. The latest release is now 9.27: "
            "https://github.com/x/releases/tag/v9.27\nBuild from the v9.27 tag. I'll add them to 9.27."
        )
        self.assertEqual(
            update_prs.new_body(body, "9.28"),
            "Mac support came in version 9.20. The latest release is now 9.28: "
            "https://github.com/x/releases/tag/v9.28\nBuild from the v9.28 tag. I'll add them to 9.28.",
        )

    def test_already_current(self):
        self.assertIsNone(update_prs.new_body("The latest release is now 9.28.", "9.28"))

    def test_no_latest_release(self):
        self.assertIsNone(update_prs.new_body("Thanks, version 9.20 has it.", "9.28"))

    def test_longer_versions_left_alone(self):
        body = "The latest release is now 9.2, after 9.21 and 9.20."
        self.assertEqual(
            update_prs.new_body(body, "9.28"), "The latest release is now 9.28, after 9.21 and 9.20."
        )

    def test_the_version_is_read(self):
        self.assertRegex(update_prs.current_version(), r"^\d+\.\d+(\.\d+)?$")

    def test_a_development_version_is_not_the_latest_release(self):
        self.assertIsNone(update_prs.new_body("The latest release is now 9.41.", "9.41.1"))


class FollowedTests(unittest.TestCase):
    """A merged pull request in FOLLOWED: your comments are corrected, and nothing else."""

    def run_with(self, prs, *argv):
        comments = [
            {"id": 1, "user": {"login": "liseo21"}, "body": "The latest release is now 9.27."},
            {"id": 2, "user": {"login": "someone"}, "body": "The latest release is now 9.27."},
            {"id": 3, "user": {"login": "liseo21"}, "body": "Thanks!"},
        ]
        done = mock.Mock(returncode=0, stdout="", stderr="")
        said = io.StringIO()
        with (
            mock.patch.object(update_prs, "FOLLOWED", (24,)),
            mock.patch.object(update_prs, "current_version", return_value="9.28"),
            mock.patch.object(
                update_prs, "gh_json", side_effect=lambda *a: prs if a[0] == "pr" else comments
            ),
            mock.patch.object(update_prs, "gh", return_value=done) as gh,
            contextlib.redirect_stdout(said),
        ):
            self.assertEqual(update_prs.main(list(argv)), 0)
        return [call.args for call in gh.call_args_list], said.getvalue()

    def test_only_your_comment_changes(self):
        calls, said = self.run_with([])
        self.assertEqual(len(calls), 1)
        self.assertIn("repos/liseo21/SympleIrc/issues/comments/1", calls[0])
        self.assertIn("body=The latest release is now 9.28.", calls[0])
        self.assertIn("Pull request 24", said)

    def test_check_changes_nothing(self):
        calls, said = self.run_with([], "--check")
        self.assertEqual(calls, [])
        self.assertIn("would change comment 1", said)

    def test_not_twice_when_open(self):
        calls, _ = self.run_with([{"number": 24, "title": "Mac"}])
        self.assertEqual([call[0] for call in calls], ["pr", "api"])


if __name__ == "__main__":
    unittest.main()
