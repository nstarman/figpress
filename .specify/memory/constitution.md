# figpress Constitution

figpress is the home of a family of packages for the figures of scientific papers: figures that go
to press as print figures and to the web as interactive ones. This repository holds the family's
packages (`packages/`), its website (`site/`) and the rules they share.

Part I applies to everything in the repository. Part II holds each package's own principles, as they
were ratified in the package's own repository, with an *Amended in 2.0.0* note where moving here
changes a statement; they apply to that package's folder, and Part I wins where they differ.

# Part I. The family

### I. One home for the family

- The website lists every `figpress-*` package: what it is for, how to install it, and where its
  code, documentation and releases are.
- The family's members are recorded once, in `packages/figpress/family.json`; the site is built from
  it, and CI fails when a package folder is missing from it or a name in it differs from the
  package's. Adding a package to the family is a pull request that adds its folder and its entry.
- Rationale: one list cannot disagree with itself or with the packages it describes; a site and a
  README edited separately can.

### II. A real package, not a squat

- `figpress` on PyPI (`@nstarkman/figpress` on npm, which refuses the unscoped name as too
  similar to `figures`; the family's npm packages are all `@nstarkman/<name>`) is a small, working
  package: it describes the family, lists its
  members (from `family.json`) and points to the website. It MUST NOT claim functionality it does
  not have, and MUST NOT depend on the other `figpress-*` packages until a member is useful to
  install by itself through it.
- Rationale: the name is claimed so the family owns it; a placeholder that pretends to do more
  misleads people who install it.

### III. Static and dependency-free site

- The website is plain HTML and CSS served by GitHub Pages, generated from
  `packages/figpress/family.json` by a standard-library Python script (`site/build_site.py`). No
  framework, bundler or runtime dependency. The figpress-apps gallery is served under `/apps/` of the
  same site, built from the latest figpress-apps release by that package's own tools
  (`site/build_pages.py`); the family's own pages stay plain HTML and CSS.
- Rationale: the family's pages must keep working as long as the papers that use it; the web
  platform is backward compatible, toolchains are not.

### IV. Releases from tags, without stored secrets

- Versions are dates. A release tag names the package and the version: `<package>/vYYYY.MM.DD`, and
  `<package>/vYYYY.MM.DD.N` for another release the same day (N = 2, 3, … for figpress,
  figpress-plotly and figpress-bokeh; figpress-apps' bug-fix releases start at N = 1). The PyPI
  version is the tag's (`YYYY.MM.DD[.N]`); npm, which needs three-part semver, gets `YYYYMMDD.0.N`
  (N = 0 for the day's first release). Each package's `scripts/version.py` maps a tag to its versions,
  and a release whose versions do not match its tag MUST fail.
- A pushed tag publishes only the package it names, from the shared `.github/workflows/release.yml`,
  with trusted publishing (OIDC) from the GitHub environments `pypi` and `npm` (npm only for a package
  whose `release.json` says so). A tag that names no folder of `packages/` publishes nothing. No API
  token is stored in the repository. (An npm package's first release is published by hand, because
  npm trusted publishing can be configured only for a package that exists.)
- Rationale: date versions say how current a release is at a glance; a tag that names its package
  cannot publish another; tokens in secrets leak and expire.

### V. One repository, independent packages

- Each package builds, tests, releases and installs on its own: no package requires another, or this
  repository, to be installed. Sharing code between packages is a decision of its own, made in a
  spec, not a copy that is forgotten.
- CI runs a package's checks when that package, or the shared automation, changes, and reports one
  result a pull request can require.
- A package's history, tags and backport branches live here under its name (`<package>/v…`,
  `versions/<package>/…`).
- Rationale: the packages have different cadences and users (figpress-apps backports fixes to old
  versions for papers that pin them), and one place to look is easier to keep track of.

## Repository Rules

- Squash merges only. (The pull requests that brought figpress-plotly, figpress-bokeh and figpress-apps
  in were merged with a merge commit, once each, so that their history was kept.) Agent guidance lives
  in `AGENTS.md` at the root and in each package; this constitution overrides it where they differ.
- Features go through Spec Kit: specify, plan, tasks, implement. A family-wide feature is under
  `specs/`; a package's is under `packages/<name>/specs/`, run with
  `SPECIFY_FEATURE_DIRECTORY=packages/<name>/specs/NNN-…`.

## Governance

- This constitution overrides other practices here. Specs and plans include a constitution check;
  deviations are justified in the plan's complexity tracking.
- Amendments are made by pull request with a version bump: MAJOR for removing or redefining a
  principle, MINOR for adding or materially expanding one, PATCH for wording. They apply to Part II
  as to Part I.

**Version**: 2.0.1 | **Ratified**: 2026-10-28 | **Last Amended**: 2026-12-10
(2.0.0: the family becomes one repository and the packages' constitutions are merged into Part II. Before the
merge: figpress 1.0.1, figpress-plotly 1.0.1, figpress-bokeh 1.0.0, figpress-apps 2.1.0. 2.0.1: the rule that
figpress-bokeh copies figpress-plotly's code is reworded, because the pieces both packages use now live under
`shared/`.)

# Part II. figpress-plotly

figpress-plotly makes a scientific paper's figures with Plotly so that one definition gives both
the print figure the paper publishes (PDF) and an interactive web figure, which matches it and
can do more. It is a member of the figpress family.

### I. The paper is the reference

- Every figure is one function, `build(target)`, with `target` either `"pdf"` or `"web"`. Both
  outputs come from the same base code; there is no second definition of a figure.
- The PDF is the paper's figure. The web figure MUST show the same data, marks and labels; it MAY
  add to them (Principle III) but MUST NOT disagree with them.
- Rationale: papers change during review; two definitions of a figure drift, one cannot.

### II. Print fidelity in the paper's units

- Figures are specified in points (the paper's unit) and converted to Plotly's CSS pixels by the
  library, never by hand: font sizes, line widths, dash patterns, tick lengths, margins and page
  size.
- The PDF embeds the paper's fonts and is printed at its exact page size, with no margin added.
- Mathematical labels use the paper's math fonts; a figure MUST NOT fall back to another font.
- Fidelity is tested: a figure's PDF is compared with a reference rendering (overlay and
  per-element bounding boxes), within a stated tolerance.
- Rationale: the web figure is only as trustworthy as the print figure it matches, and matching
  is only real when it is measured.

### III. The web adds, never changes

- The web target MAY add hover values, legend toggles, highlighting, zoom and controls that
  recompute what is plotted, and MAY resize to its container and follow the reader's light or
  dark theme.
- It MUST NOT drop, move or restyle the paper's content except by the reader's own action.
- Rationale: a reader comparing the website with the PDF must see the same figure.

### IV. One runtime, declared interactions

- The browser side is one small runtime shared by every figure: it loads the fonts, scales the
  print layout to its container, keeps the reader's state across redraws and wires the
  interactions a figure declares. Figures declare interactions; they do not ship their own
  scripts.
- Rationale: one tested runtime beats a script per figure.

### V. Pages that keep working

- A built web figure MUST NOT load anything from a CDN or third-party host at runtime: Plotly and
  the fonts are included at pinned versions, and a single self-contained HTML file is available.
- Rationale: as in figpress-apps, interactive figures must outlive the services that served them.

### VI. Releases from tags, without stored secrets

- Versions are dates: tags `vYYYY.MM.DD`, and `vYYYY.MM.DD.N` for another release the same day.
  The PyPI version is the tag's; npm gets `YYYYMMDD.0.N` (three-part semver), as in figpress. The
  Python package publishes to PyPI and the runtime to npm as `@nstarkman/figpress-plotly`, from `.github/workflows/release.yml`
  with trusted publishing (GitHub environments `pypi` and `npm`). No API token is stored.
- Rationale: as for the rest of the figpress family.

*Amended in 2.0.0: the tag is `figpress-plotly/vYYYY.MM.DD[.N]`, publishing is the repository's shared
`.github/workflows/release.yml` (Part I, Principle IV), and the package is `packages/figpress-plotly`.*

# Part II. figpress-bokeh

figpress-bokeh makes a scientific paper's figures with Bokeh so that one definition gives both the
print figure the paper publishes (PDF) and an interactive web figure, which matches it and can do
more. It is a member of the figpress family and follows figpress-plotly's principles, with Bokeh in
place of Plotly.

### I. The paper is the reference

- Every figure is one function, `build(target)`, with `target` either `"pdf"` or `"web"`, that
  returns plain Bokeh. Both outputs come from the same base code; there is no second definition of
  a figure.
- The PDF is the paper's figure. The web figure MUST show the same data, marks and labels; it MAY
  add to them (Principle III) but MUST NOT disagree with them.
- Rationale: papers change during review; two definitions of a figure drift, one cannot.

### II. Print fidelity in the paper's units

- Figures are specified in points (the paper's unit) and converted to Bokeh's screen units by the
  library, never by hand: font sizes, line widths, dash patterns, tick lengths, margins and page
  size.
- The PDF embeds the paper's fonts and is printed at its exact page size, with no margin added.
- Mathematical labels use the paper's math fonts; a figure MUST NOT fall back to another font.
- Fidelity is tested: a figure's PDF is compared with a reference rendering (overlay and
  per-element bounding boxes), within a stated tolerance.
- Rationale: the web figure is only as trustworthy as the print figure it matches, and matching
  is only real when it is measured.

### III. The web adds, never changes

- The web target MAY add hover values, legend toggles, highlighting, zoom and controls that
  recompute what is plotted, and MAY resize to its container and follow the reader's light or
  dark theme.
- It MUST NOT drop, move or restyle the paper's content except by the reader's own action.
- Rationale: a reader comparing the website with the PDF must see the same figure.

### IV. One runtime, declared interactions

- The browser side is one small runtime shared by every figure: it loads the fonts, scales the
  print layout to its container, keeps the reader's state across redraws and wires the
  interactions a figure declares. Figures declare interactions; they do not ship their own
  scripts (no per-figure `CustomJS`).
- Rationale: one tested runtime beats a script per figure.

### V. Pages that keep working

- A built web figure MUST NOT load anything from a CDN or third-party host at runtime: BokehJS and
  the fonts are included at pinned versions, and a single self-contained HTML file is available.
- Rationale: as in figpress-apps and figpress-plotly, interactive figures must outlive the services
  that served them.

### VI. Releases from tags, without stored secrets

- Versions are dates: tags `vYYYY.MM.DD`, and `vYYYY.MM.DD.N` for another release the same day.
  The PyPI version is the tag's. Publishing is from `.github/workflows/release.yml` with trusted
  publishing (GitHub environment `pypi`). No API token is stored. An npm package is added only
  when the web runtime is useful to install by itself, as `@nstarkman/figpress-bokeh`.
- Rationale: as for the rest of the figpress family.

*Amended in 2.0.0: the tag is `figpress-bokeh/vYYYY.MM.DD[.N]`, publishing is the repository's shared
`.github/workflows/release.yml` (Part I, Principle IV), and the package is `packages/figpress-bokeh`.*

### Rules specific to figpress-bokeh

- Code that figpress-plotly and figpress-bokeh both need and that depends on neither library (PDF
  comparison, fonts, mathematics in the paper's fonts) lives once under `shared/` and is copied into each
  package by `scripts/sync_shared.py`, which CI and the release workflow check; it is edited there, never in
  a copy. Units and the theme logic stay in each package, because they differ by design. No shared package
  is published.

*Amended in 2.0.1: this rule said the code was copied until both packages worked, with the choice of a
shared package left open; the choice is made (specs/003-shared-figure-core).*

# Part II. figpress-apps

figpress-apps (formerly figkit; a member of the figpress family) is a toolbox for building webapps
that are the interactive counterparts of scientific papers: data, plots and movies that readers can
explore, published next to the static PDF and expected to keep working for a decade or more.

### I. Web-native, no build step

- The browser library MUST be plain ES modules and CSS that run as written in current evergreen
  browsers. No bundler, transpiler, framework or package manager is required to use, build or
  view a figpress-apps webapp.
- Node.js MAY be used only to run tests (`node --test`), never to produce shipped files.
- Rationale: build toolchains are the most common way interactive pages stop being rebuildable;
  the web platform itself is backward compatible.

### II. Vendored and pinned

- A built webapp MUST NOT load anything from a CDN or other third-party host at runtime.
- figpress-apps' JS ships inside the Python package as package data. Each built site vendors it into
  `vendor/figpress-apps-X.Y.Z/` at the exact installed version, and stamps that version in
  `<meta name="figpress-apps-version">` and in every data manifest.
- A third-party JS library MAY be vendored only if it is plain ESM (or vendored once as a pinned
  ESM file), has an OSI licence kept next to it, and is loaded only by pages that use it.
- Rationale: pages must survive CDN outages, deleted versions and dead projects; journals (AAS)
  require locally included JS.

### III. One source, two outputs

- Every webapp MUST build both as a served site (GitHub Pages, local server) and as a single
  self-contained HTML file that opens from `file://`.
- To make this possible, figpress-apps modules and app modules MUST import other modules only
  through bare `figpress-apps/…` (or app-prefixed) specifiers resolved by an import map. Relative
  imports (`./`, `../`) between modules and `import.meta.url` are forbidden; `figpress-apps build`
  MUST reject them.
- Modules MUST NOT touch the DOM at top level; work happens inside functions.
- Rationale: inlined modules have no base URL, and the same inlining feeds the notebook wrapper.

### IV. Open data contract

- Data passes from Python to the browser as `data/<dataset>/manifest.json` plus one `.npy` file per
  array (and JSON for metadata). Later kinds (Parquet via hyparquet, Zarr via zarrita, media) MAY
  be added to the manifest without changing existing kinds.
- Arrays MUST be little-endian, C-order, of dtype float32/64, int8–32, uint8–32 or bool. int64,
  object and string arrays MUST be rejected with a clear error.
- figpress-apps MUST NOT narrow dtypes silently (e.g. float64 → float32); narrowing happens only on
  explicit request, after a precision check.
- Published data MUST be loadable by readers with `numpy.load` and no figpress-apps installed.
- Rationale: the data behind a figure is part of the scholarly record, and `.npy` is a stable,
  self-describing format.

### V. Notebook parity

- Components MUST talk only through a model with the anywidget API (`get`, `set`,
  `on("change:key")`, `off`, `save_changes`). figpress-apps' standalone model and anywidget's
  model are interchangeable.
- A component exports `mount(el, model, opts) → dispose`. A webapp's app module is itself an
  anywidget module (`render({ model, el, signal })`) that composes components, so the same app
  runs on the web and in Jupyter/marimo.
- Model values are replaced, never mutated in place. Per-interaction derived data stays in app
  callbacks, not in synced model state. Notebooks call `save_changes` at the end of an
  interaction, not per pointer move.
- Rationale: the same code serves exploration during research and publication.

### VI. Small, generic, earned

- figpress-apps contains only generic pieces. Science-specific logic (a paper's classification,
  frames, physics) lives in that paper's app, in a DOM-free `science.js`.
- Code enters figpress-apps only when a real webapp needs it (YAGNI). A helper becomes a component
  only once it is used by an app; speculative options, kinds and abstractions are not added.
- Rationale: a small library stays understandable to a scientist and to the agents extending it.

### VII. Verified against Python

- Every pure module (model, npy, data, geometry, numerical kernels) MUST have `node --test` tests;
  the Python package MUST have pytest tests, including an export → load round trip.
- Every example webapp MUST include an acceptance test that its JS reproduces numbers computed by
  the paper's Python (for the globe example: 48.0 / 16.2 / 87.6 / 87.2 % non-concave).
- Each example MUST have one browser smoke test of both built outputs.
- Rationale: an interactive figure that disagrees with the paper is worse than none.

### figpress-apps: technology constraints

- Python package `figpress-apps` (import `figpress_apps`), published to PyPI from release tags of
  `nstarman/figpress-apps` with trusted publishing; Python ≥ 3.11;
  runtime dependency on numpy only, plus anywidget as an optional extra.
- Browser targets: the last two major versions of Chrome, Firefox and Safari.
- Licence: MIT. Vendored third-party code keeps its own licence file.
- Agent guidance lives in `AGENTS.md` (with `CLAUDE.md` pointing to it); the skills that teach
  agents to use and upgrade figpress-apps live in `skills/` and are versioned with the code.

*Amended in 2.0.0: the package is `packages/figpress-apps` of `nstarman/figpress`, published to PyPI from its release tags `figpress-apps/vYYYY.MM.DD[.N]` with trusted publishing.*

### figpress-apps: releases and upgrades

- Versions are dates: a release is tagged `vYYYY.MM.DD` (Python version `YYYY.MM.DD`); a bug-fix
  release of it is `vYYYY.MM.DD.N` (N = 1, 2, …). The version number does not signal breaking
  changes; migration notes do. Tags `v0.1.0` and `v0.2.0` predate this and stay as they are.
- Every bug fix MUST be backported as far as it applies: to every released version that has the
  bug, each on its `versions/<tag>.x` branch (created from the release tag when first needed) and
  released as that version's next `.N`. Bug-fix releases MUST NOT contain breaking changes or new
  features.
- Every release MUST have a `CHANGELOG.md` section. Every breaking change MUST have a migration
  note giving what changed, how to find affected code (e.g. a grep pattern) and the exact edit.
  A release with an undocumented break MUST NOT be tagged.
- A change to the public API MUST update the `figpress-apps` and `figpress-apps-upgrade` skills in
  the same pull request.
- The example gallery is deployed to figpress-apps' GitHub Pages from each release; a broken example
  blocks the release.

*Amended in 2.0.0: a release is tagged `figpress-apps/vYYYY.MM.DD` (bug-fix `figpress-apps/vYYYY.MM.DD.N`), a backport branch is `versions/figpress-apps/<tag>.x`, and the example gallery is deployed to the repository's GitHub Pages at `/figpress/apps/` after a release (Part I, Principle III). Releases before 2026-12 are tagged `vYYYY.MM.DD` in the archived `nstarman/figpress-apps`.*

### figpress-apps: review

- Reviews MUST check new code against Principles I–VII of this part, especially the import and data rules,
  which `figpress-apps build` and CI enforce mechanically where possible.
