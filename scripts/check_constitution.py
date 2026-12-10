"""The merged constitution keeps every principle of the four constitutions it replaced.

    python3 scripts/check_constitution.py        exit 1 and one line per principle that is missing or changed

The originals are read from git at BASE, the last commit before the merge (specs/002-monorepo, T039): the
family's `.specify/memory/constitution.md` and each package's `packages/<name>/constitution.md`. A principle
is a `### I. Title` section; its text (whitespace collapsed) must appear in the merged constitution under
the same heading. An "Amended" note after it is fine. Three of the family's own principles are rewritten on
purpose (AMENDED): their headings must stay.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "b2e26ac"  # main before the merge: all four constitutions are there
SOURCES = {
    "figpress": ".specify/memory/constitution.md",
    "figpress-plotly": "packages/figpress-plotly/constitution.md",
    "figpress-bokeh": "packages/figpress-bokeh/constitution.md",
    "figpress-apps": "packages/figpress-apps/constitution.md",
}
# The family's principles that the move rewrites on purpose (Part I of the merged constitution): their headings
# must stay, their text may differ. Every package principle must be there verbatim.
AMENDED = {"figpress": {"I. One home for the family", "III. Static and dependency-free site",
                        "IV. Releases from tags, without stored secrets"}}
HEADING = re.compile(r"^### ([IVX]+\. .*)$", re.M)


def collapse(text: str) -> str:
    return " ".join(text.split())


def principles(text: str) -> list[tuple[str, str]]:
    """(heading, body) of each `### I. Title` section, the body running to the next heading, whitespace collapsed."""
    found = list(HEADING.finditer(text))
    out = []
    for m in found:
        end = re.compile(r"^#{1,3} ", re.M).search(text, m.end())
        out.append((m.group(1), collapse(text[m.end():end.start() if end else len(text)])))
    return out


def missing(originals: list[tuple[str, str]], merged: str, amended: dict[str, set[str]] | None = None) -> list[str]:
    """`name: heading` of every original principle whose heading and text are not in `merged` (for an
    `amended` principle, whose heading is not)."""
    flat, amended = collapse(merged), amended or {}
    return [f"{name}: {h}" for name, text in originals for h, body in principles(text)
            if collapse(f"### {h}") not in flat or (h not in amended.get(name, ()) and body not in flat)]


def originals(root: Path = ROOT) -> list[tuple[str, str]]:
    return [(name, subprocess.run(["git", "show", f"{BASE}:{path}"], cwd=root, capture_output=True, text=True,
                                  check=True).stdout) for name, path in SOURCES.items()]


def main() -> int:
    lost = missing(originals(), (ROOT / ".specify/memory/constitution.md").read_text(encoding="utf-8"), AMENDED)
    for line in lost:
        print(line)
    print(f"{len(lost)} principles missing or changed" if lost else "every principle of the four originals is in the merged constitution")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
