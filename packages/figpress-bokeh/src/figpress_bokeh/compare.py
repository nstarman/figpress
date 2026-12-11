"""Measure a figure's PDF against the paper's: an overlay image and how far each element moved.

The code is shared with the family's other package (shared/compare_core.py). A figure here can have
several panels, whose frames are shorter than the page, so a frame line is a straight dark line
continuous over a fifth of it.
"""

from ._compare_core import DPI, Comparison, Element
from ._compare_core import compare as _compare

__all__ = ["DPI", "Comparison", "Element", "compare"]

SHARE = 0.2  # the share of the page a line must span to be a frame line


def compare(new, reference, tol: float = 1.0, overlay=None) -> Comparison:
    """Compare two one-page PDFs of the same size: text (matched by content) and every panel's frame."""
    return _compare(new, reference, tol, overlay, share=SHARE)
