# Implementation Plan: Shared code in figpress-plotly and figpress-bokeh

**Branch**: `003-shared-figure-core` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/003-shared-figure-core/spec.md`

## Summary

Three pieces are shared: the paper's fonts (`Fonts`, `dejavu`), the maths parser (`runs` and its
tables), and the PDF comparison (`compare`, in its multi-panel form). Each gets one source under
`shared/`; `scripts/sync_shared.py` writes it into each dependant's package folder as a committed file
whose first line says it is generated, and `--check` fails when a copy differs. A manifest,
`shared/manifest.json`, says which file goes where; `scripts/changed.py` and CI read the same
manifest, so a change under `shared/` runs both dependants' checks. The shared files' tests live once
under `shared/tests/` and are copied into each package the same way. Nothing a user sees changes
(research R1–R6).

## Technical Context

**Language/Version**: Python 3.11 for the shared files (figpress-plotly's floor; figpress-bokeh needs 3.12 and runs them too).
**Primary Dependencies**: none added. The shared files use what both packages already require: `fonttools`, `numpy`, `pypdfium2`, `pillow`, the standard library.
**Storage**: files in the repository (`shared/`, copies under each package's `src/`).
**Testing**: `pytest` in each package (the copied tests run in both dependants' CI jobs); `unittest` for the sync script in the repository's `tests/`.
**Target Platform**: as the packages: Linux, macOS, Windows wheels; no change.
**Project Type**: library packages in a monorepo, plus repository automation.
**Performance Goals**: `sync_shared.py --check` under 2 seconds (SC-002 allows 2 minutes of CI).
**Constraints**: each package installs alone with no new dependency and no new published project; import names, signatures, outputs and npm contents unchanged.
**Scale/Scope**: three shared source files (about 330 lines), their tests, one script (about 80 lines), one manifest, edits to two `text`/`fonts`/`compare` modules and to `changed.py`, `ci.yml`, `release.yml`.

## Constitution Check

*GATE: passed before research; re-checked after design.*

| Principle | Result |
|-----------|--------|
| I–III (family list, home package, static site) | Not touched. |
| IV (releases from tags) | Kept: a tag still publishes only its package; the release's resolve step also runs `sync_shared.py --check` and fails before publishing on drift (FR-007). |
| V (one repository, independent packages) | Kept and used: sharing "is a decision made in a spec" (this one), and no package requires another to be installed because the shared code is shipped inside each package. |
| figpress-bokeh's rule "copied, with its source noted, until both packages work; extracting is decided then" | This feature is that decision. Its text says units and the theme are copied, which the measurement contradicts (they differ by design). Amend by PATCH to 2.0.1: sharing is by the single source under `shared/`, and units and the theme stay per package. `scripts/check_constitution.py` lists the reworded principle in `AMENDED`. |
| Part II of figpress-plotly (figures unchanged for pinned papers) | Kept by SC-003: every example's PDF is compared with the previous release before the first release. |

No violation; Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/003-shared-figure-core/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/sync-shared.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
shared/
├── manifest.json                # which source goes to which package, as which file
├── fonts_core.py                # Fonts, b64, _metrics, dejavu(prefix) (no FAMILY constant)
├── mathtext.py                  # runs and its tables and helpers
├── compare_core.py              # the multi-panel comparison; share is a parameter
└── tests/
    ├── test_fonts_core.py
    ├── test_mathtext.py
    └── test_compare_core.py
scripts/sync_shared.py           # write the copies; --check fails on drift
tests/test_sync_shared.py        # the script and the manifest
packages/figpress-plotly/src/figpress_plotly/{fonts,text,compare}.py   # thin: keep FAMILY, tex/width/text, the wrapper
packages/figpress-plotly/src/figpress_plotly/{_fonts_core,_mathtext,_compare_core}.py   # generated
packages/figpress-bokeh/...      # the same two sets
```

**Structure Decision**: the generated copies are private modules (leading underscore) so no public
import name changes; each package's `fonts`, `text` and `compare` keep their public names and import
from them.

## Complexity Tracking

Empty: no constitution violation.
