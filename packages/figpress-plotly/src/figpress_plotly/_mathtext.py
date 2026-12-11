# Generated from shared/mathtext.py by scripts/sync_shared.py; edit the source, not this file.
"""The mathematics of a label as matplotlib's mathtext sets it, shared by figpress-plotly and
figpress-bokeh: `runs` splits a string with `$...$` into (text, font role, script) runs."""

import re

SCRIPT = 0.7  # a sub- or superscript's size, relative to its base (matplotlib's)

GREEK = dict(zip(
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi pi rho sigma tau upsilon phi chi psi omega".split(),
    "αβγδεζηθικλμνξπρστυφχψω"))
GREEK |= {k.capitalize(): v for k, v in zip(
    "gamma delta theta lambda xi pi sigma upsilon phi psi omega".split(), "ΓΔΘΛΞΠΣΥΦΨΩ")}
SYMBOLS = {"in": "∈", "times": "×", "cdot": "·", "pm": "±", "mp": "∓", "leq": "≤", "geq": "≥", "le": "≤", "ge": "≥",
           "sim": "∼", "approx": "≈", "neq": "≠", "infty": "∞", "propto": "∝", "prime": "′", "odot": "⊙",
           "rightarrow": "→", "to": "→", "ell": "ℓ", "partial": "∂", "nabla": "∇", ",": " ", ";": " ",
           " ": " ", "%": "%", "{": "{", "}": "}", "$": "$"}
UPRIGHT = {"rm", "mathrm", "text", "mathdefault"}
BINARY = set("+−=<>×·±∓≤≥∼≈≠∝∈→")  # spaced as mathtext spaces binary operators and relations
MEDIUM = "\u2005"  # a quarter em
_TOKEN = re.compile(r"\\([A-Za-z]+|.)|(.)", re.S)


def runs(s: str) -> list[tuple[str, str, str | None]]:
    """`s` as runs of (text, font role, script): outside `$…$` the figure's text (`"text"`); inside,
    mathematics as matplotlib's mathtext sets it — latin letters and lowercase Greek italic, the rest
    upright; `_` and `^` subscripts and superscripts; `\\rm{}`/`\\mathrm{}` upright."""
    out: list[tuple[str, str, str | None]] = []
    for i, part in enumerate(s.split("$")):
        if i % 2 == 0:
            if part:
                out.append((part, "text", None))
        else:
            toks = [m.group(1) and "\\" + m.group(1) or m.group(2) for m in _TOKEN.finditer(part)]
            toks = [t for t in toks if not t.isspace()]  # math mode ignores spaces
            start = len(out)
            _math(toks, 0, len(toks), upright=False, script=None, out=out)
            out[start:] = [(f"{MEDIUM}{t}{MEDIUM}" if t in BINARY and k > 0 and sc is None else t, r, sc)
                           for k, (t, r, sc) in enumerate(out[start:])]
    merged: list[tuple[str, str, str | None]] = []
    for r in out:
        if merged and merged[-1][1:] == r[1:]:
            merged[-1] = (merged[-1][0] + r[0], *r[1:])
        else:
            merged.append(r)
    return merged


def _group_end(toks, i):
    depth = 0
    for j in range(i, len(toks)):
        depth += toks[j] == "{"
        depth -= toks[j] == "}"
        if depth == 0:
            return j
    raise ValueError("unbalanced braces in math")


def _atom(toks, i, upright, script, out):
    """Write the atom at `i` (a group, a command with its argument, or a character); return the index after it."""
    t = toks[i]
    if t == "{":
        j = _group_end(toks, i)
        _math(toks, i + 1, j, upright, script, out)
        return j + 1
    if t.startswith("\\"):
        name = t[1:]
        if name in UPRIGHT:
            if i + 1 < len(toks) and toks[i + 1] == "{":
                return _atom(toks, i + 1, True, script, out)
            return i + 1  # {\rm …}: the caller's group continues upright (handled in _math)
        if name in GREEK:
            ch = GREEK[name]
            out.append((ch, "math_upright" if upright or ch.isupper() else "math_italic", script))
            return i + 1
        if name in SYMBOLS:
            out.append((SYMBOLS[name], "math_upright", script))
            return i + 1
        raise ValueError(f"unsupported math command \\{name}")
    ch = "−" if t == "-" else t
    out.append((ch, "math_italic" if ch.isalpha() and not upright else "math_upright", script))
    return i + 1


def _math(toks, i, end, upright, script, out):
    while i < end:
        t = toks[i]
        if t in ("\\rm", "\\mathrm") and (i + 1 >= end or toks[i + 1] != "{"):
            upright = True  # {\rm …}
            i += 1
            continue
        if t in ("_", "^"):  # no base in the math: it is the text before (`km s$^{-1}$`)
            if script is not None:
                raise ValueError("nested scripts are not supported")
            i = _atom(toks, i + 1, upright, "sub" if t == "_" else "sup", out)
            continue
        i = _atom(toks, i, upright, script, out)
        while i < end and toks[i] in ("_", "^"):
            if script is not None:
                raise ValueError("nested scripts are not supported")
            i = _atom(toks, i + 1, upright, "sub" if toks[i] == "_" else "sup", out) 
