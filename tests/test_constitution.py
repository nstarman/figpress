"""scripts/check_constitution.py: the merged constitution keeps every principle of the four originals
(specs/002-monorepo, T039). The originals are read from the revision just before the merge."""

import importlib.util
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_constitution", ROOT / "scripts" / "check_constitution.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)

SAMPLE = """# X Constitution

Intro.

## Core Principles

### I. First thing

- A rule that
  wraps.

### II. Second thing

- Another.

## Governance

- Not a principle.
"""


class ParseTest(unittest.TestCase):
    def test_principles_are_the_roman_numeral_sections(self):
        p = cc.principles(SAMPLE)
        self.assertEqual([h for h, _ in p], ["I. First thing", "II. Second thing"])
        self.assertEqual(p[0][1], "- A rule that wraps.")  # whitespace collapsed

    def test_a_principle_is_found_whole_or_reported(self):
        merged = SAMPLE.replace("Another.", "Another.\n\n*Amended: x.*") + "\n## Y\n"
        self.assertEqual(cc.missing([("X", SAMPLE)], merged), [])  # verbatim plus an amendment note is fine
        changed = SAMPLE.replace("- Another.", "- Different.")
        self.assertEqual(cc.missing([("X", SAMPLE)], changed), ["X: II. Second thing"])
        dropped = SAMPLE.split("### II.")[0]
        self.assertEqual(cc.missing([("X", SAMPLE)], dropped), ["X: II. Second thing"])

    def test_an_amended_principle_must_keep_its_heading_but_may_change_its_text(self):
        changed = SAMPLE.replace("- Another.", "- Different.")
        self.assertEqual(cc.missing([("X", SAMPLE)], changed, amended={"X": {"II. Second thing"}}), [])
        self.assertEqual(cc.missing([("X", SAMPLE)], SAMPLE.split("### II.")[0], amended={"X": {"II. Second thing"}}),
                         ["X: II. Second thing"])


@unittest.skipUnless(subprocess.run(["git", "cat-file", "-e", cc.BASE], cwd=ROOT, capture_output=True).returncode == 0,
                     "the revision before the merge is not in this checkout (a shallow clone)")
class RepositoryTest(unittest.TestCase):
    def test_the_merged_constitution_has_every_principle_of_the_originals(self):
        self.assertEqual(cc.missing(cc.originals(ROOT), (ROOT / ".specify/memory/constitution.md").read_text(), cc.AMENDED), [])


if __name__ == "__main__":
    unittest.main()
