"""site/build_redirect.py: the old gallery's address redirects to the new one, path, query and hash kept
(specs/002-monorepo, T036). The pages' scripts are run in Node against a fake `location`."""

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
spec = importlib.util.spec_from_file_location("build_redirect", ROOT / "site" / "build_redirect.py")
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)

RUNNER = """
const vm = require("node:vm"), fs = require("node:fs");
const [file, pathname, search, hash] = process.argv.slice(1);
const html = fs.readFileSync(file, "utf8");
const script = /<script>([\\s\\S]*?)<\\/script>/.exec(html)[1];
let target = null;
vm.runInNewContext(script, { location: { pathname, search, hash, replace: (u) => { target = u; } } });
console.log(JSON.stringify(target));
"""


@unittest.skipUnless(shutil.which("node"), "node is needed to run the pages' scripts")
class RedirectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        br.build(cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def go(self, page: str, pathname: str, search: str = "", hash_: str = "") -> str:
        r = subprocess.run(["node", "-e", RUNNER, str(self.out / page), pathname, search, hash_],
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)

    def test_the_old_gallery_paths_have_real_pages(self):
        for p in ("index.html", "globe/index.html", "globe.html", "404.html"):
            self.assertTrue((self.out / p).is_file(), p)

    def test_the_known_paths_redirect_with_a_200_page(self):
        for page, target in (("index.html", "/figpress/apps/"), ("globe/index.html", "/figpress/apps/globe/"),
                             ("globe.html", "/figpress/apps/globe.html")):
            html = (self.out / page).read_text()
            self.assertIn(f'<meta http-equiv="refresh" content="0; url={target}">', html, page)
            self.assertIn(f'href="{target}"', html, page)  # and a link for a reader without scripts

    def test_the_scripts_keep_path_query_and_hash(self):
        cases = [("/figpress-apps/", "", "", "/figpress/apps/"),
                 ("/figpress-apps", "", "", "/figpress/apps/"),
                 ("/figpress-apps/globe/", "", "", "/figpress/apps/globe/"),
                 ("/figpress-apps/globe.html", "?x=1", "#y", "/figpress/apps/globe.html?x=1#y"),
                 ("/figpress-apps/globe/data/orbits/manifest.json", "", "", "/figpress/apps/globe/data/orbits/manifest.json"),
                 ("/figpress-apps/vendor/figpress-apps-2026.11.08/index.js", "", "", "/figpress/apps/vendor/figpress-apps-2026.11.08/index.js")]
        for page in ("404.html", "index.html", "globe.html"):
            for pathname, search, hash_, want in cases:
                with self.subTest(page=page, path=pathname):
                    self.assertEqual(self.go(page, pathname, search, hash_), want)

    def test_a_path_outside_the_old_gallery_goes_to_the_gallery_index(self):
        self.assertEqual(self.go("404.html", "/somewhere/else"), "/figpress/apps/")

    def test_the_404_page_does_not_meta_refresh(self):
        # it serves every unknown path, so its target is only known to the script
        self.assertNotIn("http-equiv", (self.out / "404.html").read_text())


class MappingTest(unittest.TestCase):
    def test_new_path(self):
        self.assertEqual(br.new_path("/figpress-apps/globe/"), "/figpress/apps/globe/")
        self.assertEqual(br.new_path("/figpress-apps"), "/figpress/apps/")
        self.assertEqual(br.new_path("/other"), "/figpress/apps/")


if __name__ == "__main__":
    unittest.main()
