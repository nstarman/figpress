"""A release tag names one package and one version: `<package>/vYYYY.MM.DD[.N]` (N = 1, 2, ...; each
package's own scripts/version.py says where its numbering starts: 2 for a second release on the same
day, 1 for figpress-apps' bug-fix releases).

    python3 scripts/tag.py figpress-bokeh/v2026.12.15      prints package=figpress-bokeh and tag=v2026.12.15

The package is a folder of packages/. Anything else is refused with the reason (the release workflow
then publishes nothing). The `/` matters: `figpress-bokeh-v...` would also begin with `figpress`.
"""

import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = re.compile(r"^([a-z0-9][a-z0-9-]*)/(v(\d{4})\.(\d{2})\.(\d{2})(?:\.(\d+))?)$")


def parse(tag: str, packages: Path = ROOT / "packages") -> tuple[str, str]:
    """(package, version tag) of a release tag; ValueError says what is wrong."""
    if "/" not in tag or tag.startswith(("/", ".")):
        raise ValueError(f"{tag!r} names no package: a release tag is <package>/vYYYY.MM.DD[.N]")
    m = TAG.match(tag)
    if not m:
        raise ValueError(f"{tag!r} is not <package>/vYYYY.MM.DD[.N]")
    name, version, y, mo, d, n = m.groups()
    try:
        date(int(y), int(mo), int(d))
    except ValueError:
        raise ValueError(f"{tag!r}: {y}.{mo}.{d} is not a date") from None
    if n is not None and int(n) < 1:
        raise ValueError(f"{tag!r}: a follow-up release number starts at 1")
    if not (packages / name).is_dir():
        raise ValueError(f"{tag!r}: there is no package {name!r} (no folder packages/{name})")
    return name, version


def main(argv: list[str], packages: Path = ROOT / "packages") -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        name, version = parse(argv[0], packages)
    except ValueError as e:
        print(f"tag: {e}", file=sys.stderr)
        return 1
    print(f"package={name}\ntag={version}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
