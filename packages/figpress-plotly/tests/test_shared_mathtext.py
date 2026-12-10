# Generated from shared/tests/test_mathtext.py by scripts/sync_shared.py; edit the source, not this file.
"""The shared maths parser: runs of text in the paper's font roles, as matplotlib's mathtext sets them."""

import pytest

from _core import core

mathtext = core("mathtext")
runs = mathtext.runs
Q = " "  # a quarter em, mathtext's space around a binary operator


def test_runs_follow_mathtext():
    assert runs(r"Rate $\lambda_{\rm C}$") == [("Rate ", "text", None), ("λ", "math_italic", None),
                                                ("C", "math_upright", "sub")]
    assert runs(r"$x^2 - 1$") == [("x", "math_italic", None), ("2", "math_upright", "sup"),
                                  (f"{Q}−{Q}1", "math_upright", None)]
    assert runs(r"$-\mathrm{SI} \in \Gamma$") == [(f"−SI{Q}∈{Q}Γ", "math_upright", None)]


def test_a_script_on_the_text_before():
    assert runs(r"km s$^{-1}$") == [("km s", "text", None), ("−1", "math_upright", "sup")]


def test_plain_text_is_one_text_run():
    assert runs("Number of streams") == [("Number of streams", "text", None)]


def test_unsupported_and_malformed_math_are_named():
    with pytest.raises(ValueError, match=r"\\frac"):
        runs(r"$\frac{1}{2}$")
    with pytest.raises(ValueError, match="nested"):
        runs(r"$x^{y^2}$")
    with pytest.raises(ValueError, match="braces"):
        runs(r"$x^{2$")
