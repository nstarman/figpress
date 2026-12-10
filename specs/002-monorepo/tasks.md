---

description: "Tasks for folding the figpress family into one repository"
---

# Tasks: One repository for the figpress family

**Input**: Design documents from `/specs/002-monorepo/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: included where code is written (tag parser, change detector, family-list check, link
check). Migration steps are checked by the quickstart and the compatibility inventory instead.

**Organization**: by the plan's stages, which cross the user stories; each task carries its story.
Stages 1–3 only add to `nstarman/figpress` and read the old repositories. Stage 4 is the first that
writes to them (a redirect page and a README each) and the only irreversible step (archiving).

## Format: `[ID] [P?] [M?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task)
- **[M]**: the maintainer's own step (a setting, secret or approval); the agent prepares it and
  stops, or does it only on the maintainer's explicit yes
- **[Story]**: US1–US5 in spec.md
- Paths are in `nstarman/figpress` unless a repository is named. Scratch clones live outside it.

---

## Phase 1: Baseline

**Purpose**: a "same as before" for every later check

- [X] T001 Record in `specs/002-monorepo/baseline.md`, for each of the four repositories at `origin/main`: the commit, the test commands, the number of tests passing, the time, the tags and branches, the published versions on PyPI and npm
- [X] T002 [P] [US3] Write `scripts/check_inventory.py`: runs the rows of `contracts/compatibility.md` that need only the network (addresses, redirects with status and final address, `npm view`, `pip index versions`, the marketplace pins' refs exist); `--install` also installs each pin in a scratch venv; exit 1 and name each failing row
- [X] T003 [US3] Run `scripts/check_inventory.py` against today's addresses and record the result in `baseline.md` (rows that cannot pass yet, such as the new gallery address, are listed as "after the move")
- [X] T004 [M] [US3] The maintainer confirms the gallery's new address `https://nstarkman.space/figpress/apps/` (spec Assumptions): confirmed 2026-12-09

**Checkpoint**: baseline recorded; the inventory passes on today's addresses

---

## Phase 2: Stage 1 — restructure figpress

**Goal**: `nstarman/figpress` becomes a monorepo with one package in it, new CI, release and Pages
workflows, and the family-list check; proven by one release.

**Independent test**: the quickstart's path-aware CI and release dry run; `figpress` installs from
PyPI and npm after a prefixed-tag release.

### Tests for Stage 1

- [X] T005 [P] [US2] `tests/test_tag.py` for `scripts/tag.py`: `figpress-bokeh/v2026.12.15` → package and version; `figpress/v2026.12.15.2` → N = 2; a bare `v2026.12.01`, an unknown folder, a bad date and `.1` are refused with a message (research R4, R5)
- [X] T006 [P] [US1] `tests/test_changed.py` for `scripts/changed.py`: paths → package folders; a change under `scripts/`, `.github/` or any unnamed root path selects all; the site and root tests select the site; root documents, `specs/` and `.specify/` select nothing (research R6)
- [X] T007 [P] [US4] `tests/test_family.py` and `scripts/check_family.py`: every `packages/*` folder except `figpress` (the list's home) is a member whose `name` equals the folder, its `pyproject.toml` name and its npm name (if any); every member has a folder, except the members in `PENDING` (the packages not imported yet); each failure names the folder or member (research R9). It lives at the root so it runs on every change, not only when `packages/figpress` does

### Implementation for Stage 1

- [X] T008 [US1] Move `figpress`'s package into `packages/figpress/` with `git mv`: `src/`, `bin/`, `tests/`, `scripts/version.py`, `pyproject.toml`, `package.json`, `family.json`, `CHANGELOG.md`; adjust `pyproject.toml` (family.json is now in the package folder, no force-include) and `package.json`; the site builder and style go to `site/` and read `packages/figpress/family.json`
- [X] T009 [P] [US2] `packages/figpress/release.json` (`{"npm": true, "node": "24"}`) and `scripts/tag.py` (the parser T005 tests; prints `package=` and `version=` for the workflow)
- [X] T010 [P] [US1] `scripts/changed.py` (a few lines over `git diff --name-only`; prints the package folders to test as JSON)
- [X] T011 [US1] `.github/workflows/ci.yml`: a `changes` job (T010), a `figpress` job (unittest, node tests, `uv build`, the wheel and the npm pack contain `family.json`, the site builds), and the aggregate `ci` job that fails if a needed job failed or was cancelled
- [X] T012 [US2] `.github/workflows/release.yml`: `resolve` (T009; fails on an unknown package), `check` (`packages/<p>/scripts/version.py check`), `build` (that package's tests, `uv build`, `npm pack` if `release.json` says so), `pypi` (environment `pypi`, `skip-existing`), `npm` (environment `npm`, skip a version already there); trigger `tags: ["*/v*"]` and a `workflow_dispatch` with `package`, `ref` and `publish` (a dry run publishes nothing)
- [X] T013 [US1] `.github/workflows/pages.yml`: build `site/` to `_site/`; trigger on a push to `main` that changes `site/` or `packages/figpress/family.json`, and on `workflow_dispatch`; the gallery is added in T031
- [X] T014 [P] [US5] Root `AGENTS.md` (what each package is, how to run one package's tests from the root, how to release by prefixed tag, how specs and the constitution work, the layout) and a root `README.md`; `packages/figpress/AGENTS.md` keeps the package's own guidance
- [X] T015 [US1] Verify: `python3 -m unittest discover -s packages/figpress/tests`, `node --test`, `uv build` in the package folder, the wheel and the tarball contain `family.json`, `scripts/build_site.py`'s output equals the current site byte for byte (diff against a build from `main`)
- [X] T016 [US1] Open the stage 1 pull request, CI ran its own `changes`, `repo`, `figpress` and `ci` jobs on the pull request (merged as `472309b`); the one-line package and root checks are the next two pull requests (a package-only change, a root-only change)
- [X] T017 [US2] Release `figpress` from the new scheme: a version-bump pull request (PyPI `YYYY.MM.DD`, npm `YYYYMMDD.0.0`, changelog), a dry run of `release.yml`, then — with the maintainer's yes — the tag `figpress/vYYYY.MM.DD`; confirm PyPI and npm have it and the existing trusted publishers accepted the new layout (done 2026-12-09: `figpress/v2026.12.09`, PyPI 2026.12.9 and npm 20261209.0.0; `pipx run figpress` and `npx @nstarkman/figpress` list all three members)

**Checkpoint**: one package in the monorepo, released through the new workflow

---

## Phase 3: Stage 2 — import figpress-plotly and figpress-bokeh

**Goal**: both Python packages are in `packages/`, with history, built and tested by the shared CI,
and each released once from the monorepo.

**Independent test**: the quickstart's first section for both packages; each package's tests give
the baseline counts; each package's first monorepo release publishes only itself.

- [X] T018 [P] [US1] (7 commits, 3 tags, subjects, authors and dates identical) In a scratch clone of `nstarman/figpress-plotly`: `git filter-repo --to-subdirectory-filter packages/figpress-plotly --tag-rename ':figpress-plotly/'`; compare `git log --format='%s|%an|%aI'` before and after (research R3); record the result in `baseline.md`
- [X] T019 [P] [US1] (3 commits, 1 tag, identical) The same for `nstarman/figpress-bokeh` into `packages/figpress-bokeh` with tags prefixed `figpress-bokeh/`
- [X] T020 [US1] Branch `import-python-packages`: add each scratch clone as a remote, fetch, `git merge --allow-unrelated-histories` once each; drop each package's own `.github/workflows/`, `.specify/` and `.claude/skills/` after diffing them against the root's (identical at Spec Kit 1.1.3) and keeping any difference in the package folder; keep each package's `.gitignore` (git reads nested ones), `LICENSE`, `AGENTS.md`, `CHANGELOG.md`, `specs/`, `uv.lock`; its constitution moves to `constitution.md` in the package folder until T039 merges it (the Spec Kit files and skills were identical to the root's apart from install timestamps); remove the package's name from `PENDING` in `scripts/check_family.py`
- [X] T021 [US1] Add both packages' jobs to `ci.yml` (their pytest, the examples built and compared, the timing check, the Playwright smoke job), run with `uv --directory packages/<name>`; keep the artefact uploads; paths in their tests are relative to the package, so no test edits are expected
- [X] T022 [P] [US2] `packages/figpress-plotly/release.json` (`{"npm": true, "test": "<the package's test command>"}`) and `packages/figpress-bokeh/release.json` (`{"npm": false, "test": …}`); their `scripts/version.py` already exist; their `AGENTS.md` Releasing sections name the prefixed tag; **figpress-plotly's `package.json` `repository` becomes `{"type": "git", "url": "git+https://github.com/nstarman/figpress.git", "directory": "packages/figpress-plotly"}` before its first monorepo release**: npm refuses a provenance publish whose repository differs from the workflow's (research R10)
- [X] T023 [P] [US5] `scripts/check_links.py`: every relative link in `specs/**` and `packages/*/specs/**` resolves; wire into `ci.yml`; fix what it finds (the packages' `research.md` links `../figpress-plotly/…` paths that no longer exist as written)
- [X] T024 [US1] Verify: each package's tests from its folder give the counts in `baseline.md`; the history comparison from T018–T019 holds in the merged repository; CI is green
- [X] T025 [US1] (#8, `307868c`; the four prefixed tags pushed, no release run started) Open the import pull request; merge with a **merge commit** (the only use of one besides T028; `figpress` allows it today); delete the scratch remotes
- [X] T026 [M] [US2] (done 2026-12-10; on PyPI through each project's own Publishing settings, not the pending-publisher form, which is only for projects that do not exist yet) The maintainer registers trusted publishers (contracts/releases.md): PyPI `figpress-plotly` and `figpress-bokeh` for `nstarman/figpress`, `release.yml`, environment `pypi`; npm `@nstarkman/figpress-plotly` for `nstarman/figpress`, `release.yml`, environment `npm` with **Allow `npm publish`** ticked
- [x] T027 [US2] Release `figpress-bokeh` and `figpress-plotly` from the monorepo (a version-bump pull request each, a dry run, then the tag with the maintainer's yes): each appears on its index, only it, and the package page links the monorepo; the npm publisher for figpress-plotly validates

**Checkpoint**: three packages released from `nstarman/figpress`; trusted publishing proven for PyPI and npm

---

## Phase 4: Stage 3 — import figpress-apps and the gallery

**Goal**: figpress-apps, its backport branches and tags, its CI and the gallery are in the monorepo.

**Independent test**: figpress-apps' suites match the baseline; the gallery builds at `/apps/`; a
backport dry run works from a `versions/figpress-apps/*` branch; its release publishes only itself.

- [X] T028 [US1] (22 commits across 4 branches and 8 tags, identical; PR #11) In a scratch clone of `nstarman/figpress-apps`: `git filter-repo --to-subdirectory-filter packages/figpress-apps --tag-rename ':figpress-apps/'` and rename the branches `versions/<x>` to `versions/figpress-apps/<x>`; compare history as in T018; import as in T020 with a **merge commit**, including the three `versions/figpress-apps/*` branches
- [X] T029 [US1] Port `tests.yml` into `ci.yml`: the Python matrix (3.11, 3.13), the Node matrix (20, 22), the smoke matrix (chromium, firefox, webkit) and the Cloudflare preview job (secrets guard kept), all under `packages/figpress-apps`, run when that folder or the shared files change; the preview builds the gallery with `examples/gallery.py`
- [X] T030 [P] [US2] `packages/figpress-apps/scripts/version.py` (the shape of figpress-plotly's, PyPI only; the inline tag check goes) with a test, `release.json` (`{"npm": false}`); its `AGENTS.md` Releasing section rewritten for `figpress-apps/vYYYY.MM.DD[.N]` tags and `versions/figpress-apps/<tag>.x` branches
- [X] T031 [US3] Extend `pages.yml`: check out the latest `figpress-apps/v*` tag, build the gallery with `examples/gallery.py` into `_site/apps/`; trigger also when a `Release` run for a `figpress-apps/v*` tag succeeds (`workflow_run`; a `release` trigger was tried first and rejected by the environment's main-only rule); update the gallery page's own links (`gallery.py`) to the monorepo; confirm locally that `_site/apps/globe/` and `_site/apps/globe.html` exist
- [X] T032 [US3] (#13, `d61c6de`: the branch's CI passes on the full matrix and the dry run built; first backport tag will be `figpress-apps/v2026.11.01.2`) The backport branches: `versions/figpress-apps/v0.1.x` and `v0.2.x` are the old semver figkit releases, git tags only and never on PyPI, so they get nothing (a tag on them runs no workflow); `versions/figpress-apps/v2026.11.01.x` is dated and published to PyPI, so one pull request into it adds the shared `release.yml`, a trimmed `ci.yml` (the figpress-apps Python, JS and smoke jobs, no change detection), `scripts/tag.py`, `scripts/version.py` and `release.json`; that pull request's CI shows the old code still tests green in the monorepo, and a dry run of `release.yml` on the branch proves a backport can be checked and built without publishing
- [x] T033 [M] [US2] (PyPI publisher registered 2026-12-10; the Cloudflare secrets are still to set, by the maintainer: `gh secret set CLOUDFLARE_API_TOKEN --repo nstarman/figpress`, the same for `CLOUDFLARE_ACCOUNT_ID`; the preview job passes without them) The maintainer registers the PyPI trusted publisher for `figpress-apps` (`nstarman/figpress`, `release.yml`, `pypi`) and sets the repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` in `nstarman/figpress`
- [x] T034 [US2] Release `figpress-apps` from the monorepo (version-bump pull request with the changelog's `## YYYY.MM.DD`, dry run, tag with the maintainer's yes); `pages.yml` deploys the gallery
- [x] T035 [US3] In a browser, open `https://nstarkman.space/figpress/apps/` and `…/globe/`: the globe loads, rotates and the linked panels respond; run `scripts/check_inventory.py` for the rows that now apply

**Checkpoint**: all four packages live and released from `nstarman/figpress`; the old gallery still serves

---

## Phase 5: Stage 4 — redirect, merge the rules, repoint, archive

**Goal**: every old address leads to the new one, the rules are merged, the consumers point at the
monorepo, and the old repositories are archived.

- [X] T036 [P] [US3] `redirect/index.html` and `redirect/404.html` (a `<meta http-equiv="refresh">` plus a script that keeps path, query and hash and maps `/figpress-apps/…` to `/figpress/apps/…`), with a test that feeds sample paths (`/figpress-apps/`, `/figpress-apps/globe/`, `/figpress-apps/globe.html?x=1#y`) through the mapping
- [x] T037 [US3] In `nstarman/figpress-apps` (the first write to an old repository): a pull request that makes `gallery.yml` deploy `redirect/` instead of the gallery; run it with `workflow_dispatch`; check the old address redirects
- [x] T038 [P] [US3] Pull requests to the three old repositories replacing their READMEs with a notice ("moved to `packages/<name>` in nstarman/figpress"), keeping the old text below it
- [X] T039 [P] [US5] (`scripts/check_constitution.py`: every principle of the four originals is in the merge; three family principles are amended on purpose, listed in `AMENDED`) Root `.specify/memory/constitution.md` **2.0.0**: Part I the family's rules (the four existing principles amended for the monorepo and prefixed tags), Part II each package's principles verbatim (plotly I–VI, bokeh I–VI, apps I–VII); `scripts/check_constitution.py` (run once) lists every `###` principle heading of the four originals and fails if one is missing from the merged text
- [X] T040 [US5] Merge the constitution (T039) and finish the root `AGENTS.md` (T014); per package a note on running a feature with `SPECIFY_FEATURE_DIRECTORY=packages/<name>/specs/NNN-…`
- [x] T041 [P] [US3] Pull request to `nstarman/skills`: the two figpress-apps entries in `.claude-plugin/marketplace.json` and `registry/figpress-apps-upgrade.json` → repository `nstarman/figpress`, path `packages/figpress-apps/skills/<name>`, ref `figpress-apps/v<T034's version>`, homepage links likewise
- [x] T042 [P] [US3] Pull request to `nstarman/nstarman.github.io`: `config/skills.json` `href` and `from` for the two figpress-apps skills
- [x] T043 [P] [US3] Pull request to `nstarman/syw-site`: the README link and the CI comment that name `nstarman/figpress-apps`
- [X] T044 [US3] (the three packages' project links changed with their 2026.12.10 releases; `family.json` now links each member's folder) Metadata: each package's `Repository`, `Homepage` and docs links and the `family.json` entries point at `https://github.com/nstarman/figpress` (`…/tree/main/packages/<name>`); they reach the indexes with each package's next release
- [x] T045 [US3] Run the full `scripts/check_inventory.py --install`; every row passes; record it in `specs/002-monorepo/baseline.md`
- [x] T046 [M] [US3] The maintainer says yes, then each of `nstarman/figpress-plotly`, `figpress-bokeh` and `figpress-apps` is archived (`gh api -X PATCH repos/nstarman/<name> -F archived=true`), **not deleted** (the maintainer agreed on 2026-12-09: figpress-apps hosts the gallery redirect, and published pages and pins link to all three); afterwards check that the old gallery address still redirects (an archived repository keeps serving its last Pages deployment; if it does not, the redirect moves to the fallback in the plan's risks)
- [x] T047 [US5] Set `nstarman/figpress` to squash-merge only (`allow_merge_commit=false`, `allow_rebase_merge=false`), as its constitution says; update its description and topics

**Checkpoint**: one repository; old addresses redirect; old repositories archived

---

## Phase 6: Polish

- [x] T048 [P] Run `quickstart.md` end to end and fix what it finds
- [x] T049 [P] Remove the scratch clones and remotes; delete the three local clones only if the maintainer asks (the archived repositories are the record)
- [x] T050 Tick every task, record the outcome in `specs/002-monorepo/baseline.md`, and note in `CHANGELOG.md` of each package the repository move

---

## Dependencies

- T001–T003 → everything. (T004, the gallery address, is confirmed.)
- Stage 1 (T005–T017) before stage 2: the workflows and the change detector are what the imports plug into.
- Stage 2 (T018–T027) before stage 3: trusted publishing for the shared `release.yml` is proven on
  the two simpler packages first. T026 (maintainer) before T027.
- Stage 3 (T028–T035) before stage 4. T033 before T034; T034 before T035 and T041.
- Stage 4: T036 before T037; T037 and T045 before T046 (archive last); T047 after T046.
- T006 and T010 together; T005 and T009 together; T018 and T019 in parallel; T041–T043 in parallel.

## Parallel examples

- Stage 1 tests: T005, T006, T007; then T009, T010, T014 beside T008.
- Stage 2: T018 and T019 (scratch clones), T022 and T023 beside T020–T021.
- Stage 4: T036, T038, T039; T041, T042, T043.

## Implementation strategy

1. **Smallest useful stop** = Stage 1 (T001–T017): `nstarman/figpress` has the new CI, release and
   Pages workflows and has released through them. Nothing else has moved; stopping here costs nothing.
2. Add the two Python packages (Stage 2), then check each released from the monorepo.
3. Add figpress-apps last (Stage 3): it has the pins, the gallery, the backport branches and the
   secrets.
4. Repoint and archive (Stage 4) only when all four have released from the monorepo and the
   inventory passes; archiving is the one step that is hard to undo (an archived repository can be
   unarchived, but the redirect deployment cannot be changed while it is).
5. The shared package for the copied code (spec 003) starts after T050.
