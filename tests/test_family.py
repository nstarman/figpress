"""scripts/check_family.py: packages/ and family.json agree (research R9), and they do now."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_family", ROOT / "scripts" / "check_family.py")
check_family = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_family)


def member(name, npm=False):
    indexes = {"pypi": name}
    if npm:
        indexes["npm"] = f"@nstarkman/{name}"
    return {"name": name, "purpose": "x", "repository": "r", "docs": "d", "indexes": indexes, "released": True}


def tree(root: Path, members, folders, npm=(), private=()):
    (root / "packages" / "figpress").mkdir(parents=True, exist_ok=True)
    (root / "packages" / "figpress" / "family.json").write_text(json.dumps({"members": members}))
    for name in folders:
        d = root / "packages" / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "pyproject.toml").write_text(f'[project]\nname = "{name}"\n')
        if name in npm:
            (d / "package.json").write_text(json.dumps({"name": f"@nstarkman/{name}"}))
        if name in private:  # a package.json that only lets `node --test` run: not an npm package
            (d / "package.json").write_text(json.dumps({"private": True, "type": "module"}))


class FamilyTest(unittest.TestCase):
    def check(self, members, folders, npm=(), private=()):
        with tempfile.TemporaryDirectory() as tmp:
            tree(Path(tmp), members, folders, npm, private)
            return check_family.problems(Path(tmp), pending=())

    def test_agreeing(self):
        # `figpress` is the list's home and need not be a member; it may be, with matching names
        self.assertEqual(self.check([member("figpress-bokeh")], ["figpress", "figpress-bokeh"]), [])

    def test_a_private_package_json_is_not_an_npm_package(self):
        self.assertEqual(self.check([member("figpress-bokeh")], ["figpress", "figpress-bokeh"],
                                    private=["figpress-bokeh"]), [])
        p = self.check([member("figpress-bokeh", npm=True)], ["figpress", "figpress-bokeh"], private=["figpress-bokeh"])
        self.assertTrue(any("npm" in line and "private" in line for line in p), p)

    def test_the_home_package_may_be_listed_with_npm(self):
        self.assertEqual(self.check([member("figpress", npm=True)], ["figpress"], npm=["figpress"]), [])

    def test_pending_members_may_lack_a_folder_until_imported(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree(Path(tmp), [member("figpress-plotly")], ["figpress"])
            self.assertEqual(check_family.problems(Path(tmp), pending={"figpress-plotly"}), [])
            self.assertEqual(len(check_family.problems(Path(tmp), pending=())), 1)

    def test_a_folder_not_in_the_list_is_named(self):
        p = self.check([member("figpress-bokeh")], ["figpress", "figpress-bokeh", "figpress-demo"])
        self.assertEqual(len(p), 1)
        self.assertIn("packages/figpress-demo", p[0])

    def test_a_member_without_a_folder_is_named(self):
        p = self.check([member("figpress-ghost")], ["figpress"])
        self.assertTrue(any("figpress-ghost" in line and "no folder" in line for line in p), p)

    def test_a_renamed_package_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tree(root, [member("figpress"), member("figpress-bokeh")], ["figpress", "figpress-bokeh"])
            (root / "packages" / "figpress-bokeh" / "pyproject.toml").write_text('[project]\nname = "other"\n')
            p = check_family.problems(root, pending=())
        self.assertTrue(any("figpress-bokeh" in line and "other" in line for line in p), p)

    def test_an_npm_package_must_be_listed_as_on_npm(self):
        p = self.check([member("figpress")], ["figpress"], npm=["figpress"])  # listed, but not as on npm
        self.assertTrue(any("npm" in line for line in p), p)

    def test_the_repository_agrees_with_itself(self):
        self.assertEqual(check_family.problems(ROOT), [])


if __name__ == "__main__":
    unittest.main()
