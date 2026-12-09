"""scripts/check_links.py: relative links in tracked Markdown resolve (research R8)."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_links", ROOT / "scripts" / "check_links.py")
check_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_links)


def write(root: Path, name: str, text: str):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


class LinksTest(unittest.TestCase):
    def problems(self, files: dict[str, str]):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in files.items():
                write(root, name, text)
            return check_links.problems(root, [root / n for n in files if n.endswith(".md")])

    def test_good_links(self):
        self.assertEqual(self.problems({
            "a/spec.md": "[plan](plan.md) and [up](../README.md#top) and [dir](../a/)",
            "a/plan.md": "x", "README.md": "x"}), [])

    def test_a_missing_target_is_named_with_its_file_and_line(self):
        p = self.problems({"a/spec.md": "line one\nsee [it](../figpress-plotly/research.md)\n"})
        self.assertEqual(len(p), 1)
        self.assertIn("a/spec.md:2", p[0])
        self.assertIn("../figpress-plotly/research.md", p[0])

    def test_external_anchor_only_and_code_are_ignored(self):
        self.assertEqual(self.problems({"a.md": "[x](https://example.com/nope) [y](#section) [m](mailto:a@b.c)\n"
                                                "```\n[z](missing.md)\n```\n`[w](missing.md)`\n"}), [])

    def test_images_and_titles(self):
        self.assertEqual(self.problems({"a.md": '![fig](img.png) [t](b.md "a title")', "img.png": "", "b.md": "x"}), [])

    def test_the_repository_has_no_broken_links(self):
        self.assertEqual(check_links.problems(ROOT, check_links.tracked_markdown(ROOT)), [])


if __name__ == "__main__":
    unittest.main()
