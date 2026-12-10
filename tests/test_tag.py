"""scripts/tag.py: a release tag names one package and one version (research R4, R5)."""

import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("tag", ROOT / "scripts" / "tag.py")
tag = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tag)


class TagTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.packages = Path(self.tmp.name)
        for name in ("figpress", "figpress-bokeh"):
            (self.packages / name).mkdir()
        self.addCleanup(self.tmp.cleanup)

    def test_package_and_version(self):
        self.assertEqual(tag.parse("figpress-bokeh/v2026.12.15", self.packages), ("figpress-bokeh", "v2026.12.15"))
        self.assertEqual(tag.parse("figpress/v2026.12.15.2", self.packages), ("figpress", "v2026.12.15.2"))

    def test_a_follow_up_may_start_at_one(self):
        # figpress-apps numbers its bug-fix releases .1, .2, ...; each package's own version.py
        # enforces its own convention (the others start a same-day follow-up at 2)
        self.assertEqual(tag.parse("figpress/v2026.12.15.1", self.packages), ("figpress", "v2026.12.15.1"))

    def test_the_longer_name_is_not_the_shorter(self):
        # `figpress-bokeh/…` must never be read as `figpress` (why the tag has a slash, not a hyphen)
        self.assertEqual(tag.parse("figpress-bokeh/v2026.01.02", self.packages)[0], "figpress-bokeh")

    def test_refused_with_a_reason(self):
        for bad, reason in [("v2026.12.01", "no package"), ("figpress-demo/v2026.12.15", "figpress-demo"),
                            ("figpress/v2026.13.40", "date"), ("figpress/v2026.12.15.0", "starts at 1"),
                            ("figpress/2026.12.15", "vYYYY.MM.DD"), ("figpress/v2026.12.15.2.3", "vYYYY.MM.DD"),
                            ("../x/v2026.12.15", "no package")]:
            with self.subTest(bad), self.assertRaisesRegex(ValueError, reason):
                tag.parse(bad, self.packages)

    def test_cli_prints_outputs_for_github_actions(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(tag.main(["figpress-bokeh/v2026.12.15"], self.packages), 0)
        self.assertEqual(out.getvalue().split(), ["package=figpress-bokeh", "tag=v2026.12.15"])
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(tag.main(["nope/v2026.12.15"], self.packages), 1)
        self.assertEqual(out.getvalue(), "")  # nothing reaches $GITHUB_OUTPUT when a tag is refused
        self.assertIn("nope", err.getvalue())


if __name__ == "__main__":
    unittest.main()
