"""scripts/changed.py: which packages a change touches (research R6)."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("changed", ROOT / "scripts" / "changed.py")
changed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(changed)

PACKAGES = ["figpress", "figpress-apps", "figpress-bokeh", "figpress-plotly"]


class ChangedTest(unittest.TestCase):
    def select(self, *paths, shared=("figpress-bokeh", "figpress-plotly")):
        return changed.select(paths, PACKAGES, shared)

    def test_one_package(self):
        self.assertEqual(self.select("packages/figpress-bokeh/README.md"),
                         {"packages": ["figpress-bokeh"], "site": False})

    def test_two_packages(self):
        r = self.select("packages/figpress-bokeh/a.py", "packages/figpress-plotly/b.py", "packages/figpress-bokeh/c.py")
        self.assertEqual(r["packages"], ["figpress-bokeh", "figpress-plotly"])

    def test_root_documents_select_nothing(self):
        for p in ("AGENTS.md", "README.md", "LICENSE", "specs/002-monorepo/tasks.md", ".specify/memory/constitution.md",
                  ".claude/skills/x/SKILL.md"):
            with self.subTest(p):
                self.assertEqual(self.select(p), {"packages": [], "site": False})

    def test_shared_automation_selects_everything(self):
        for p in (".github/workflows/ci.yml", "scripts/tag.py", ".gitignore"):
            with self.subTest(p):
                self.assertEqual(self.select(p), {"packages": PACKAGES, "site": True})

    def test_shared_code_selects_its_dependants_only(self):
        for p in ("shared/mathtext.py", "shared/tests/test_mathtext.py", "shared/manifest.json"):
            with self.subTest(p):
                self.assertEqual(self.select(p), {"packages": ["figpress-bokeh", "figpress-plotly"], "site": False})

    def test_shared_code_and_apps_select_both_dependants_and_apps(self):
        r = self.select("shared/fonts_core.py", "packages/figpress-apps/a.js")
        self.assertEqual(r, {"packages": ["figpress-apps", "figpress-bokeh", "figpress-plotly"], "site": False})

    def test_a_manifest_naming_a_missing_package_selects_everything(self):
        self.assertEqual(self.select("shared/mathtext.py", shared=("figpress-plotly", "figpress-gone")),
                         {"packages": PACKAGES, "site": True})
        self.assertEqual(self.select("shared/mathtext.py", shared=None), {"packages": PACKAGES, "site": True})

    def test_the_manifest_in_the_repository_names_real_packages(self):
        self.assertEqual(changed.shared_users(ROOT), {"figpress-bokeh", "figpress-plotly"})

    def test_the_site_and_the_family_list(self):
        self.assertEqual(self.select("site/style.css"), {"packages": [], "site": True})
        self.assertEqual(self.select("tests/test_site.py"), {"packages": [], "site": True})
        self.assertEqual(self.select("packages/figpress/family.json"), {"packages": ["figpress"], "site": True})

    def test_a_folder_that_is_not_a_package_selects_everything(self):
        self.assertEqual(self.select("packages/figpress-new/x.py")["packages"], PACKAGES)

    def test_nothing_changed_nothing_selected(self):
        self.assertEqual(self.select(), {"packages": [], "site": False})


if __name__ == "__main__":
    unittest.main()
