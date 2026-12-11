"""Measure a figure's PDF against the paper's: an overlay image and how far each element moved.

The code is shared with the family's other package (shared/compare_core.py); a frame line is a
straight dark line continuous over half the page.
"""

from ._compare_core import DPI, Comparison, Element, _lines, _render, compare

__all__ = ["DPI", "Comparison", "Element", "compare"]
