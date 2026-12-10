"""The paper's fonts: the only fonts a figure uses, in print and on the web.

The code is shared with the family's other package (shared/fonts_core.py); this module names the
family of each role.
"""

from ._fonts_core import FontsBase, b64, dejavu_files

__all__ = ["FAMILY", "Fonts", "b64", "dejavu"]

# The family name each role is known by in figures, in tex() and in the pages.
FAMILY = {"text": "fp-text", "bold": "fp-bold", "math_italic": "fp-math-it", "math_upright": "fp-math-rm"}


class Fonts(FontsBase):
    __doc__ = FontsBase.__doc__
    FAMILY = FAMILY


def dejavu(text: str = "serif") -> Fonts:
    """matplotlib's DejaVu fonts, as most matplotlib papers' figures use them: text and bold in
    DejaVu Serif (or Sans), mathematics in DejaVu Sans (mathtext's default `dejavusans`).
    Needs matplotlib, which ships them."""
    return Fonts(**dejavu_files(text))
