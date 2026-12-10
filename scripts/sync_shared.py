"""One source, copied into each package that shares it (specs/003-shared-figure-core).

    python3 scripts/sync_shared.py            write every copy named in shared/manifest.json
    python3 scripts/sync_shared.py --check    write nothing; exit 1 and name each copy that differs

Each copy is a header line naming its source, then the source unchanged. Exit 2: a manifest rule is
broken (missing source or package, a copy outside its package, a path written twice).
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = "# Generated from {} by scripts/sync_shared.py; edit the source, not this file.\n"


def plan(root: Path):
    """[(copy path relative to root, expected text, source)] and the manifest's rule errors."""
    entries = json.loads((root / "shared" / "manifest.json").read_text(encoding="utf-8"))["shared"]
    copies, errors, seen = [], [], set()
    for e in entries:
        src = root / e["source"]
        if not src.is_file():
            errors.append(f"{e['source']}: no such source")
            continue
        text = HEADER.format(e["source"]) + src.read_text(encoding="utf-8")
        for pkg, rel in e["copies"].items():
            pdir = root / "packages" / pkg
            if not pdir.is_dir():
                errors.append(f"{e['source']}: no folder packages/{pkg}")
                continue
            path = (pdir / rel).resolve()
            if pdir.resolve() not in path.parents:
                errors.append(f"{e['source']}: {rel} is outside packages/{pkg}")
                continue
            target = path.relative_to(root.resolve())
            if target in seen:
                errors.append(f"{target} is written twice")
                continue
            seen.add(target)
            copies.append((target, text, e["source"]))
    return copies, errors


def main(argv: list[str], root: Path = ROOT) -> int:
    if argv not in ([], ["--check"]):
        print(__doc__, file=sys.stderr)
        return 2
    copies, errors = plan(root)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 2
    drift = 0
    for target, text, source in copies:
        path = root / target
        if path.exists() and path.read_text(encoding="utf-8") == text:
            continue
        if argv:
            print(f"drift: {target} differs from {source}")
            drift = 1
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    return drift


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
