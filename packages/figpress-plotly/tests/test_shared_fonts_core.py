# Generated from shared/tests/test_fonts_core.py by scripts/sync_shared.py; edit the source, not this file.
"""The shared fonts code, with each package's family names (fp-* in figpress-plotly, fb-* in figpress-bokeh)."""

import pytest
from PIL import ImageFont

from _core import core

fonts = core("fonts_core")
FAMILIES = {"fp": {"text": "fp-text", "bold": "fp-bold", "math_italic": "fp-math-it", "math_upright": "fp-math-rm"},
            "fb": {"text": "fb-text", "bold": "fb-bold", "math_italic": "fb-math-it", "math_upright": "fb-math-rm"}}


@pytest.fixture(params=sorted(FAMILIES))
def Fonts(request):
    return type("Fonts", (fonts.FontsBase,), {"FAMILY": FAMILIES[request.param]})


def dejavu(Fonts, text="serif"):
    return Fonts(**fonts.dejavu_files(text))


def test_dejavu_serif_text_and_sans_math(Fonts):
    f = dejavu(Fonts)
    assert f.text.name == "DejaVuSerif.ttf" and f.bold.name == "DejaVuSerif-Bold.ttf"
    assert f.math_italic.name == "DejaVuSans-Oblique.ttf" and f.math_upright.name == "DejaVuSans.ttf"
    assert dejavu(Fonts, "sans").text.name == "DejaVuSans.ttf"


def test_dejavu_rejects_other_text_fonts():
    with pytest.raises(ValueError, match="'serif' or 'sans'"):
        fonts.dejavu_files("mono")


def test_a_missing_font_is_named(Fonts, tmp_path):
    f = dejavu(Fonts)
    with pytest.raises(FileNotFoundError, match="'bold'.*nope.ttf"):
        Fonts(text=f.text, bold=tmp_path / "nope.ttf", math_italic=f.math_italic, math_upright=f.math_upright)


def test_width_matches_the_font(Fonts):
    f = dejavu(Fonts)
    text = "Number of Streams"
    want = ImageFont.truetype(str(f.text), size=1000).getlength(text) / 1000 * 8
    assert f.width(text, "text", 8) == pytest.approx(want, rel=2e-3)


def test_css_inlines_every_family_by_its_own_names(Fonts):
    css = dejavu(Fonts).css()
    assert all(f"font-family:{fam};" in css for fam in Fonts.FAMILY.values()) and css.count("base64,") == 4
