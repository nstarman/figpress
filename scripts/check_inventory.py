"""Check the compatibility inventory (specs/002-monorepo/contracts/compatibility.md) against the live
addresses: everything published that must keep working through the move to one repository.

    python3 scripts/check_inventory.py                 # today's state: what must pass before the move
    python3 scripts/check_inventory.py --stage after   # the state after the move
    python3 scripts/check_inventory.py --install       # also download every published version

Exit 1 and one line per failing row. `gh` (signed in) is used for repository facts.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

GALLERY_OLD = "https://nstarkman.space/figpress-apps/"
GALLERY_NEW = "https://nstarkman.space/figpress/apps/"
OLD_REPOS = ("figpress-plotly", "figpress-bokeh", "figpress-apps")
PYPI = ("figpress", "figpress-plotly", "figpress-bokeh", "figpress-apps")
NPM = ("figpress", "figpress-plotly")
SKILLS = ("figpress-apps", "figpress-apps-upgrade")
GALLERY_PATHS = ("", "globe/", "globe.html")


def fetch(url: str, method: str = "GET") -> tuple[int, str, str]:
    """(status, final address after redirects, first 40 kB of the body); status 0 on a network error."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "figpress-inventory"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.geturl(), r.read(40000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.geturl() or url, e.read(40000).decode("utf-8", "replace")
    except OSError:
        return 0, url, ""


def redirects_to(status: int, final: str, body: str, target: str) -> bool:
    """Whether a response leads to `target`: it was followed there, or the page sends the reader
    there (a meta refresh or a script naming the new base; a browser runs it, a fetch cannot)."""
    if final.startswith(target) and status == 200:
        return True
    base = urllib.parse.urlparse(target).path
    return base in body and ("http-equiv" in body.lower() or "location" in body)


def pin_urls(manifest: dict) -> list[str]:
    """The `tree` addresses of every figpress pin in a skills manifest (marketplace.json shape)."""
    out = []
    for p in manifest.get("plugins", []):
        src = p.get("source")
        if isinstance(src, dict) and "figpress" in src.get("url", ""):
            repo = src["url"].removeprefix("https://github.com/")
            out.append(f"https://github.com/{repo}/tree/{src['ref']}/{src['path']}")
    return out


def gh_json(path: str):
    if not shutil.which("gh"):
        return None
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def rows(stage: str, install: bool):
    """Yield (name, ok, detail) for every row."""
    after = stage == "after"
    # Published packages: every version has files on the index.
    for name in PYPI:
        s, _, body = fetch(f"https://pypi.org/pypi/{name}/json")
        versions = sorted(json.loads(body)["releases"]) if s == 200 else []
        yield f"PyPI {name} has releases", bool(versions), ", ".join(versions)
        for v in versions:
            s, _, b = fetch(f"https://pypi.org/pypi/{name}/{v}/json")
            files = json.loads(b)["urls"] if s == 200 else []
            ok = bool(files)
            if ok and install:
                with tempfile.TemporaryDirectory() as tmp:
                    r = subprocess.run([sys.executable, "-m", "pip", "download", "--no-deps", "-q", "-d", tmp,
                                        f"{name}=={v}"], capture_output=True, text=True)
                    ok = r.returncode == 0
            yield f"PyPI {name}=={v}", ok, "" if ok else "no files or download failed"
    for name in NPM:
        s, _, body = fetch(f"https://registry.npmjs.org/@nstarkman%2f{name}")
        versions = sorted(v for v in json.loads(body)["versions"] if v != "0.0.0-stage") if s == 200 else []
        yield f"npm @nstarkman/{name} has releases", bool(versions), ", ".join(versions)
        if install:
            for v in versions:
                with tempfile.TemporaryDirectory() as tmp:
                    r = subprocess.run(["npm", "pack", f"@nstarkman/{name}@{v}", "--pack-destination", tmp],
                                       capture_output=True, text=True)
                    yield f"npm @nstarkman/{name}@{v}", r.returncode == 0, r.stderr.strip()[-80:]
    # Addresses.
    s, final, _ = fetch("https://nstarkman.space/figpress/")
    yield "family website", s == 200, final
    for path in GALLERY_PATHS:
        old = GALLERY_OLD + path
        s, final, body = fetch(old)
        if after:
            yield f"old gallery {old} leads to the new one", redirects_to(s, final, body, GALLERY_NEW), final
            s2, f2, _ = fetch(GALLERY_NEW + path)
            yield f"new gallery {GALLERY_NEW + path}", s2 == 200, f2
        else:
            yield f"gallery {old}", s == 200, final
    if after:
        s, final, body = fetch(GALLERY_OLD + "no-such-page/")
        yield "an unknown old gallery path still sends the reader to the new base", \
            redirects_to(s, final, body, GALLERY_NEW), f"HTTP {s}"
    s, final, _ = fetch("https://nstarman.github.io/figpress-apps/")
    yield "the github.io host of the gallery", s == 200, final
    # Repositories, tags and releases.
    for r in OLD_REPOS:
        s, _, _ = fetch(f"https://github.com/nstarman/{r}")
        yield f"repository {r} opens", s == 200, f"HTTP {s}"
        info = gh_json(f"repos/nstarman/{r}")
        if after and info is not None:
            readme = (gh_json(f"repos/nstarman/{r}/readme") or {}).get("content", "")
            import base64
            text = base64.b64decode(readme).decode("utf-8", "replace") if readme else ""
            yield f"repository {r} is archived and says it moved", bool(info["archived"]) and "packages/" in text, \
                f"archived={info['archived']}"
        for t in (gh_json(f"repos/nstarman/{r}/tags") or []):
            s, _, _ = fetch(f"https://github.com/nstarman/{r}/tree/{t['name']}")
            yield f"{r} tag {t['name']} opens", s == 200, f"HTTP {s}"
    for skill in SKILLS:
        s, _, _ = fetch(f"https://github.com/nstarman/figpress-apps/tree/v2026.11.01/skills/{skill}")
        yield f"the website's link to the {skill} skill at v2026.11.01", s == 200, f"HTTP {s}"
    # Pins.
    s, _, body = fetch("https://raw.githubusercontent.com/nstarman/skills/main/.claude-plugin/marketplace.json")
    urls = pin_urls(json.loads(body)) if s == 200 else []
    yield "marketplace has figpress pins", bool(urls), f"{len(urls)} entries"
    for u in urls:
        s, _, _ = fetch(u)
        yield f"marketplace pin {u.removeprefix('https://github.com/')}", s == 200, f"HTTP {s}"
    s, _, body = fetch("https://raw.githubusercontent.com/nstarman/nstarman.github.io/main/config/skills.json")
    links = re.findall(r'"href":\s*"(https://github.com/nstarman/figpress[^"]+)"', body) if s == 200 else []
    yield "website skill list has figpress links", bool(links), f"{len(links)} links"
    for u in links:
        s, _, _ = fetch(u)
        yield f"website skill link {u.removeprefix('https://github.com/')}", s == 200, f"HTTP {s}"
    s, _, _ = fetch("https://github.com/nstarman/figpress-apps")
    yield "syw-site README's link to figpress-apps", s == 200, f"HTTP {s}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--stage", choices=("before", "after"), default="before")
    ap.add_argument("--install", action="store_true", help="also download every published version")
    args = ap.parse_args(argv)
    bad = 0
    for name, ok, detail in rows(args.stage, args.install):
        print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"  [{detail}]" if detail and (not ok or len(detail) < 60) else ""))
        bad += not ok
    print(f"{bad} failing" if bad else "all rows pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
