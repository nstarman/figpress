---

description: "Tasks for sharing fonts, the maths parser and compare between figpress-plotly and figpress-bokeh"
---

# Tasks: Shared code in figpress-plotly and figpress-bokeh

**Input**: Design documents from `/specs/003-shared-figure-core/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: included. Each shared piece's test is written first (it fails until the source exists), and
the sync script and the path rule have unit tests. The parity gates (US2) are checks, not code.

**Organization**: by user story. The sync script and manifest are foundational; US1 moves the three
pieces one at a time (each its own pull request, each leaving both suites green); US2 proves nothing
changed for users and gates the release; US3 wires CI and the release workflow; US4 documents it.

## Format: `[ID] [P?] [M?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task)
- **[M]**: the maintainer's own step (an approval); the agent prepares it and stops for the yes
- **[Story]**: US1–US4 in spec.md

## Phase 1: Setup

- [x] T001 Record the "before" in `specs/003-shared-figure-core/baseline.md`: each package's test counts (`uv --directory packages/<p> run pytest -q`; plotly also `node --test`), and the Python and Node versions used
- [x] T002 Build every example of both packages with the **released** versions (`figpress-plotly` and `figpress-bokeh` from PyPI, `uvx --from <name>==<version>`) into a scratch folder outside the repository, one PDF each, and list the files and versions in `baseline.md`; these are the references for SC-003

## Phase 2: Foundational (the sync script)

**Blocks every user story.**

- [x] T003 Write `tests/test_sync_shared.py` first: a temporary repository with a manifest, one source and two packages; `write` creates each copy with the first line `# Generated from shared/<source> by scripts/sync_shared.py; edit the source, not this file.` followed by the source unchanged; running twice gives identical bytes; `--check` exits 0 when current; exits 1 and prints `drift: <copy> differs from <source>` per differing or missing copy; exits 2 with a message on stderr for each rule in `data-model.md` (missing source, copy path outside its package, two entries writing one path, package folder missing)
- [x] T004 Create `shared/manifest.json` as `{"shared": []}` and implement `scripts/sync_shared.py` (standard library only) so T003 passes; `python3 scripts/sync_shared.py --check` exits 0 on the empty manifest

**Checkpoint**: the script exists and is tested; nothing is shared yet.

## Phase 3: User Story 1 - A fix to shared logic is made once (Priority: P1)

**Goal**: fonts, the maths parser and `compare` each exist once under `shared/`, and both packages ship generated copies.

**Independent Test**: change a constant in `shared/mathtext.py`, run the script, run both packages' tests: both change together; a one-sided edit of a copy fails `--check`, naming the file.

### Fonts (one pull request)

- [x] T005 [US1] Write `shared/tests/test_fonts_core.py` from the two packages' `tests/test_fonts.py`, with the family names as a parameter (`fp` and `fb` both exercised); it fails until T006
- [x] T006 [US1] Create `shared/fonts_core.py` from `packages/figpress-plotly/src/figpress_plotly/fonts.py`: `Fonts`, `b64`, `_metrics`, `dejavu`, with the family names taken as a parameter instead of the module's `FAMILY` constant (research R1)
- [x] T007 [US1] Add the source and its test to `shared/manifest.json` (copies `src/figpress_plotly/_fonts_core.py`, `src/figpress_bokeh/_fonts_core.py`, `tests/test_shared_fonts_core.py` in each), run `python3 scripts/sync_shared.py`
- [x] T008 [P] [US1] Edit `packages/figpress-plotly/src/figpress_plotly/fonts.py` to keep `FAMILY` (`fp-*`) and re-export from `._fonts_core`; every existing import of `fonts` keeps working
- [x] T009 [P] [US1] Edit `packages/figpress-bokeh/src/figpress_bokeh/fonts.py` the same way with `FAMILY` (`fb-*`), and delete its "Copied from … at f6d48b2" note
- [x] T010 [US1] Remove from both packages' `tests/test_fonts.py` what `shared/tests/test_fonts_core.py` now covers; run both suites, counts as in `baseline.md` plus the copied tests

### The maths parser (one pull request)

- [x] T011 [US1] Write `shared/tests/test_mathtext.py` from the `runs` cases in `packages/figpress-plotly/tests/test_text.py` and `packages/figpress-bokeh/tests/test_text.py` (every case in either, once); it fails until T012
- [x] T012 [US1] Create `shared/mathtext.py` from `runs`, `_group_end`, `_atom`, `_math` and the tables `GREEK`, `SYMBOLS`, `UPRIGHT`, `BINARY`, `MEDIUM`, `_TOKEN`, `SCRIPT` of `packages/figpress-plotly/src/figpress_plotly/text.py` (they import nothing from the package); check it parses on Python 3.11
- [x] T013 [US1] Add it and its test to `shared/manifest.json` (`_mathtext.py`, `test_shared_mathtext.py`), run the script
- [x] T014 [P] [US1] In `packages/figpress-plotly/src/figpress_plotly/text.py` import `runs` and the tables from `._mathtext` and delete the duplicates; `tex`, `width`, `text`, `stack`, `frac` stay
- [x] T015 [P] [US1] In `packages/figpress-bokeh/src/figpress_bokeh/text.py` do the same and delete the "parser is copied from … at f6d48b2" sentence
- [x] T016 [US1] Remove the parser cases from both packages' `tests/test_text.py` that the shared test now covers; run both suites

### compare (one pull request)

- [x] T017 [US1] Write `shared/tests/test_compare_core.py`: a synthetic one-frame page gives the elements `left`, `right`, `top`, `bottom` with figpress-plotly's values at `share=0.5`; a two-panel page gives `x1, x2, y1, y2` (figpress-bokeh's cases from its `tests/test_compare.py`); mismatched panel counts raise `ValueError` with the counts; a long legend line on a one-frame page at `share=0.5` does not change the frame names; fails until T018
- [x] T018 [US1] Create `shared/compare_core.py` from `packages/figpress-bokeh/src/figpress_bokeh/compare.py` with `compare(new, reference, tol=1.0, overlay=None, *, share=0.5)`, `share` passed to `_lines`
- [x] T019 [US1] Add it and its test to `shared/manifest.json` (`_compare_core.py`, `test_shared_compare_core.py`), run the script
- [x] T020 [P] [US1] Replace `packages/figpress-plotly/src/figpress_plotly/compare.py` with a module that re-exports `Element`, `Comparison`, `compare` and the helpers its tests import; update `packages/figpress-plotly/tests/test_native.py` for `_lines` now returning lists
- [x] T021 [P] [US1] Replace `packages/figpress-bokeh/src/figpress_bokeh/compare.py` with a module whose `compare` calls the shared one with `share=0.2` (its current default), re-exporting the rest
- [x] T022 [US1] Remove the duplicated cases from both packages' `tests/test_compare.py`; run both suites and the `cli compare` tests (`tests/test_cli.py`)

### No copy is left (SC-007)

- [x] T023 [US1] Add to `tests/test_sync_shared.py` a test that `def runs(`, `class Fonts` and `def _frame(` occur only under `shared/` and in the manifest's copies, so a pasted second copy fails

**Checkpoint**: every piece exists once; both packages' suites are green on their own.

## Phase 4: User Story 2 - Nothing changes for a paper's author (Priority: P1)

**Goal**: the published behaviour is the same; this phase gates the first release.

**Independent Test**: every example's PDF from the branch, compared with the released one, has no element moved; a clean environment installs and draws.

- [x] T024 [US2] Build every example of both packages from the branch into a second scratch folder and run each package's `compare` on each pair against T002's references: every element within 0.01 pt (identical expected); record the table in `baseline.md`
- [x] T025 [US2] A one-frame parity check on figpress-plotly: the same pairs' `compare` output (element names and values) is byte-identical between the released and the branch's `compare` on the two real example PDFs
- [x] T026 [P] [US2] `uv build` each package, install the wheel alone into a fresh virtual environment (3.11 for figpress-plotly, 3.12 for figpress-bokeh), `python -c "import figpress_plotly"` / `figpress_bokeh`, and draw the example; confirm `pip show` lists no other figpress package (SC-004)
- [x] T027 [P] [US2] Confirm the npm package of figpress-plotly is unchanged: `npm pack --dry-run` file list equals the released one (`packages/figpress-plotly/package.json`)
- [x] T028 [US2] Run both packages' full suites, including `node --test` and the smoke tests in CI, and record the counts against `baseline.md`

**Checkpoint**: safe to release.

## Phase 5: User Story 3 - Releases and CI keep working (Priority: P2)

**Goal**: a change under `shared/` runs both dependants and nothing else; a release cannot ship a stale copy.

**Independent Test**: `scripts/changed.py` on the three example diffs in `quickstart.md`; a release dry run on the branch.

- [x] T029 [US3] Add cases to `tests/test_changed.py` first: a path under `shared/` selects the packages named in `shared/manifest.json` and not the site or the others; a change to `shared/` and to figpress-apps selects both dependants and figpress-apps; a manifest that names a missing package selects everything
- [x] T030 [US3] Implement the rule in `scripts/changed.py` (read `shared/manifest.json`; a `shared/` path is not "everything")
- [x] T031 [US3] In `.github/workflows/ci.yml` make the `repo` job run `python3 scripts/sync_shared.py --check` and `python3 -m unittest tests.test_sync_shared`; a `shared/` change also reaches both dependants through `changes`
- [x] T032 [US3] In `.github/workflows/release.yml` run `python3 scripts/sync_shared.py --check` in the `resolve` job before building, so a tag on a tree with drift fails before any publish
- [x] T033 [US3] On a scratch pull request that edits only `shared/mathtext.py` and one that appends a space to a copy: both dependants' jobs run and the second fails naming the file; run the release workflow's dry run (`publish=false`) for both packages on the branch; close the scratch pull requests

## Phase 6: User Story 4 - A contributor can tell what is shared (Priority: P3)

**Goal**: the rule is where a contributor looks.

**Independent Test**: from a clean clone, the documentation alone is enough to change a shared piece.

- [x] T034 [P] [US4] Add a "Shared code" section to `AGENTS.md` at the root (what is under `shared/`, `scripts/sync_shared.py` and `--check`, edit the source never the copy, add a piece by manifest entry plus test) and short pointers in `packages/figpress-plotly/AGENTS.md` and `packages/figpress-bokeh/AGENTS.md`
- [x] T035 [US4] Check that each generated copy's first line names its source (the script's test already requires it) and that `README.md` of each package does not describe the copies as separate code

## Phase 7: Polish

- [ ] T036 Amend the constitution to 2.0.1 (PATCH): reword figpress-bokeh's rule "copied … until both packages work" to say the shared pieces live under `shared/` and units and the theme stay per package; update the version note, add the principle to `AMENDED` in `scripts/check_constitution.py`, run `tests/test_constitution.py`
- [ ] T037 [P] Add a line to `CHANGELOG.md` of each package: no change for users; fonts, the maths parser and `compare` now come from the repository's shared source
- [ ] T038 [M] Release both packages: a version-bump pull request each, a dry run, and the tags `figpress-plotly/v…` and `figpress-bokeh/v…` with the maintainer's explicit yes for each push
- [ ] T039 Run `quickstart.md` end to end from a fresh clone and fix what it finds
- [ ] T040 Tick every task, record the outcome in `baseline.md`, delete the scratch folders, and update the memory note

## Dependencies & Execution Order

- Setup (T001–T002) first, before any code moves: the references must come from released versions.
- Foundational (T003–T004) blocks every story.
- US1: fonts, mathtext and compare are independent of each other; do them as three pull requests in that order (smallest first). Within a piece: test, source, manifest, the two package edits (parallel), test cleanup.
- US2 needs US1's three pieces; it gates T038. US3's CI wiring (T031–T032) should land before the second piece moves so drift is caught early; T029–T030 may start right after T004.
- US4 and T036–T037 after US1. T038 needs US2, US3 and T036; T039–T040 last.

## Parallel Opportunities

- T008 and T009; T014 and T015; T020 and T021 (different packages' files).
- T026 and T027; T034 and T037.

## Implementation Strategy

MVP = Foundational + the fonts piece (T001–T010): it proves the mechanism end to end on the smallest
piece (three differing lines) before the parser and `compare` follow. The release (T038) waits for all
three pieces and the parity gates; each earlier pull request is safe to merge alone because a package's
public behaviour is unchanged at every step.
