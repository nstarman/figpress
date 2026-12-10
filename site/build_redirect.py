"""The redirect site for the figpress-apps gallery's old address, nstarkman.space/figpress-apps/.

    python3 site/build_redirect.py OUT

One repository has one GitHub Pages site, so the gallery moved to nstarkman.space/figpress/apps/ with
the figpress monorepo (specs/002-monorepo, R7). The old repository's Pages site is replaced by these
pages: a real page for each path the old gallery had (a 200 with a meta refresh, for crawlers and
readers without scripts) and a 404.html for every other path under the old address (served with a 404
status; its script sends the reader to the same path under the new address). All of them keep the
path, query and hash.
"""

import sys
from html import escape
from pathlib import Path

OLD = "/figpress-apps/"
NEW = "/figpress/apps/"
KNOWN = ("", "globe/", "globe.html")  # the paths the old gallery served as files

SCRIPT = f"""(function () {{
  var old = "{OLD}", base = "{NEW}", p = location.pathname;
  if (p === old.slice(0, -1)) p = old;
  var rest = p.indexOf(old) === 0 ? p.slice(old.length) : "";
  location.replace(base + rest + location.search + location.hash);
}})();"""

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>figpress-apps gallery: moved</title>
{refresh}<script>{script}</script>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:40em;margin:3em auto;padding:0 1em}}</style>
</head>
<body>
<p>The figpress-apps gallery moved to <a href="{target}">nstarkman.space{target}</a>, with the rest of the
<a href="https://nstarkman.space/figpress/">figpress family</a>.</p>
</body>
</html>
"""


def new_path(path: str) -> str:
    """The address under the new gallery for an address under the old one (the pages' script does the same)."""
    if path == OLD.rstrip("/"):
        return NEW
    return NEW + path[len(OLD):] if path.startswith(OLD) else NEW


def page(target: str, known: bool) -> str:
    refresh = f'<meta http-equiv="refresh" content="0; url={escape(target)}">\n' if known else ""
    return PAGE.format(refresh=refresh, script=SCRIPT, target=escape(target))


def build(out: Path) -> Path:
    """Write the redirect pages into `out`: a page for each known old path, and 404.html."""
    out = Path(out)
    for path in KNOWN:
        file = out / (path + "index.html" if path.endswith("/") or not path else path)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(page(NEW + path, True), encoding="utf-8")
    (out / "404.html").write_text(page(NEW, False), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    print(build(Path(sys.argv[1])))
