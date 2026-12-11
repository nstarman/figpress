# AGENTS.md

figpress-plotly makes a paper's figures in Plotly so that one definition gives the print figure
(PDF) and a matching interactive web figure. Part of the figpress family. Read
the root `.specify/memory/constitution.md` first (Part I, the family's rules, and this package's own part, Part II);
it overrides this file.

## Layout

```
src/figpress_plotly/        the PyPI package (import figpress_plotly)
  figure.py                   @fp.figure: page, frame or margins, fonts, style, controls; build(target)
  units.py fonts.py style.py  points → px and dashes; the paper's fonts; fp.Style (a Plotly template)
  text.py legend.py           tex() and baseline-placed labels; a matplotlib-style drawn legend
  pdf.py web.py controls.py   the PDF (Kaleido SVG → Chrome print); the web page; control settings
  compare.py cli.py           PDF vs reference; figpress-plotly build | compare
  js/index.js                 the web runtime, and the npm package's entry (@nstarkman/figpress-plotly)
examples/bands/             a port: matched within 1 pt to its matplotlib reference (reference.py)
examples/native/            a new figure with a paper style, no reference
scripts/version.py          tag → PyPI and npm versions; check / set
tests/                      uv run pytest; node --test "tests/*.test.mjs"; uv run pytest -m smoke (browser)
specs/                      this package's Spec Kit features (Spec Kit and the constitution are at the repository root)
```

Checks: the bands example's PDF must pass `figpress-plotly compare` against `reference.pdf` within
1 pt (`tests/test_example.py`); its web page must overlay its PDF at three widths
(`tests/smoke/test_overlay.py`). Regenerate `reference.pdf` only when the reference itself changes
(`uv run python examples/bands/reference.py`).

## Shared code

`src/figpress_plotly/_fonts_core.py`, `_mathtext.py` and `_compare_core.py`, and `tests/test_shared_*.py` with
`tests/_core.py`, are generated from `shared/` at the repository root by `scripts/sync_shared.py`. Edit
the source there, never these files; the root `AGENTS.md` ("Shared code") says how.

## Releasing

Versions are dates. A tag `figpress-plotly/vYYYY.MM.DD` (or `figpress-plotly/vYYYY.MM.DD.N`, N = 2, 3, … for another
release the same day) publishes PyPI `YYYY.MM.DD[.N]` and npm `YYYYMMDD.0.N` (N = 0 for the day's first). `main` takes pull requests only, so a release is a
version-bump pull request, then the tag on the merged commit:

```bash
cd packages/figpress-plotly && python3 scripts/version.py set v2026.12.15      # writes src/figpress_plotly/__init__.py and package.json
# add the changelog section, open a pull request, squash-merge it; then:
git switch main && git pull && git tag figpress-plotly/v2026.12.15 && git push origin figpress-plotly/v2026.12.15
```

`release.yml` (shared by every package: see the root `AGENTS.md`) checks the versions against the tag,
runs this package's tests (`release.json`), builds, and publishes with trusted publishing from the
`pypi` and `npm` environments; a version already on an index is skipped. No token is stored.
The npm package's repository field names this repository and its folder (`directory`): npm refuses a
provenance publish whose repository differs from the workflow's. A dry run, which tests and builds and publishes nothing:
`gh workflow run release.yml -f package=figpress-plotly`.
