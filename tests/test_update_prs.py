"""Release 9.29: update_prs.py changes only the "latest release" version in your comments."""

import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
