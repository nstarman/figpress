"""site/build_pages.py: the website plus the gallery of the latest figpress-apps release."""

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))  # build_pages imports build_site
spec = importlib.util.spec_from_file_location("build_pages", ROOT / "site" / "build_pages.py")
build_pages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_pages)


class LatestReleaseTest(unittest.TestCase):
    def test_the_newest_dated_release(self):
        tags = ["figpress-apps/v0.2.0", "figpress-apps/v2026.10.28", "figpress-apps/v2026.11.08",
                "figpress-apps/v2026.11.05", "figpress-apps/v2026.11.01.1"]
        self.assertEqual(build_pages.latest_release(tags), "figpress-apps/v2026.11.08")

    def test_a_same_day_follow_up_is_newer(self):
        tags = ["figpress-apps/v2026.11.08", "figpress-apps/v2026.11.08.2", "figpress-apps/v2026.11.08.10",
                "figpress-apps/v2026.11.08.3"]
        self.assertEqual(build_pages.latest_release(tags), "figpress-apps/v2026.11.08.10")

    def test_other_packages_and_bare_tags_are_ignored(self):
        tags = ["figpress/v2026.12.09", "figpress-bokeh/v2026.12.10", "v2026.11.08", "figpress-apps/v0.1.0",
                "figpress-apps/vnext", "versions/figpress-apps/v2026.11.01.x"]
        self.assertIsNone(build_pages.latest_release(tags))

    def test_no_tags(self):
        self.assertIsNone(build_pages.latest_release([]))


if __name__ == "__main__":
    unittest.main()
