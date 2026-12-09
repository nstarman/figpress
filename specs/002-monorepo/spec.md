# Feature Specification: One repository for the figpress family

**Feature Branch**: `002-monorepo`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User description: "Refactor the figpress family (figpress, figpress-plotly,
figpress-bokeh, figpress-apps) from four repositories into one monorepo, because one place is
easier to keep track of for the maintainer, for users and for agents. Everything already published
keeps working. The copied code between figpress-plotly and figpress-bokeh is a separate, later
feature."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Work on the whole family from one clone (Priority: P1)

The maintainer, a contributor or an agent clones one repository and finds every package, its
tests, its specs and its full history. A change to one package runs only that package's checks;
a change that touches two packages (for example a fix to code figpress-plotly and figpress-bokeh
share) is one pull request.

**Why this priority**: it is the reason for the move. Nothing else matters if the family is not
easier to work on.

**Independent Test**: clone the repository once; for each package run its tests from its own
folder and get the same results as in its old repository; open a pull request that touches one
package and see only that package's checks run.

**Acceptance Scenarios**:

1. **Given** the monorepo, **When** a package's tests are run from its folder, **Then** they pass
   with the same set of tests as in the package's old repository on its last commit.
2. **Given** a pull request that changes only figpress-bokeh, **When** CI runs, **Then** only
   figpress-bokeh's checks (and the checks every change needs) run, and the pull request can still
   be merged with one required result.
3. **Given** a pull request that changes two packages, **When** CI runs, **Then** both packages'
   checks run.
4. **Given** the monorepo, **When** someone runs `git log` or `git blame` on a package's file,
   **Then** the commits from the package's old repository are there with their messages, authors
   and dates.

---

### User Story 2 - Release one package without touching the others (Priority: P1)

The maintainer releases a package by pushing a tag that names it. Only that package is tested,
built and published, to the same indexes with the same trusted publishing as today and with no
stored secret. A tag whose version does not match the package fails before anything is published.

**Why this priority**: the packages have different cadences (figpress-apps backports fixes to old
versions; the others release as they change); one package's release must never publish another.

**Independent Test**: push a release tag for figpress-bokeh; PyPI gets figpress-bokeh and nothing
else; push a tag with a wrong version; the run fails before publishing.

**Acceptance Scenarios**:

1. **Given** a tag naming figpress-bokeh and its version, **When** the release workflow runs,
   **Then** figpress-bokeh is published to PyPI from that commit and no other package is.
2. **Given** a tag whose version differs from the named package's version, **When** the workflow
   runs, **Then** it fails before publishing.
3. **Given** a package that is on npm (figpress, figpress-plotly), **When** its tag is pushed,
   **Then** its npm package is published too, with provenance.
4. **Given** two packages tagged on the same day, **When** both are released, **Then** each gets
   its own version and neither run affects the other.
5. **Given** a version already on an index, **When** its tag is pushed again, **Then** the index is
   skipped with a notice, as today.

---

### User Story 3 - Everything already published keeps working (Priority: P1)

Nothing that exists today stops working: every published package version stays installable with
the same command, the gallery and the family website stay at their addresses (or redirect from
them, deep links included), skill pins that name an old release still resolve, and the old
repositories' addresses still lead somewhere useful.

**Why this priority**: figpress-apps webapps are published next to papers and are expected to keep
working for a decade; papers pin exact releases; skills pin tags.

**Independent Test**: run the compatibility inventory (`contracts/compatibility.md`) after the
move: every address, install command and pin in it resolves to the same content or redirects to it.

**Acceptance Scenarios**:

1. **Given** the move is done, **When** `pip install figpress-apps==<any released version>` or
   `npm install @nstarkman/<name>@<any released version>` is run, **Then** it installs as before.
2. **Given** a paper links to `https://nstarkman.space/figpress-apps/<path>`, **When** a reader
   opens it, **Then** they reach the same gallery page, by redirect if it moved.
3. **Given** the skills marketplace pins `nstarman/figpress-apps` at `v2026.11.01`, **When** a
   user installs those skills, **Then** they install, and a release made after the move is
   offered from the new location.
4. **Given** someone follows a link to an old repository, **When** it opens, **Then** it says the
   repository moved, links to the new place, and its releases and tags are still readable.
5. **Given** a paper pins an old figpress-apps release that needs a bug fix, **When** the fix is
   backported, **Then** it can be released as `<old version>.N` as before.

---

### User Story 4 - One family list that cannot disagree with the packages (Priority: P2)

The family's list of members is kept once, next to the packages it describes, and a check fails
when a package in the repository is missing from the list, or when a listed name differs from the
package's own name on its index.

**Why this priority**: the packages and their list were in different repositories, and the
`figpress` packages on PyPI and npm lagged the website for a week after figpress-bokeh was added.

**Independent Test**: add a package folder without listing it, or rename one in its metadata
only; CI fails and names the mismatch.

**Acceptance Scenarios**:

1. **Given** every package folder is listed with matching names, **When** CI runs, **Then** the
   check passes.
2. **Given** a package folder that is not in the list, **When** CI runs, **Then** it fails and
   names the folder.
3. **Given** the list changes, **When** the website is built, **Then** it lists the same members.

---

### User Story 5 - One set of rules for agents and contributors (Priority: P2)

A contributor or agent finds one entry point for the family (what each package is, how to run and
release it, how specs and constitutions work) and, inside each package, the package's own
guidance. The constitutions are merged: one document holds the family's rules and each package's
principles, none lost.

**Why this priority**: four constitutions, four agent guides and four spec sequences in four
places is the cost the move removes; a merge that dropped a package's principles would be worse
than no move.

**Independent Test**: every principle of the four constitutions appears in the merged one under
its package; every spec folder of the four repositories is present and its links still resolve.

**Acceptance Scenarios**:

1. **Given** the merged constitution, **When** compared with the four originals, **Then** every
   principle is present, wording unchanged, under its package or under the family's rules.
2. **Given** a spec in any package, **When** its relative links are followed, **Then** they
   resolve.
3. **Given** an agent opens a package folder, **When** it reads the guidance there and at the
   root, **Then** it can run that package's tests and release it without other documents.

### Edge Cases

- A tag names a package that does not exist, or the tag has no package name: the release workflow
  does nothing and says why; it never publishes by guessing.
- Two packages' tags are pushed together: two independent runs, each with its own result.
- A pull request touches only the root documentation: the checks every change needs still run,
  and no package is tested.
- The old repositories' GitHub Pages sites: the gallery's address moves because one repository has
  one Pages site; the old site is kept as a redirect for the gallery's paths, deep links included.
- Old repositories receive pushes after the move: they are archived, so they cannot.
- A paper pins a figpress-apps release from before the date scheme (`v0.1.0`, `v0.2.0`): its
  backport branches and tags survive the move.
- Secrets that live in a repository's settings (Cloudflare tokens for gallery previews) do not
  move with the code; the previews pass without deploying until they are set again.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: One repository, `nstarman/figpress`, MUST contain the four packages (figpress,
  figpress-plotly, figpress-bokeh, figpress-apps), the family website and the family list, each
  package in its own folder with its own project metadata, tests, changelog and licence.
- **FR-002**: Each package's full history, tags and branches MUST be preserved in the monorepo:
  commits keep their messages, authors and dates, and a file's history follows into the package
  folder. Tags and branches MUST be named so that they cannot collide across packages.
- **FR-003**: Each package MUST keep building, testing and installing on its own, with the
  toolchain and Python and Node versions it supports today (figpress-apps: Python 3.11 to 3.13;
  figpress-plotly: 3.11 or newer; figpress-bokeh: 3.12 or newer). A package MUST NOT require
  another package, or the whole repository, to be installed.
- **FR-004**: CI MUST run a package's checks when that package (or the shared workflow files)
  changes, and only then, and MUST report one result that a pull request can require.
- **FR-005**: A release tag MUST name the package and the version
  (`<package>/vYYYY.MM.DD[.N]`); the release workflow MUST publish only that package, from the
  tagged commit, after checking the tag against the package's version and running its tests.
- **FR-006**: Publishing MUST use trusted publishing from the monorepo for every package and index
  it publishes to, with no token stored, and MUST skip a version already on an index.
- **FR-007**: PyPI and npm names, install commands and every published version MUST be unchanged.
  New releases MUST name the monorepo and the package's folder as their repository and
  documentation addresses.
- **FR-008**: The family website MUST stay at `https://nstarkman.space/figpress/`. The
  figpress-apps gallery MUST be published from the monorepo, and every address under the old
  gallery address MUST redirect to its new address.
- **FR-009**: The skills marketplace, the website's skill list and the documents that link to the
  old repositories MUST be updated to the monorepo's addresses once a release exists there; until
  then the old pins MUST keep resolving.
- **FR-010**: Each old repository MUST be archived, not deleted, after the monorepo has released
  every package once, with a README that says where the package moved.
- **FR-011**: The family list MUST live in one file inside the `figpress` package's folder, and CI
  MUST fail when a package folder (other than `figpress`, the list's home) is missing from it or a
  name in it differs from the package's.
- **FR-012**: There MUST be one Spec Kit setup at the root and one merged constitution holding the
  family's rules and each package's principles verbatim. Each package's specs MUST keep their
  numbers and folders so links in them stay valid; family-wide specs live in the root `specs/`.
- **FR-013**: The root MUST have one agent guide for the family, and each package MUST keep its own.
- **FR-014**: The migration MUST be done in steps that can each be checked and undone before the
  old repositories are archived, with the maintainer's own steps (registering trusted publishers,
  secrets, archiving) listed.

### Key Entities

- **Package**: a folder with its own project metadata, tests, changelog, version and release
  tags; published to one or two indexes.
- **Release tag**: `<package>/vYYYY.MM.DD[.N]`, naming one package and one version.
- **Family list**: the file that lists every member with its purpose, addresses and index names.
- **Compatibility inventory**: every published address, install command and pin that must keep
  working (`contracts/compatibility.md`).
- **Old repository**: one of the three repositories folded in, kept archived with a pointer.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: One clone gives all four packages and all their history; each package's test suite
  runs from its folder with the same tests passing as on its old repository's last commit.
- **SC-002**: Every package is released once from the monorepo, each publishing only itself, and
  the released versions install from PyPI (and npm where applicable).
- **SC-003**: Every entry of the compatibility inventory resolves to the same content, or
  redirects to it, after the move; none returns an error.
- **SC-004**: A change to one package triggers no other package's tests; a change to two triggers
  both.
- **SC-005**: Adding a package folder without listing it in the family list fails CI.
- **SC-006**: The merged constitution contains every principle of the four originals.
- **SC-007**: After the old repositories are archived, the maintainer's routine for releasing,
  changing two packages at once and finding the family's documents needs one repository.

## Assumptions

- The monorepo is the existing `nstarman/figpress` repository, which keeps its address, website,
  environments (`github-pages`, `pypi`, `npm`) and the trusted publishers of the `figpress`
  package.
- The three other repositories are folded in with their history (about 30 commits in all) and then
  archived; nothing is deleted, now or later (agreed by the maintainer on 2026-12-09: the old
  gallery address's redirect is served by the archived figpress-apps repository, and published
  package pages and skill pins link to all three).
- Packages stay independent at runtime. Sharing the code figpress-bokeh copied from figpress-plotly
  is a separate later feature (`003`), and a uv workspace waits for it: the packages' Python
  ranges differ (3.11 or newer; 3.12 or newer) and one shared lock would force the newest.
- The gallery moves from `nstarkman.space/figpress-apps/` to `nstarkman.space/figpress/apps/`,
  because one repository has one GitHub Pages site. The old address redirects. (Confirmed by the
  maintainer on 2026-12-09.)
- Tags already published keep their names in the old repositories, which stay readable; copies
  with a package prefix are made in the monorepo for packages' history.
- The maintainer registers trusted publishers on PyPI and npm, sets repository secrets and
  archives the old repositories; those steps cannot be done from code.
- GitHub rulesets and branch protection are not used today; required checks, if added, use the
  single result from FR-004.
