"""Text in the paper's fonts: the mathematics figures use, and labels placed as matplotlib places them."""

import html
from functools import cache

from fontTools.ttLib import TTFont

from ._mathtext import SCRIPT, runs
from .figure import context
from .fonts import FAMILY
from .units import pt

# Chrome draws a Plotly annotation's line 0.123 em lower than the centre of the font's ascent and
# descent would put it (measured against matplotlib at 5.5–10 pt, DejaVu): text() corrects for it.
PLOTLY_DROP = 0.123


def tex(s: str) -> str:
    """`s`, with `$…$` mathematics, as Plotly text in the paper's fonts."""
    parts = []
    for text, role, script in runs(s):
        t = html.escape(text, quote=False)
        if role != "text":
            t = f'<span style="font-family:{FAMILY[role]}">{t}</span>'
        parts.append(f"<{script}>{t}</{script}>" if script else t)
    return "".join(parts)


def width(s: str, size_pt: float, role: str = "text") -> float:
    """The width of `s` (with `$…$` mathematics) in pt; text outside mathematics is set in `role`."""
    fonts = context().fonts
    return sum(fonts.width(t, role if r == "text" else r, size_pt * (SCRIPT if sc else 1)) for t, r, sc in runs(s))


@cache
def _vmetrics(path) -> tuple[float, float]:
    f = TTFont(path, lazy=True)
    upem = f["head"].unitsPerEm
    return f["hhea"].ascent / upem, -f["hhea"].descent / upem


def text(fig, s: str, x: float, y: float, size: float, *, role: str = "text", color: str = "black",
         ha: str = "left", va: str = "baseline", data: bool = False, dx: float = 0.0, dy: float = 0.0, **kw) -> None:
    """Add the label `s` at page point (x, y) (pt from the top left), or at data point (x, y) when
    `data` (on a log axis, log10 of the value, as Plotly takes it), moved by (dx, dy) pt (dy down).
    Aligned as matplotlib aligns text: `ha` left, center or right; `va` baseline, or the top, bottom
    or centre of the line (the font's ascent and descent)."""
    ctx = context()
    asc, desc = _vmetrics(getattr(ctx.fonts, role))
    # Plotly centres a line on its font's ascent and descent: how far above (x, y) that centre goes.
    up = {"baseline": 0.0, "top": -asc * size, "bottom": desc * size, "center": -(asc - desc) / 2 * size}[va]
    up += ((asc - desc) / 2 + PLOTLY_DROP) * size - dy
    if data:
        where = dict(x=x, y=y, xref="x", yref="y", xshift=pt(dx), yshift=pt(up))
    else:
        where = dict(x=ctx.x(x + dx), y=ctx.y(y - up), xref="paper", yref="paper")
    fig.add_annotation(**where, xanchor=ha, yanchor="middle", text=tex(s), showarrow=False, borderpad=0, borderwidth=0,
                       font=dict(family=FAMILY[role], size=pt(size), color=color), **kw)


def stack(fig, base: str, sup: str, sub: str, x: float, y: float, size: float, *, color: str = "black",
          sup_rise: float = 0.36, sub_drop: float = 0.24, dx: float = 0.0, dy: float = 0.0, **kw) -> None:
    """`base` with a superscript and a subscript stacked after it (`p^{sim}_{A}`), its baseline at
    (x, y) as for `text`: Plotly cannot stack scripts, so each is its own label. Rise and drop are
    fractions of `size`, as mathtext's."""
    text(fig, base, x, y, size, color=color, dx=dx, dy=dy, **kw)
    after = dx + width(base, size)
    text(fig, sup, x, y, size * SCRIPT, color=color, dx=after, dy=dy - sup_rise * size, **kw)
    text(fig, sub, x, y, size * SCRIPT, color=color, dx=after, dy=dy + sub_drop * size, **kw)


def frac(fig, num: str, den: str, x: float, y: float, size: float, *, color: str = "black",
         gap: float = 0.25, rule: float = 0.065) -> None:
    """A fraction centred at page point x with its bar at y (pt): the numerator's baseline `gap`
    sizes above the bar and the denominator's top below it."""
    w = max(width(num, size), width(den, size)) + 0.2 * size
    ctx = context()
    fig.add_shape(type="line", xref="paper", yref="paper", x0=ctx.x(x - w / 2), x1=ctx.x(x + w / 2),
                  y0=ctx.y(y), y1=ctx.y(y), line=dict(color=color, width=pt(rule * size)), layer="above")
    text(fig, num, x, y - gap * size, size, color=color, ha="center")
    text(fig, den, x, y + gap * size, size, color=color, ha="center", va="top")
