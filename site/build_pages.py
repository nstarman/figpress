"""Build the GitHub Pages artefact: the family website, and under apps/ the gallery of the latest
figpress-apps release (the gallery shows the released package, as it did before the monorepo).

    python3 site/build_pages.py [OUT]     (OUT defaults to _site)

The gallery is built from the newest `figpress-apps/vYYYY.MM.DD[.N]` tag, checked out in a temporary
worktree, with `uv` and `examples/gallery.py` of that tag. With no such tag the website is built alone.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_site import ROOT, build  # noqa: E402

PACKAGE = "figpress-apps"


def latest_release(tags: list[str], package: str = PACKAGE) -> str | None:
    """The newest dated release tag `<package>/vYYYY.MM.DD[.N]` among `tags`, or None."""
    pat = re.compile(rf"^{re.escape(package)}/v(\d{{4}})\.(\d{{2}})\.(\d{{2}})(?:\.(\d+))?$")
    found = [(tuple(int(x or 0) for x in m.groups()), t) for t in tags if (m := pat.match(t))]
    return max(found)[1] if found else None


def build_gallery(tag: str, dest: Path) -> None:
    """Build the gallery of `tag` into `dest`."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "release"
        subprocess.run(["git", "worktree", "add", "--detach", str(tree), tag], cwd=ROOT, check=True,
                       capture_output=True)
        try:
            pkg = tree / "packages" / PACKAGE
            subprocess.run(["uv", "sync"], cwd=pkg, check=True)
            subprocess.run(["uv", "run", "python", "examples/gallery.py", "site"], cwd=pkg, check=True)
            shutil.copytree(pkg / "site", dest)
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", str(tree)], cwd=ROOT, capture_output=True)


def main(out: Path) -> None:
    print(build(out))
    tags = subprocess.run(["git", "tag", "--list"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    tag = latest_release(tags)
    if tag is None:
        print(f"no {PACKAGE}/v... release tag: the gallery is not built")
        return
    build_gallery(tag, out / "apps")
    print(f"gallery of {tag} -> {out / 'apps'}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site")
