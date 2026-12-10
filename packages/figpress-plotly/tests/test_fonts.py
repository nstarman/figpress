"""The package's own names for the shared fonts code (shared/tests covers the code itself)."""

import pytest

from figpress_plotly.fonts import FAMILY, Fonts, dejavu


def test_dejavu_is_this_packages_fonts():
    f = dejavu()
    assert isinstance(f, Fonts) and f.text.name == "DejaVuSerif.ttf" and dejavu("sans").text.name == "DejaVuSans.ttf"
    with pytest.raises(FileNotFoundError, match="'bold'"):
        Fonts(text=f.text, bold=f.text.parent / "nope.ttf", math_italic=f.math_italic, math_upright=f.math_upright)


def test_css_inlines_every_family():
    css = dejavu().css()
    assert all(f"font-family:{fam};" in css for fam in FAMILY.values()) and css.count("base64,") == 4
