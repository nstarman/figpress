"""scripts/check_inventory.py: the parts that need no network."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_inventory", ROOT / "scripts" / "check_inventory.py")
inv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inv)

NEW = "https://nstarkman.space/figpress/apps/"


class InventoryTest(unittest.TestCase):
    def test_followed_to_the_new_address(self):
        self.assertTrue(inv.redirects_to(200, NEW + "globe/", "<html>", NEW))

    def test_a_page_that_sends_the_reader_there(self):
        page = '<meta http-equiv="refresh" content="0; url=/figpress/apps/">'
        self.assertTrue(inv.redirects_to(404, "https://nstarkman.space/figpress-apps/x/", page, NEW))
        script = "<script>location.replace('/figpress/apps/' + rest)</script>"
        self.assertTrue(inv.redirects_to(404, "https://nstarkman.space/figpress-apps/x/", script, NEW))

    def test_a_plain_page_is_not_a_redirect(self):
        self.assertFalse(inv.redirects_to(200, "https://nstarkman.space/figpress-apps/", "<h1>gallery</h1>", NEW))
        self.assertFalse(inv.redirects_to(404, "https://nstarkman.space/figpress-apps/x", "Not found", NEW))

    def test_pins_become_tree_addresses(self):
        manifest = {"plugins": [
            {"name": "a", "source": {"source": "git-subdir", "url": "nstarman/figpress-apps",
                                      "path": "skills/figpress-apps", "ref": "v2026.11.01"}},
            {"name": "b", "source": "./graphify-setup"},
            {"name": "c", "source": {"url": "nstarman/other", "path": "x", "ref": "r"}}]}
        self.assertEqual(inv.pin_urls(manifest),
                         ["https://github.com/nstarman/figpress-apps/tree/v2026.11.01/skills/figpress-apps"])


if __name__ == "__main__":
    unittest.main()
