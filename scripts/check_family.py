"""packages/ and packages/figpress/family.json agree: every package folder is a member, every member
has a folder, and a package's names (folder, PyPI, npm) are the member's. The `figpress` package is
the list's home, not a member of it.

    python3 scripts/check_family.py        exit 1 and one line per problem
"""

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE = "@nstarkman/"
HOME = "figpress"  # the package that holds the list
# Members whose folders are not in this repository yet (specs/002-monorepo/tasks.md): each name was
# removed when its package was imported (T020, T028); every package is here now, so the set is empty.
PENDING = set()


def problems(root: Path = ROOT, pending=PENDING) -> list[str]:
    family = json.loads((root / "packages" / "figpress" / "family.json").read_text(encoding="utf-8"))
    members = {m["name"]: m for m in family["members"]}
    folders = sorted(p.name for p in (root / "packages").iterdir()
                     if p.is_dir() and ((p / "pyproject.toml").exists() or (p / "package.json").exists()))
    out = [f"packages/{f} is not in family.json" for f in folders if f not in members and f != HOME]
    out += [f"family.json lists {m} but there is no folder packages/{m}"
            for m in members if m not in folders and m not in pending]
    for name in folders:
        if name not in members:
            continue  # the home package, or already reported
        pkg, idx = root / "packages" / name, members[name]["indexes"]
        py = pkg / "pyproject.toml"
        if py.exists():
            have = tomllib.loads(py.read_text(encoding="utf-8")).get("project", {}).get("name")
            if have != name or idx.get("pypi") != name:
                out.append(f"packages/{name}: folder {name!r}, pyproject name {have!r}, family.json pypi {idx.get('pypi')!r}")
        elif "pypi" in idx:
            out.append(f"packages/{name}: family.json lists a PyPI package but there is no pyproject.toml")
        js = pkg / "package.json"
        data = json.loads(js.read_text(encoding="utf-8")) if js.exists() else {}
        if data and not data.get("private"):
            have = data.get("name")
            if have != SCOPE + name or idx.get("npm") != SCOPE + name:
                out.append(f"packages/{name}: npm name {have!r}, family.json npm {idx.get('npm')!r}; want {SCOPE + name!r} in both")
        elif "npm" in idx:
            why = "its package.json is private" if data else "there is no package.json"
            out.append(f"packages/{name}: family.json lists an npm package but {why}")
    return out


def main() -> int:
    found = problems()
    for line in found:
        print(line)
    print(f"{len(found)} problems" if found else "packages/ and family.json agree")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
