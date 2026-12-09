# Implementation Plan: One repository for the figpress family

**Branch**: `002-monorepo` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-monorepo/spec.md`

## Summary

Fold figpress-plotly, figpress-bokeh and figpress-apps into `nstarman/figpress` as folders under
`packages/`, with their history, tags and branches (renamed with a package prefix), and give the
repository one release workflow keyed by prefixed tags, one path-aware CI, one Pages deployment
(the family site and the gallery) and one merged constitution. Do it in four stages, each
checkable and none of them touching the old repositories until the last: **1** restructure
`figpress` itself; **2** import the two Python packages; **3** import figpress-apps, the gallery and
the skills; **4** redirect, repoint consumers and archive. Design decisions: [research.md](research.md).

## Technical Context

**Language/Version**: Python (3.10 to 3.13 across the packages, unchanged), Node 20–24 (tests and
npm publishing), shell and GitHub Actions YAML for the new workflows

**Primary Dependencies**: git ≥ 2.40 and `git filter-repo` (one-off, in scratch clones); `uv`;
GitHub Actions; `gh`. No new runtime or build dependency in any package.

**Storage**: the repository; GitHub Pages; PyPI and npm (unchanged)

**Testing**: each package's own suite, unchanged (`pytest`, `unittest`, `node --test`, Playwright
smoke), plus new checks: the family-list test (R9), a workflow test for the tag parser, and the
compatibility inventory (contracts/compatibility.md) run as a script against live addresses

**Target Platform**: GitHub (repositories, Actions, Pages), PyPI, npm, nstarkman.space

**Project Type**: repository restructuring with release automation (no product code changes)

**Performance Goals**: a one-package change runs only that package's jobs; the aggregate CI result
appears within the slowest package job's time

**Constraints**: nothing published changes (FR-007); no token stored; every step before the final
archive can be undone; old repositories are not pushed to; squash-merge only except the import PRs

**Scale/Scope**: 4 packages, about 30 commits to import, 8 tags and 3 backport branches
(figpress-apps), 1 Pages site, 3 consumer repositories (skills, nstarman.github.io, syw-site)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle (figpress constitution 1.0.1) | How this plan meets it |
|---|---|
| I. One home for the family | The family list stays in one file (`packages/figpress/family.json`), now beside the packages it lists, with a check (R9). **The preamble** ("each `figpress-*` package lives in its own repository") is **deliberately changed**: the plan's amendment (below). |
| II. A real package, not a squat | `figpress` still lists the members and depends on none. Unchanged. |
| III. Static and dependency-free site | The site builder stays a standard-library script; the gallery is added to the same Pages artefact by the existing gallery builder. |
| IV. Releases from tags, without stored secrets | The scheme becomes `<package>/vYYYY.MM.DD[.N]` (R4); trusted publishing, the version check before publishing and the skip of existing versions are kept (R5). **Amended** to say so. |
| Repository Rules | Squash merges only, after the import PRs (merge commits, once each, R3). Spec Kit stays. |

Amendment (tasks T039 and T040): constitution **2.0.0**, MAJOR, as R8 describes. Re-checked after design:
passes with the amendment; no other deviation.

## Project Structure

### Documentation (this feature)

```text
specs/002-monorepo/
├── plan.md, research.md, quickstart.md
├── contracts/  compatibility.md  releases.md
├── checklists/ requirements.md
└── tasks.md    (/speckit-tasks)
```

(No `data-model.md`: the feature has no data.)

### Repository after the move

```text
packages/
├── figpress/          pyproject.toml  package.json  src/figpress  bin/  family.json  tests/  scripts/version.py  release.json
├── figpress-plotly/   (as the old repository's root)    specs/  AGENTS.md  CHANGELOG.md  release.json
├── figpress-bokeh/    (as the old repository's root)    specs/  AGENTS.md  CHANGELOG.md  release.json
└── figpress-apps/     (as the old repository's root)    specs/  AGENTS.md  CHANGELOG.md  release.json  skills/  examples/
site/                  build_site.py  style.css            (the family website's builder)
scripts/               tag.py  changed.py  check_inventory.py   (release and CI helpers, each a few dozen lines)
.github/workflows/     ci.yml  release.yml  pages.yml
.specify/  specs/      one Spec Kit; 001-family-home  002-monorepo  …
AGENTS.md  README.md  LICENSE
```

**Structure Decision**: folders named after the packages under `packages/`; shared automation in
`scripts/` and `.github/workflows/`; nothing shared between packages' code.

## Phases (stages of the migration)

0. **Baseline** (before anything changes): record each repository's last commit, its test counts
   and timings, and run the compatibility inventory against the live addresses, so every later
   check has a "same as before".
1. **Restructure figpress**: move its package into `packages/figpress/`, the site builder into
   `site/`, make CI path-aware (`changes` job and the aggregate), write the new `release.yml` and
   `pages.yml`, add the family-list check (`scripts/check_family.py`, with a `PENDING` set). Release `figpress` once with the new tag scheme
   (`figpress/v…`) to prove the workflow, PyPI and npm.
2. **Import figpress-plotly and figpress-bokeh** (both Python + Chrome): filter-repo their clones
   into `packages/<name>/`, merge, make their CI jobs part of `ci.yml`, drop their `.specify/`,
   register their trusted publishers (maintainer), and release each once from the monorepo.
3. **Import figpress-apps**: history, tags and `versions/*` branches renamed; its CI matrix, the
   Cloudflare preview, the gallery in `pages.yml` at `/apps/`, its `scripts/version.py`; copy the
   current `release.yml` onto the backport branches; register its trusted publisher; release it
   once from the monorepo (the gallery address is confirmed).
4. **Redirect, repoint and archive**: constitution 2.0.0 and merged agent guides; redirect site on
   the old gallery address; pull requests to the skills marketplace, `nstarman.github.io` and
   syw-site; README pointers in the old repositories; run the inventory; archive the three
   repositories; set `figpress` to squash-only.

Stages 1 to 3 add to `figpress` and read the old repositories; none writes to them. Stage 4 is the
first that does, and only a redirect page and a README per repository.

## Risks

| Risk | Mitigation |
|---|---|
| The gallery address changes | redirect site with path-preserving 404 (R7); the inventory tests the paper's `globe/` link; the address is confirmed |
| A trusted-publisher entry is wrong or missing | each is registered and checked by a real release in stages 1–3, before anything is archived; the old entries stay |
| A release workflow publishes the wrong package | the tag names the package and nothing else triggers a publish; the parser has a test; `check` and tests run before publishing |
| Required checks hang on skipped jobs | one aggregate `ci` job reports always (R6) |
| History import loses something | per-package comparison of `git log` subjects, authors and dates (R3); the old repositories stay untouched until stage 4 |
| Pinned papers cannot get a backport | R12 keeps the branch scheme and copies the release workflow onto each backport branch; one dry-run backport tests it |
| Secrets do not move | listed as maintainer steps; the Cloudflare preview passes without deploying until set |
| The squash-only rule blocks the import | import PRs use a merge commit (R3); `figpress` allows it today; squash-only is set after the last import |

## Complexity Tracking

| Deviation | Why needed | Simpler alternative rejected because |
|---|---|---|
| Merge-commit import PRs against the squash-only rule | a squash would drop the imported history | starting fresh loses `git blame` and per-package `git log` |
| A `changes` job and aggregate instead of `paths:` filters | required checks never report when a workflow is skipped | `paths:` per workflow leaves pull requests waiting |
| A redirect site in an archived repository | one repository has one Pages site; the gallery's address is published | a fifth repository only for the redirect |
