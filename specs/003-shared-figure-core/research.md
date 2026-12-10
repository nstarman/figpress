# Research: Shared code in figpress-plotly and figpress-bokeh

## R1. What is shared (re-measured 2026-12-10)

- `fonts.py`: self-contained (`fontTools`, `base64`, `dataclasses`). The only per-package part is the
  `FAMILY` dict (`fp-*` against `fb-*`), which `Fonts` iterates (`for role in FAMILY`) and 13 other
  places import. **Decision**: the source takes the family names as a parameter (`Fonts.css(family)`
  and `dejavu(prefix)` style), each package keeps `FAMILY` in its own `fonts.py` and re-exports.
- `text.py`: `runs`, `_group_end`, `_atom`, `_math` and the tables (`GREEK`, `SYMBOLS`, `UPRIGHT`,
  `BINARY`, `MEDIUM`, `_TOKEN`, `SCRIPT`) are identical and import nothing from the package.
  **Decision**: they become `mathtext.py`. `tex`, `width`, `text`, `stack`, `frac` (Plotly's HTML,
  Bokeh's `Label` runs) stay.
- `compare.py`: the same structure; figpress-bokeh's `_lines`/`_frame` find every frame line and name
  one frame's lines `left/right/top/bottom` (`single`), so it reproduces figpress-plotly's names.
  The default threshold differs: plotly 0.5 of the page, bokeh 0.2. **Decision**: the shared
  `compare(..., share=0.5)`; figpress-bokeh's wrapper passes `share=0.2`, figpress-plotly's passes
  nothing. A figpress-plotly figure with one frame must give the same elements: tested on all
  examples and on a synthetic one-frame page (R5).
- `units.py` and `style.py` differ by design (CSS px against 8 px per pt; a Plotly template against a
  Bokeh theme): not shared. `js/index.js`: not shared.

**Rationale**: the pieces that import no library are the only ones that can be identical.

## R2. Form: one source copied by a script (decided in the spec, FR-012)

- **Decision**: `shared/` holds the source; `scripts/sync_shared.py` writes each copy with a header
  `# Generated from shared/<file> by scripts/sync_shared.py; edit the source, not this file.`;
  `--check` compares bytes.
- **Alternatives**: a third published package (a name to release and pin on PyPI, a constitution
  amendment, and each package would then require another); a drift report only (fixes still made
  twice); a git submodule or symlink (neither survives `uv build`'s sdist on all platforms reliably,
  and Windows checkouts break symlinks).
- **Why committed copies, not generated at build**: the wheel and sdist are built from the tree at
  the tag with `uv build`; committed files mean the published bytes are exactly what a reviewer saw,
  and a user reading a package's source finds the code in place.

## R3. Hatch packaging

Both packages build with hatchling and package `src/<name>` whole (wheel `packages`, sdist
`include`), so `_fonts_core.py` etc. are included with no `pyproject` change. The npm package of
figpress-plotly ships JavaScript only and is unaffected.

## R4. Which packages a path selects

`scripts/changed.py` treats an unknown top-level path as "everything", which would run figpress-apps
too for a change in `shared/`. **Decision**: `shared/` selects exactly the packages named in
`shared/manifest.json` (read by `changed.py`), so the manifest is the one list of dependants. The
`repo` job in `ci.yml` runs `sync_shared.py --check` and the script's tests; the release workflow's
`resolve` job runs `--check` before building.

## R5. Parity checks that gate the change

- Run each package's existing suite before and after (counts in `specs/002-monorepo/baseline.md`).
- Build every example in both packages with the previous release and with the branch; `compare` each
  pair: no element moved beyond 0.01 pt (identical expected).
- A synthetic one-frame page with a long legend line: figpress-plotly's names and values unchanged
  at `share=0.5`.
- Python 3.11: the shared files run in figpress-plotly's 3.11 CI job; none uses 3.12-only syntax
  (checked 2026-12-10 for `compare`).

## R6. Tests move once

The tests of the three shared pieces move to `shared/tests/` and are copied into each package as
`test_shared_*.py` by the same script, so a fix has one test and both dependants run it (SC-001). Each
package keeps its own tests of the code that stays.

## R7. Constitution wording

figpress-bokeh's rule ("units, the theme … copied … until both packages work") is superseded by the
measurement and by this spec: PATCH amendment to 2.0.1 (wording), recorded in the constitution's
version note, `AMENDED` in `scripts/check_constitution.py`.

## Out of scope, as the spec says

A uv workspace (the Python floors differ and nothing here needs one), a shared JavaScript module, and
anything in figpress-apps.
