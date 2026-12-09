"""Which packages a change touches, for CI.

    python3 scripts/changed.py BASE HEAD     prints packages=<json list> and site=true|false

A path under packages/<p>/ selects p. Shared automation (scripts/, .github/, and anything not named
below) selects every package. The site and the root tests select the site. Root documents, specs
and Spec Kit files select nothing.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = {"AGENTS.md", "README.md", "LICENSE", "CLAUDE.md"}
DOC_DIRS = ("specs/", ".specify/", ".claude/")
SITE_DIRS = ("site/", "tests/")


def select(paths, packages) -> dict:
    """{"packages": [...], "site": bool} for the changed `paths`; `packages` are the package folders."""
    hit, site, everything = set(), False, False
    for p in paths:
        parts = p.split("/")
        if p in DOCS or p.startswith(DOC_DIRS):
            continue
        if parts[0] == "packages" and len(parts) > 2:
            if parts[1] in packages:
                hit.add(parts[1])
                site = site or p == "packages/figpress/family.json"
            else:
                everything = True  # a folder that is not a package (yet): test everything
        elif p.startswith(SITE_DIRS):
            site = True
        else:
            everything = True
    if everything:
        return {"packages": sorted(packages), "site": True}
    return {"packages": sorted(hit), "site": site}


def packages_in(root: Path = ROOT) -> list[str]:
    return sorted(p.name for p in (root / "packages").iterdir() if p.is_dir())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    base, head = argv
    packages = packages_in()
    if not base.strip("0"):  # a first push: no base to compare with
        result = {"packages": packages, "site": True}
    else:
        r = subprocess.run(["git", "diff", "--name-only", f"{base}...{head}"], capture_output=True, text=True, cwd=ROOT)
        if r.returncode:
            print(r.stderr, file=sys.stderr)
            return 1
        result = select(r.stdout.split(), packages)
    print(f"packages={json.dumps(result['packages'])}\nsite={'true' if result['site'] else 'false'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
