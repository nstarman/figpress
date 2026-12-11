# Changelog

Versions are dates: tag `figpress-bokeh/vYYYY.MM.DD` (PyPI `YYYY.MM.DD`), and
`figpress-bokeh/vYYYY.MM.DD.N` for another release the same day. (Before 2026.12.10 the tag had no
`figpress-bokeh/` prefix.)

## Unreleased

## 2026.12.10.2

No change for users. The fonts, the maths parser and `compare` now come from the repository's shared source (`shared/`), copied into the package at build time.

## 2026.12.10

The package moved into the figpress repository (`packages/figpress-bokeh/`), with its history, and is
released from there. Its project links now name that repository. No change to what the package does
or to its install command.

## 2026.11.24

The first release (feature 001): a paper's figure in Bokeh as one `build(target)`.

- `@fb.figure(page, frame | margins, fonts | style)`; sizes in points (`fb.pt`, `fb.font`,
  `fb.dash`); `fb.Style`, a paper's fonts and print settings as a Bokeh theme.
- `fb.panels()`: several plots on one page, each frame exactly placed, shared axes, panel labels;
  `fb.ticklabels()` and `fb.axis_label()` placed as matplotlib places them.
- Text in the paper's fonts: `fb.text()` (mathematics as runs, at page or data points, aligned as
  matplotlib aligns text); `fb.legend()`, drawn as matplotlib draws one.
- `write_pdf()`: one page at exactly the given size, only the given fonts embedded, none Type 3.
- `write_web()`: the figure drawn at its column's width, with hover, legend toggles across panels,
  light and dark; a page folder and one self-contained HTML file, loading nothing from another host.
- `fb.compare()` and `figpress-bokeh compare`: a PDF measured against a reference, text and every
  panel's frame. `figpress-bokeh build`.
