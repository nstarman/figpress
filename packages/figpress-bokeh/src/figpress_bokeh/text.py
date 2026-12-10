"""Text in the paper's fonts: the mathematics figures use, laid out as runs, and labels placed as
matplotlib places them.

BokehJS cannot set rich text, and its MathText uses MathJax's fonts, so a label with mathematics is
drawn as runs, each a Bokeh `Label` in one font at its own offset (research R5). The parser
(`runs`) is shared with figpress-plotly (shared/mathtext.py).
"""

import math
from dataclasses import dataclass
from functools import cache

from bokeh.models import Label, Plot
from fontTools.ttLib import TTFont

from ._mathtext import SCRIPT, runs
from .figure import context
from .fonts import FAMILY, Fonts
from .units import font, pt


SUP, SUB = 0.36, 0.24  # a superscript's rise and a subscript's drop, in sizes of the base (mathtext's)


@dataclass(frozen=True)
class Run:
    """A piece of a label in one font: its text, font role, size (pt) and offset from the label's
    origin along (`dx`) and above (`dy`) its baseline, in pt."""

    text: str
    role: str
    size: float
    dx: float
    dy: float


def layout(s: str, size: float, fonts: Fonts, role: str = "text") -> tuple[list[Run], float]:
    """`s` (with `$...$` mathematics) as runs and its width in pt. Text outside mathematics is set in
    `role`; a superscript and a subscript on the same base are stacked (`p^{sim}_{A}`)."""
    out, x, script, start, end = [], 0.0, None, 0.0, 0.0
    for text, r, sc in runs(s):
        r = role if r == "text" else r
        sz = size * SCRIPT if sc else size
        if sc and script and sc != script:  # the other script on the same base: stack it
            x = start
        elif sc and not script:
            start = x
        dy = {None: 0.0, "sup": SUP * size, "sub": -SUB * size}[sc]
        out.append(Run(text, r, sz, x, dy))
        x += fonts.width(text, r, sz)
        if sc:
            end = max(end, x)
            x = end
        else:
            end = x
        script = sc
    return out, x


@cache
def _vmetrics(path) -> tuple[float, float]:
    f = TTFont(path, lazy=True)
    upem = f["head"].unitsPerEm
    return f["hhea"].ascent / upem, -f["hhea"].descent / upem


@cache
def _lp(path) -> tuple[float, float]:
    """matplotlib's line extents for alignment: the ink top of "l" and the ink bottom of "p", in em."""
    f = TTFont(path)
    glyf, cmap, upem = f["glyf"], f.getBestCmap(), f["head"].unitsPerEm
    return glyf[cmap[ord("l")]].yMax / upem, -glyf[cmap[ord("p")]].yMin / upem


def line_height(size: float, role: str = "text") -> float:
    """The height of a line of text as matplotlib lays it out ("lp"'s ink extent), in pt."""
    a, d = _lp(getattr(context().fonts, role))
    return (a + d) * size


def width(s: str, size: float, role: str = "text") -> float:
    """The width of `s` (with `$...$` mathematics) in pt."""
    return layout(s, size, context().fonts, role)[1]


def text(s: str, x: float, y: float, size: float, *, panel: Plot | None = None, role: str = "text",
         color: str = "black", alpha: float = 1.0, ha: str = "left", va: str = "baseline", angle: float = 0.0,
         dx: float = 0.0, dy: float = 0.0, name: str | None = None) -> list[Label]:
    """Draw `s` at page point (x, y) (pt from the top left), or at data point (x, y) of `panel`,
    moved by (dx, dy) pt (dy down), turned `angle` degrees anticlockwise. Aligned as matplotlib
    aligns text: `ha` left, center or right; `va` baseline, or the top, bottom or centre of the
    line (the ink extent of "lp", as matplotlib measures a line). Returns the labels, one per run."""
    ctx = context()
    if panel is not None:
        x, y = ctx.to_page(panel, x, y)
    x, y = x + dx, y + dy
    pieces, w = layout(s, size, ctx.fonts, role)
    asc, desc = _lp(getattr(ctx.fonts, role))
    along = {"left": 0.0, "center": -w / 2, "right": -w}[ha]
    up = {"baseline": 0.0, "top": -asc * size, "bottom": desc * size, "center": -(asc - desc) / 2 * size}[va]
    a = math.radians(angle)
    c, s_ = math.cos(a), math.sin(a)
    labels = []
    for r in pieces:
        body = r.text.lstrip(" ")  # BokehJS drops a label's leading spaces: move the run past them instead
        if not body:
            continue
        u = along + r.dx + ctx.fonts.width(r.text[:len(r.text) - len(body)], r.role, r.size)
        ra, rd = _vmetrics(getattr(ctx.fonts, r.role))
        # BokehJS's SVG output puts the middle of the line's ascent and descent where the baseline
        # should be (measured: 0.346 em low in DejaVu at 5-20 pt); raise each run by that much.
        v = up + r.dy + (ra - rd) / 2 * r.size  # along and above the baseline, pt
        label = Label(x=x, y=y, text=body, text_font=FAMILY[r.role], text_font_size=font(r.size),
                      text_color=color, text_alpha=alpha, text_baseline="alphabetic", text_align="left",
                      angle=a, x_offset=pt(u * c - v * s_), y_offset=pt(u * s_ + v * c), name=name)
        ctx.layer.add_layout(label)
        labels.append(label)
    return labels


def tex(s: str) -> list[tuple[str, str, str | None]]:
    """`s`'s runs (text, font role, script); see `runs`."""
    return runs(s)
