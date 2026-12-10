"""Relative links in the repository's Markdown resolve to files that exist.

    python3 scripts/check_links.py        exit 1 and one line per broken link (file:line target)

Skips web and mail links, links that are only an anchor, and anything in a code block or code span.
"""

import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*[\"'])?\s*\)")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def tracked_markdown(root: Path = ROOT) -> list[Path]:
    out = subprocess.run(["git", "ls-files", "*.md"], capture_output=True, text=True, cwd=root, check=True).stdout
    return [root / line for line in out.splitlines() if (root / line).exists()]


def links(text: str):
    """(line number, target) of every link outside code."""
    fenced = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if fenced:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        for m in LINK.finditer(line):
            yield n, m.group(1)


def problems(root: Path, files: list[Path]) -> list[str]:
    out = []
    for f in files:
        for n, target in links(f.read_text(encoding="utf-8", errors="replace")):
            if SCHEME.match(target) or target.startswith("#"):
                continue
            path = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not path:
                continue
            dest = (root / path.lstrip("/")) if path.startswith("/") else (f.parent / path)
            if not dest.exists():
                out.append(f"{f.relative_to(root)}:{n} {target}")
    return out


def main() -> int:
    found = problems(ROOT, tracked_markdown())
    for line in found:
        print(line)
    print(f"{len(found)} broken links" if found else "no broken links")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
