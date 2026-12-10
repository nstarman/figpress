# Feature Specification: Shared code in figpress-plotly and figpress-bokeh

**Feature Branch**: `spec-003-shared-code` (spec directory `003-shared-figure-core`)

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Share the code that figpress-bokeh copied from figpress-plotly (units,
fonts, compare, the maths parser and the theme code, about 400 lines) so each fix is made once. The
spec decides and justifies what the sharing looks like, what stays identical for users (install
commands, import names, outputs, the published pins), how a change to shared code releases the
dependants, and how CI runs path-aware over it. Out of scope: new figure features, the family list
generation, figpress-apps."

## What is actually shared (measured 2026-12-10)

The description's "about 400 lines" overstates the identical part. Comparing
`packages/figpress-plotly/src/figpress_plotly` with `packages/figpress-bokeh/src/figpress_bokeh`:

| Module | State | What differs |
|--------|-------|--------------|
| `fonts.py` | copy, 3 lines differ | the CSS family names (`fp-*` against `fb-*`) |
| `text.py`, the maths parser `runs` and its helpers | copy | the rest of `text.py` (placing text) is each package's own |
| `compare.py` | diverged | figpress-bokeh generalised frame detection to several panels; figpress-plotly still finds one frame |
| `units.py` | diverged by design | figpress-plotly uses CSS px (4/3 per pt); figpress-bokeh draws at 8 px per pt in print, 4 on the web |
| `style.py` | diverged by design | the settings are the same; one becomes a Plotly template, the other a Bokeh theme |
| `js/index.js` | not shared | 185 and 259 lines, one runtime per library |

So the sharing is smaller and more honest than "copy back": a few identical pieces (fonts, the
parser), one piece where the newer copy is the better one (`compare`), and two pieces that must
stay separate because the libraries differ. The copies' headers say "copied from figpress-plotly at
f6d48b2", so every later fix to one has already needed a manual port to the other.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A fix to shared logic is made once (Priority: P1)

The maintainer or a contributor finds a bug in how a label with mathematics is parsed, or in how a
paper's fonts are registered. They fix it in one place, with one test, and both figpress-plotly and
figpress-bokeh have it, with no manual port and no chance that one package keeps the old behaviour
unnoticed.

**Why this priority**: it is the whole reason for the feature. Copies already diverged once
(`compare`), and a divergence nobody chose is a bug nobody found.

**Independent Test**: change one behaviour of the parser in the shared place; both packages' tests
for it change together, and a deliberate divergence (a package changing its copy alone) fails a
check that names the file.

**Acceptance Scenarios**:

1. **Given** the maths parser is wrong for a case, **When** the maintainer fixes it once, **Then**
   figpress-plotly and figpress-bokeh both parse the case correctly and the shared tests cover it.
2. **Given** a change that edits a shared file in only one package's folder, **When** CI runs,
   **Then** it fails and says which file differs from its single source.
3. **Given** figpress-plotly's `compare` and figpress-bokeh's, **When** the shared version is
   made, **Then** it is the multi-panel one, and figpress-plotly's single-frame results and tests
   are unchanged.

---

### User Story 2 - Nothing changes for a paper's author (Priority: P1)

A paper's author installs `figpress-plotly` or `figpress-bokeh` exactly as before, imports the same
names, and gets the same PDF and the same web figure. Pins that already exist (`figpress-plotly==…`,
`@nstarkman/figpress-plotly@…`, a git pin at a tag) still install and still draw the same figure.

**Why this priority**: papers pin versions for years, and the family's constitution says each package
installs on its own.

**Independent Test**: build every example in both packages before and after; the PDFs match
(`compare` reports no element moved), and `pip install figpress-plotly`/`figpress-bokeh` into a clean
environment works without installing anything else of the family.

**Acceptance Scenarios**:

1. **Given** an existing paper pinned to a released version, **When** it is built, **Then** nothing
   about the install or the output changes.
2. **Given** a clean environment, **When** only `figpress-bokeh` is installed, **Then** it imports and
   draws a figure without any other figpress package present.

---

### User Story 3 - A change to shared code reaches the dependants through ordinary releases (Priority: P2)

When a shared piece changes, the maintainer releases figpress-plotly and figpress-bokeh with the
existing tag-driven flow; a release of one does not publish the other by accident, and neither
release can ship a stale copy.

**Why this priority**: the release flow is the family's main discipline (date versions, prefixed
tags, no stored tokens); sharing must fit it, not replace it.

**Independent Test**: change a shared file, open one pull request; CI runs both dependants' checks;
tag one package and see only that package publish, with the shared piece at the pull request's
content.

**Acceptance Scenarios**:

1. **Given** a pull request that changes only shared code, **When** CI runs, **Then** both
   dependants' jobs run (and figpress-apps and figpress do not), and the aggregate result is one
   check.
2. **Given** a pull request that changes only figpress-bokeh's own code, **When** CI runs, **Then**
   only figpress-bokeh's jobs run.
3. **Given** a release tag for one package, **When** the release runs, **Then** it publishes only
   that package, built from the repository at the tag, with the shared pieces inside it.

---

### User Story 4 - A contributor can tell what is shared (Priority: P3)

A contributor opening either package sees which files are shared, where the single source is, and
how to change it, from the package's `AGENTS.md` and from the repository's, without reading a spec.

**Why this priority**: a rule nobody can find is a rule that is broken by the next copy.

**Independent Test**: from a clean clone, follow the documentation to change a shared piece and
open a pull request without asking anyone.

**Acceptance Scenarios**:

1. **Given** a shared file in a package, **When** a contributor opens it, **Then** its header says
   it is shared and names the single source.

---

### Edge Cases

- Python floors differ (figpress-plotly 3.11 or newer, figpress-bokeh 3.12 or newer): the shared code
  MUST run on 3.11, because figpress-plotly's floor is lower.
- A change that must differ per package (the fonts' CSS family names): the shared piece takes it as
  a parameter or a per-package constant; the file itself stays identical.
- A fix wanted in only one package for a while: it is made in that package's own code, outside the
  shared pieces, with a note, and the shared piece stays unchanged.
- A tag cut from a branch where the shared source and a package's copy differ: the release fails
  before publishing.
- An old backport branch or old tag: untouched; the sharing applies from the next release on.
- `compare` generalised to several panels must still return figpress-plotly's single-frame element
  names (`left`, `right`, `top`, `bottom`).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Each piece of code the two packages have in common (the fonts registration, the maths
  parser, the PDF comparison) MUST exist once in the repository as the source of truth.
- **FR-002**: Both packages MUST get the shared pieces without a user installing anything else:
  `pip install figpress-plotly` and `pip install figpress-bokeh` each work in an empty environment,
  and `npm` installs of figpress-plotly work as before.
- **FR-003**: Import names, command-line names, function signatures, install commands and published
  package names MUST NOT change for users of either package.
- **FR-004**: Each package's figures MUST be unchanged: every example's PDF, measured with
  `compare` against the previous release, has no element moved beyond tolerance.
- **FR-005**: CI MUST fail when a package's shared file differs from its source, naming the file.
- **FR-006**: CI MUST run both dependants' checks when shared code changes, only the touched
  package's checks when only that package changes, and report one aggregate result.
- **FR-007**: A release MUST publish only the package its tag names, MUST contain the shared pieces
  as they are at the tag, and MUST fail before publishing if they differ from the source.
- **FR-008**: The shared `compare` MUST be the multi-panel version, with figpress-plotly's
  single-frame output unchanged.
- **FR-009**: Units (px per pt) and the style-to-library mapping MUST stay in each package, because
  they differ by design; the spec's plan records why.
- **FR-010**: Each shared file MUST say in its header that it is shared and where its source is, and
  both `AGENTS.md` files and the root one MUST say how to change shared code.
- **FR-011**: The constitution's Principle V (no package requires another to be installed) MUST stay
  true; the chosen form keeps it, so no amendment is expected, and the plan's constitution check says so.
- **FR-012**: The shared pieces MUST live once in a single source folder of the repository; a script
  copies them into each package, and CI fails when a copy differs from the source (decided by the
  maintainer on 2026-12-10, over a third published package, which would add a name to release and pin
  and amend Principle V, and over a drift report alone, which still leaves fixes made twice). Each
  package therefore still installs alone, and no new PyPI or npm project is created.

### Key Entities

- **Shared piece**: a module both packages need, with one source of truth and the copies (if any)
  each package ships.
- **Dependant**: figpress-plotly or figpress-bokeh, which ships the shared pieces.
- **Drift**: a package's copy of a shared piece that differs from the source.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A fix to a shared piece is one pull request touching one file and one test, and both
  packages' next releases contain it (0 manual ports).
- **SC-002**: A deliberate one-sided edit to a shared file is rejected by CI in under 2 minutes with
  the file named.
- **SC-003**: Every example in both packages produces a PDF with no element moved beyond the existing
  tolerance against the previous release (100% of examples).
- **SC-004**: `pip install` of either package in an empty environment succeeds and the package draws
  a figure, with no other figpress package installed.
- **SC-005**: A pull request that changes only shared code runs both dependants' checks and no other
  package's; one that changes only one package's own code runs only that package's.
- **SC-006**: The release workflow's dry run for each package passes unchanged in its steps (resolve,
  build, check), and a real release publishes only that package.
- **SC-007**: The lines duplicated between the two packages' source (measured by a script) fall to
  zero for the shared pieces.

## Assumptions

- The identical or nearly identical pieces are `fonts`, the maths parser in `text`, and `compare`; the
  measurement in "What is actually shared" is the starting point and the plan re-measures it.
- The JavaScript runtimes (`js/index.js`) are not shared: they are one runtime per library.
- figpress-apps and figpress (the home package) are unaffected and out of scope; no new figure
  features and no change to the family list are part of this feature.
- The maintainer prefers the smallest mechanism that keeps each package installable alone (the
  constitution's Principle V), which is why the single source copied into each package was chosen (FR-012).
- A uv workspace is deferred to the plan: it is a development convenience and needs the Python floors
  reconciled, not a requirement of the sharing.
