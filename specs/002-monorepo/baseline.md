# Baseline: the four repositories before the move

Recorded 2026-12-09 for [tasks.md](tasks.md) T001 and T003. Every later check says "same as before"
against this file. Tests are each repository's own suites on `origin/main`; the Playwright smoke
tests are run by each repository's CI, not here (their counts are listed as deselected).

## Test suites

| Repository | Commit | Python tests | JS tests | Time | Smoke (CI only) |
|---|---|---|---|---|---|
| figpress | `ddea286` (code as of `b7d6d6f`) | 9 (`unittest`) | 1 (`node --test`) | 9 s | none |
| figpress-plotly | `f6d48b2` | 54 passed (`pytest`) | 15 | 520 s | 15 deselected |
| figpress-bokeh | `119e970` | 56 passed (`pytest --group dev`) | 7 | 543 s | 13 deselected |
| figpress-apps | `fb60045` | 78 passed (`pytest`, all extras) | 30 (`js-tests/*.test.js`, after `tests/make_fixtures.py`) | 131 s | 25 deselected |

After the move, each package's suite run from `packages/<name>` must give the same counts.
(The figpress package's 9 Python tests become 5 in `packages/figpress/tests` and 4 in the root
`tests/` for the website, plus the root's new tests for the scripts.)

Chrome-based tests are slow on the maintainer's Mac (desktop Chrome); CI's Ubuntu runner builds each
example in 2 s.

## Tags, branches and published versions

| Repository | Tags | Other branches | PyPI | npm |
|---|---|---|---|---|
| figpress | `v2026.10.28`, `v2026.12.01` | none | 2026.10.28, 2026.12.1 | 20261028.0.0, 20261201.0.0 |
| figpress-plotly | `v2026.10.28`, `v2026.10.29`, `v2026.10.29.2` | none | 2026.10.28, 2026.10.29, 2026.10.29.2 | 20261028.0.0, 20261029.0.0, 20261029.0.2 |
| figpress-bokeh | `v2026.11.24` | none | 2026.11.24 | none |
| figpress-apps | `v0.1.0`, `v0.2.0`, `v2026.10.28`, `v2026.10.29`, `v2026.11.01`, `v2026.11.01.1`, `v2026.11.05`, `v2026.11.08` | `versions/v0.1.x`, `versions/v0.2.x`, `versions/v2026.11.01.x` | 2026.10.28, 2026.10.29, 2026.11.1, 2026.11.1.1, 2026.11.5, 2026.11.8 | none |

(PyPI shows versions with leading zeros dropped; `0.0.0-stage` on npm is a placeholder.)

## Compatibility inventory before the move

`python3 scripts/check_inventory.py` on 2026-12-09: **all rows pass** (53: every published version on
PyPI and npm, the family website, the three gallery paths, the `github.io` host, the three old
repositories and each of their tags, the two skill links, the two marketplace pins, the two
website skill-list links and syw-site's README link). Rows that cannot pass until the move (the new
gallery address, the old repositories' archived notices, the redirects) run with `--stage after`.

## Facts found while baselining

- Two repositories' `.venv` directories pointed at the folders' old locations (from before the
  repositories were moved under `figpress/` on 2026-11-24); they were recreated with `uv`. They are
  git-ignored and regenerable, so no repository content was affected.
- figpress-plotly's `.gitignore` does not list `.venv`; uv's own `.venv/.gitignore` hides it. When
  that package is imported its `.gitignore` is merged into the root's, which already covers it.

## Progress log

- 2026-12-09, stage 1: `figpress` moved to `packages/figpress` (#5, `472309b`) and released through
  the new workflow as `figpress/v2026.12.09` (#6, `5399987`): PyPI 2026.12.9, npm 20261209.0.0,
  both listing all three members; the existing trusted publishers accepted the monorepo layout.
- 2026-12-09, stage 2 (PR #8): figpress-plotly and figpress-bokeh imported with history. From their
  new folders the suites match the baseline exactly: figpress-plotly 54 Python + 15 JS, figpress-bokeh
  56 Python + 7 JS (smoke: 15 and 13, run by CI on Ubuntu, all passing, with each example built in
  under 30 s). History: 7 + 3 commits, identical subjects, authors and dates; tags prefixed.
- 2026-12-10, stage 3 (PR #11): figpress-apps imported with history. From `packages/figpress-apps` its
  suites match the baseline: 78 Python (86 with the 8 new `scripts/version.py` tests) and 30 JS; its 25
  smoke tests pass in CI on chromium, firefox and webkit, the Python matrix on 3.11 and 3.13 and the JS
  matrix on Node 20 and 22. History: 22 distinct commits across `main` and the three `versions/*`
  branches, identical subjects, authors and dates; 8 tags prefixed `figpress-apps/`. The gallery builds
  from `figpress-apps/v2026.11.08` into `apps/` (`index.html`, `globe/`, `globe.html`, no absolute paths).
- 2026-12-10, stage 3 complete: `figpress-apps/v2026.12.10` released (PyPI 2026.12.10); the gallery is
  live at `https://nstarkman.space/figpress/apps/` (index, `globe/`, `globe.html` return 200; the globe
  loads, a drag moves it, the panels show 48.0 / 16.2 / 87.6 / 87.2 %); the old address still serves.
  The release event's Pages run was rejected (the `github-pages` environment accepts only `main`), so
  `pages.yml` runs on `main` when a Release run succeeds for a figpress-apps tag (#15).
- 2026-12-10, stage 4 begun (this pull request): `site/build_redirect.py` (tested through Node against a
  fake `location`), the merged constitution 2.0.0 (`scripts/check_constitution.py`), `family.json` links.
- 2026-12-10, stage 4 complete: PRs merged in figpress (#16), skills (#54, pins the monorepo tag; a
  registry entry may carry `tagPrefix`), nstarman.github.io (#554, by the weekly refresh workflow), syw-site (#45)
  and the three old repositories (README notices; figpress-apps also the redirect, deployed by hand). The old
  gallery address answers 200 with the redirect page; an unknown path under it serves `404.html`, which
  redirects. `scripts/check_inventory.py --stage after --install`: every row passes. figpress-plotly,
  figpress-bokeh and figpress-apps were archived (not deleted) with the maintainer's yes; figpress is
  squash-merge only with branches deleted on merge. The quickstart was run from a fresh clone; three of its
  lines were wrong (the family check, the redirect's expected `curl` output, the demo-folder message) and
  are fixed. The Cloudflare secrets were set by the maintainer on 2026-12-10 and checked with a throwaway pull request: the preview job deployed and its URLs answered 200.
