# Research: One repository for the figpress family

Decisions for [plan.md](plan.md). Facts were read from the four repositories on 2026-12-09.

## What the four repositories are today

| | figpress | figpress-plotly | figpress-bokeh | figpress-apps |
|---|---|---|---|---|
| Commits / tags | 6 / 2 | 7 / 3 | 3 / 1 | 20 / 8 (+3 `versions/*.x` branches) |
| Toolchain | Python + Node (site, CLI) | Python + JS runtime (npm) | Python + JS runtime (in the wheel) | Python + JS (in the wheel), anywidget |
| Python | ≥ 3.10 | ≥ 3.11 | ≥ 3.12 | ≥ 3.11 (CI: 3.11, 3.13) |
| Published | PyPI, npm | PyPI, npm | PyPI | PyPI |
| Workflows | ci, pages, release | ci, release | ci, release | tests, release, gallery |
| Pages site | `/figpress/` (family) | none | none | `/figpress-apps/` (gallery) |
| Repo secrets | none | none | none | `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` |
| Environments | github-pages, npm, pypi | npm, pypi | pypi | github-pages, pypi (and a leftover `copilot`) |

No package installs another. The only sharing is by copy: figpress-bokeh copied `units`, `fonts`,
`compare`, the maths parser and the theme code from figpress-plotly (about 400 lines).

Outside the four: the skills marketplace (`nstarman/skills`) pins figpress-apps at `v2026.11.01`,
path `skills/<name>`; `nstarman.github.io/config/skills.json` links the same tag; syw-site's README
links the repository; a paper's published link points at the gallery's `globe/` page.

## R1. Layout

- **Decision**: `nstarman/figpress` becomes the monorepo, with

  ```text
  packages/figpress/  packages/figpress-plotly/  packages/figpress-bokeh/  packages/figpress-apps/
  site/               the family website's builder and style
  .specify/  specs/   one Spec Kit; family-wide specs
  .github/workflows/  ci.yml  release.yml  pages.yml  (shared, path-aware)
  AGENTS.md  README.md  LICENSE
  ```

  Each package folder is what its repository's root is today (`pyproject.toml`, `src/`, `tests/`,
  `CHANGELOG.md`, `AGENTS.md`, `package.json`, `scripts/version.py`, its `specs/`).
- **Rationale**: the figpress repository already has the website, the environments and the
  trusted publishers of `figpress`; moving the three others in changes the least. `packages/<name>`
  keeps the package's folder name equal to its index name, which the checks in R9 rely on.
- **Alternatives**: a new repository (loses the publishers and Pages setup and the address);
  packages at the root (the root is the home of the website and the agent guide).

## R2. No uv workspace yet

- **Decision**: each package keeps its own `pyproject.toml` and `uv.lock`; commands run as
  `uv --directory packages/<name> run pytest`. No root workspace.
- **Rationale**: a uv workspace resolves one lock for the intersection of the members' Python
  ranges, so figpress-apps' 3.11 support (tested in CI) would stop being locked; the packages share
  no dependency to unify. A workspace earns its place when a shared package (feature 003) exists.
- **Alternatives**: a workspace now (forces 3.12 for all, no benefit yet).
- **Revisited 2026-12-10, after feature 003: still no workspace.** Feature 003 shared the code as
  copies of `shared/` (no shared package), so the condition above never came true. A trial on a
  clone gave one lock for `requires-python >=3.12` only: figpress-plotly (3.11 floor) and figpress-apps
  (tested on 3.11 in CI) could no longer be run or locked on 3.11 ("`requires-python` declarations do not
  permit this version"); the merged lock was 1,579 lines against 1,462 for the three separate ones;
  `uv --directory packages/<name> run` installs only that member; and `uv build` writes to the root
  `dist/`, not `packages/<name>/dist/` that `release.yml` reads. Reopen it only if a package that others
  depend on is published, or if every package's floor reaches 3.12.

## R3. History

- **Decision**: rewrite each old repository in a scratch clone with `git filter-repo
  --to-subdirectory-filter packages/<name> --tag-rename ':<name>/' --refs ...` (so tag `v2026.11.01`
  becomes `figpress-apps/v2026.11.01`, and branch `versions/v0.1.x` becomes
  `versions/figpress-apps/v0.1.x`), then merge each into the monorepo with
  `git merge --allow-unrelated-histories` through a pull request merged with a **merge commit**.
  Nothing is pushed to the old repositories.
- **Rationale**: histories are tiny (about 30 commits) so preserving them is cheap, `git blame`
  keeps working, and the specs' references to dated work stay true. The squash-only rule cannot
  carry an unrelated history (a squash would drop it), so these import PRs are merged with a merge
  commit; `figpress` allows all merge methods today, and the plan turns it to squash-only
  (as its constitution says) after the last import.
- **Alternatives**: start fresh and archive the old repositories as the history (loses blame and
  makes `git log` per package point elsewhere); rebase-merge (needs a common ancestor).
- **Check**: for each package, `git log --oneline` of its folder in the monorepo has the same
  subjects, authors and dates as the old repository's `main`.

## R4. Tags and branches

- **Decision**: release tags are `<package>/vYYYY.MM.DD[.N]`; backport branches are
  `versions/<package>/<tag>.x`. The old bare tags stay in the old repositories and are copied
  with the prefix by R3. The workflow trigger is `tags: ["*/v*"]`; a tag whose prefix is not a
  `packages/` folder does nothing and says why.
- **Rationale**: one repository has one tag namespace, and every package uses `vYYYY.MM.DD`. A
  prefix keeps them apart and lets a workflow tell the package from the tag. Slashes are valid in
  tag names and in the trigger's glob.
- **Alternatives**: `<package>-vYYYY.MM.DD` (ambiguous for `figpress` and `figpress-bokeh`: the
  `figpress-` prefix of `figpress-bokeh-v…` also matches `figpress`); a separate tag-triggered
  workflow per package (four files that differ in one word).

## R5. Release workflow

- **Decision**: one `release.yml`, run by a prefixed tag. A first job parses the tag into
  `package` and `version`, checks that `packages/<package>` exists and runs that package's
  `scripts/version.py check`; the build job tests and builds only that package (it reads the
  package's Python and Node needs from a small per-package `release.json`: `{"npm": true,
  "node": 24}`); the `pypi` and `npm` jobs publish its artefacts under the environments `pypi` and
  `npm`. figpress-apps gets a `scripts/version.py` (the others have one; apps checks the tag
  inline today) so the check is the same everywhere.
- **Trusted publishing**: PyPI and npm trusted publishers are keyed by repository, workflow file
  and environment. All four packages therefore register `nstarman/figpress`, `release.yml`,
  environment `pypi` (and `npm` for the two on npm). The `figpress` package's existing entries
  already match. A second publisher entry is added to each of the other projects; the old entries
  stay until the old repositories are archived.
- **Rationale**: one workflow means one file to read, one place for the tag check, and one
  trusted-publisher shape. Gating by tag means a release can only publish what its tag names.
- **Alternatives**: per-package workflow files and environments (more files, more publisher
  entries, no gain); publishing every changed package on every tag (the cadences differ, and
  figpress-apps backports to old versions).

## R6. CI

- **Decision**: one `ci.yml`. A `changes` job lists which package folders changed (a few lines of
  `git diff --name-only` against the base, no third-party action) and whether the shared
  workflow or root files changed; each package has its own job(s), run only if its folder or the
  shared files changed; a final `ci` job fails if any needed job failed or was cancelled, and is the
  one result a pull request can require. figpress-apps keeps its matrix (Python 3.11 and 3.13,
  Node 20 and 22, three browsers) and the Cloudflare preview; figpress-plotly and figpress-bokeh keep
  their Chrome-based jobs (examples, comparison, timing) and Playwright smoke jobs.
- **Rationale**: GitHub's workflow-level `paths:` filters skip the whole workflow, so a required
  check never reports; a `changes` job with a final aggregate avoids that.
- **Alternatives**: `paths:` per workflow (required checks hang); a monorepo build tool (a new
  toolchain for four small packages).

## R7. GitHub Pages: one site, two sources

- **Decision**: `pages.yml` builds one artefact: the family website at `/` and the figpress-apps
  gallery at `/apps/`, so the addresses are `nstarkman.space/figpress/` and
  `nstarkman.space/figpress/apps/`. It runs on a push to `main` that changes `site/` or
  `packages/figpress/family.json`, and when a `Release` run for a `figpress-apps/v*` tag succeeds (a
  `workflow_run` trigger: the `github-pages` environment accepts deployments only from `main`, and
  the `release` event runs on the tag, which it rejected); the gallery part is built
  from the **latest `figpress-apps/v*` tag** (checked out beside `main`), as today's gallery is
  "built with the released package". The Cloudflare preview job moves with figpress-apps' CI and
  builds the gallery the same way.
- **Old gallery address**: before the old `figpress-apps` repository is archived, its Pages site is
  replaced by a redirect site: an `index.html` and a `404.html` that send
  `/figpress-apps/<anything>` to `/figpress/apps/<anything>` (a `<meta http-equiv="refresh">` plus a
  script that keeps the path, query and hash). Archived repositories keep serving the last Pages
  deployment. The paper's published `globe/` link keeps working this way.
- **Rationale**: a repository has exactly one Pages site, and the gallery's address is the one
  published artefact readers hold. Redirecting is the only way to keep it without a second
  repository.
- **Alternatives**: keep `figpress-apps` unarchived as a Pages-only shell (a fifth home to
  explain); serve the gallery from Cloudflare Pages at the old address (changes hosting, needs
  DNS work, and the Cloudflare project is for previews).

## R8. Spec Kit and constitutions

- **Decision**: one `.specify/` at the root (the figpress one). Family-wide features live in the
  root `specs/` (`001-family-home`, `002-monorepo`, …); each package's specs move to
  `packages/<name>/specs/` with their numbers and folders unchanged, so links inside them stay
  valid; a package's feature is run with `SPECIFY_FEATURE_DIRECTORY` set to its folder. Each
  package's `.specify/` is dropped (the commands and templates are identical at Spec Kit 1.1.3),
  after checking they are.
- **Constitution**: one document, **version 2.0.0** (a MAJOR amendment: figpress's own text says
  each package lives in its own repository). Part I is the family's rules (the website and
  family list, a real figpress package, releases from tags without stored secrets, squash merges,
  Spec Kit, and the new rules for tags and packages). Part II holds each package's principles
  verbatim under its name: figpress-plotly I–VI, figpress-bokeh I–VI, figpress-apps I–VII. The
  "releases" principle that each repeats is kept once in Part I and referenced by each package's
  section (its package-specific parts, such as npm naming, stay verbatim).
- **Rationale**: Spec Kit finds the constitution and `specs/` from the repository root, and the
  packages' principles are about their code, not about where it lives.
- **Alternatives**: one constitution per package folder (Spec Kit would not find them); global
  spec numbering (renames folders that links, `research.md`s and commits refer to).

## R9. The family list and its check

- **Decision**: `family.json` moves to `packages/figpress/family.json`, so the `figpress` package
  builds from its own folder (its sdist and wheel contain it, as now) and the website's builder
  reads it there. `scripts/check_family.py`, run by a root test on every change, checks that every
  `packages/*` folder except `figpress` (the list's home, not a member of it) is a member whose
  `name` equals the folder, the PyPI name in its `pyproject.toml` and (if it has an npm index) the
  `name` in its `package.json`, and that every member has a folder. Members whose packages are not
  imported yet are in an explicit `PENDING` set that shrinks to empty as each is imported.
- **Rationale**: removes the failure that happened (a package added, the list and bundles
  behind), without inventing a generator; the list's prose (purpose, notes) is not metadata.
- **Note**: the bundled copy in a published `figpress` release still needs a release to refresh;
  that is inherent to bundling and is now the only lag left.

## R10. Package metadata and links

- **Decision**: from each package's first monorepo release, `Repository` is
  `https://github.com/nstarman/figpress`, `Homepage` is
  `https://nstarkman.space/figpress/`, and documentation links point at
  `…/tree/main/packages/<name>#readme`. `family.json` entries change the same way. Already
  published versions keep their old links; the old repositories stay readable and say where
  they moved.
- **npm provenance**: npm refuses to publish with provenance when `package.json`'s `repository.url`
  differs from the repository the workflow runs in. So before a package's first monorepo release its
  `package.json` `repository` must be `git+https://github.com/nstarman/figpress.git` with
  `"directory": "packages/<name>"` (figpress's already names this repository). PyPI trusted
  publishing has no such check.
- **Rationale**: PyPI and npm metadata cannot be edited after a release.

## R11. The skills and other consumers

- **Decision**: the pins stay valid because the old repository and its tags remain. After the
  first figpress-apps release from the monorepo, the marketplace entries change to
  `url: nstarman/figpress`, `path: packages/figpress-apps/skills/<name>`, `ref:
  figpress-apps/v<new>`, and `nstarman.github.io/config/skills.json`, `skills/registry/*.json` and
  syw-site's links change likewise. These are pull requests in three other repositories.
- **Rationale**: nothing may break at the move; the pins move when there is something new to pin.

## R12. Backports for pinned papers

- **Decision**: figpress-apps keeps its rule (a fix for an old release goes on
  `versions/<tag>.x` and is released as `<tag>.N`) in the monorepo as
  `versions/figpress-apps/<tag>.x` with tags `figpress-apps/v<tag>.N`. The release workflow runs from
  the tagged commit, so a backport branch needs the workflow file. Only the dated branch does:
  `versions/figpress-apps/v2026.11.01.x` is published to PyPI, so one pull request into it adds the
  shared `release.yml`, a trimmed `ci.yml` (figpress-apps' Python, JS and smoke jobs without change
  detection, so a backport pull request is tested) and the helpers `release.yml` calls
  (`scripts/tag.py`, the package's `scripts/version.py` and `release.json`). The two old semver
  branches (`v0.1.x`, `v0.2.x`, the figkit releases) were git-tag-only, never on PyPI: a tag on them
  runs no workflow because they have none, and they stay as imported.
- **Rationale**: papers pin exact versions; the fix path must survive the move.

## R13. What stays out

- The shared package for the copied code (feature 003), generating the family list, a workspace,
  changing any package's API, and moving the Chrome-print speed work.
