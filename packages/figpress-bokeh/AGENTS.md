# AGENTS.md

figpress-bokeh makes a paper's figures in Bokeh so that one definition gives the print figure
(PDF) and a matching interactive web figure. Part of the figpress family; the sibling of
figpress-plotly (`../figpress-plotly`), whose design it follows. Read
the root `.specify/memory/constitution.md` first (Part I, the family's rules, and this package's own part, Part II);
it overrides this file.

## Layout

```
src/figpress_bokeh/         the PyPI package (import figpress_bokeh as fb)
  figure.py                   @fb.figure: page, frame or margins, fonts, style; build(target); the page layer
  panels.py axes.py           fb.panels (frames, shared axes, labels); tick labels and axis titles as matplotlib
  text.py legend.py           tex() runs in the paper's fonts; a matplotlib-style legend
  units.py fonts.py style.py  pt at 8 px per pt; the paper's fonts; fb.Style (a Bokeh Theme)
  page.py pdf.py              the HTML page (one root per panel, placed by frame); Chrome print, exact page
  compare.py cli.py           PDF vs reference, per panel; figpress-bokeh build | compare
examples/bands/ grid/       ports matched within 1 pt to their matplotlib references (reference.py)
tests/                      uv run --group dev pytest
specs/                      this package's Spec Kit features (Spec Kit and the constitution are at the repository root)
```

Checks: both examples' PDFs must pass `compare` against their `reference.pdf` within 1 pt
(`tests/test_example.py`). Regenerate a reference only when the reference itself changes.

## Shared code

`src/figpress_bokeh/_fonts_core.py`, `_mathtext.py` and `_compare_core.py`, and `tests/test_shared_*.py` with
`tests/_core.py`, are generated from `shared/` at the repository root by `scripts/sync_shared.py`. Edit
the source there, never these files; the root `AGENTS.md` ("Shared code") says how.

## Releasing

Versions are dates. A tag `figpress-bokeh/vYYYY.MM.DD` (or `figpress-bokeh/vYYYY.MM.DD.N`, N = 2, 3, … for another
release the same day) publishes PyPI `YYYY.MM.DD[.N]`. `main` takes pull requests only, so a release is a
version-bump pull request, then the tag on the merged commit:

```bash
cd packages/figpress-bokeh && python3 scripts/version.py set v2026.12.15      # writes src/figpress_bokeh/__init__.py
# add the changelog section, open a pull request, squash-merge it; then:
git switch main && git pull && git tag figpress-bokeh/v2026.12.15 && git push origin figpress-bokeh/v2026.12.15
```

`release.yml` (shared by every package: see the root `AGENTS.md`) checks the version against the tag,
runs this package's tests (`release.json`), builds, and publishes with trusted publishing from the
`pypi` and `npm` environments; a version already on an index is skipped. No token is stored.
There is no npm package yet (constitution, Principle VI). A dry run, which tests and builds and publishes nothing:
`gh workflow run release.yml -f package=figpress-bokeh`.
