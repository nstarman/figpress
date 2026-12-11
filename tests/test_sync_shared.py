"""scripts/sync_shared.py: one source copied into each package, and a check that no copy drifts
(specs/003-shared-figure-core/contracts/sync-shared.md)."""

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sync_shared", ROOT / "scripts" / "sync_shared.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)

HEADER = "# Generated from shared/{} by scripts/sync_shared.py; edit the source, not this file.\n"


class Repo:
    """A temporary repository: shared/mod.py copied into two packages."""

    def __init__(self, entries=None):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for p in ("one", "two"):
            (self.root / "packages" / p / "src").mkdir(parents=True)
        (self.root / "shared").mkdir()
        (self.root / "shared" / "mod.py").write_text("X = 1\n", encoding="utf-8")
        self.manifest(entries if entries is not None else [
            {"source": "shared/mod.py", "copies": {"one": "src/_mod.py", "two": "src/_mod.py"}}])

    def manifest(self, entries):
        (self.root / "shared" / "manifest.json").write_text(json.dumps({"shared": entries}), encoding="utf-8")

    def copy(self, pkg):
        return self.root / "packages" / pkg / "src" / "_mod.py"

    def run(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = sync.main(list(args), root=self.root)
        return code, out.getvalue(), err.getvalue()

    def close(self):
        self.tmp.cleanup()


class SyncSharedTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.addCleanup(self.repo.close)

    def test_write_creates_each_copy_with_the_header_then_the_source(self):
        self.assertEqual(self.repo.run()[0], 0)
        for p in ("one", "two"):
            self.assertEqual(self.repo.copy(p).read_text(encoding="utf-8"), HEADER.format("mod.py") + "X = 1\n")

    def test_write_twice_gives_identical_bytes(self):
        self.repo.run()
        first = self.repo.copy("one").read_bytes()
        self.repo.run()
        self.assertEqual(self.repo.copy("one").read_bytes(), first)

    def test_check_passes_when_current(self):
        self.repo.run()
        self.assertEqual(self.repo.run("--check"), (0, "", ""))

    def test_check_names_a_changed_copy_and_a_missing_one(self):
        self.repo.run()
        self.repo.copy("one").write_text("X = 2\n", encoding="utf-8")
        self.repo.copy("two").unlink()
        code, out, _ = self.repo.run("--check")
        self.assertEqual(code, 1)
        self.assertIn("drift: packages/one/src/_mod.py differs from shared/mod.py", out)
        self.assertIn("drift: packages/two/src/_mod.py differs from shared/mod.py", out)

    def test_check_writes_nothing(self):
        self.repo.run("--check")
        self.assertFalse(self.repo.copy("one").exists())

    def test_a_changed_source_is_drift_until_written(self):
        self.repo.run()
        (self.repo.root / "shared" / "mod.py").write_text("X = 3\n", encoding="utf-8")
        self.assertEqual(self.repo.run("--check")[0], 1)
        self.repo.run()
        self.assertEqual(self.repo.run("--check")[0], 0)

    def rule(self, entries, text):
        repo = Repo(entries)
        self.addCleanup(repo.close)
        code, _, err = repo.run("--check")
        self.assertEqual(code, 2)
        self.assertIn(text, err)

    def test_rule_missing_source(self):
        self.rule([{"source": "shared/nope.py", "copies": {"one": "src/a.py"}}], "shared/nope.py")

    def test_rule_copy_outside_its_package(self):
        self.rule([{"source": "shared/mod.py", "copies": {"one": "../two/src/a.py"}}], "outside")

    def test_rule_two_entries_one_path(self):
        e = {"source": "shared/mod.py", "copies": {"one": "src/a.py"}}
        self.rule([e, e], "twice")

    def test_rule_missing_package(self):
        self.rule([{"source": "shared/mod.py", "copies": {"three": "src/a.py"}}], "packages/three")

    def test_the_repository_agrees_with_itself(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sync.main(["--check"], root=ROOT)
        self.assertEqual((code, out.getvalue()), (0, ""))

    def test_no_shared_code_is_pasted_a_second_time(self):
        """SC-007: what the manifest shares is defined only in its copies, never again in a package."""
        shared_defs = ("def runs(", "class FontsBase", "def _frame(", "def _metrics(", "def dejavu_files(")
        copies = {t for t, _, _ in sync.plan(ROOT)[0]}
        for path in (ROOT / "packages").glob("*/src/*/*.py"):
            rel = path.relative_to(ROOT)
            text = path.read_text(encoding="utf-8")
            if rel not in copies:
                self.assertFalse([d for d in shared_defs if d in text], f"{rel} defines shared code itself")


if __name__ == "__main__":
    unittest.main()
