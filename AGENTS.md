# AGENTS.md

figpress is the home of the figpress family: packages for the figures of scientific papers, in print
and on the web. This repository holds the family's packages, its website and the rules they share.
Read `.specify/memory/constitution.md` first; it overrides this file.

> The family is being folded into this repository one package at a time
> ([`specs/002-monorepo`](specs/002-monorepo/spec.md)). Until a package is imported its code is in its
> own repository; `packages/` lists what is here (all four now). An imported package keeps its
> history: `git log -- packages/<name>`; the old repositories are archived once every package has
> released from here.

## Layout

```
packages/<name>/        one package: its own pyproject.toml / package.json, src/, tests/, CHANGELOG.md,
                        AGENTS.md, scripts/version.py, release.json (and specs/ once imported)
  figpress/               the family's home package on PyPI and npm: lists the members; holds family.json
site/                   the family website's builder and style (family.json → _site/, GitHub Pages)
scripts/                tag.py, changed.py, check_family.py, check_links.py, check_inventory.py (CI and release helpers)
tests/                  tests of the site and those scripts: python3 -m unittest discover -s tests
.github/workflows/      ci.yml (one result, `ci`), release.yml (one workflow, every package), pages.yml
                        (the website and the figpress-apps gallery, built by site/build_pages.py)
.specify/  specs/       one Spec Kit (v1.1.3); family-wide features live in specs/
```

## Working on one package

Each package builds, tests and installs on its own (no package needs another). Run its checks from
its folder, with that package's own tooling (see its `AGENTS.md`):

```bash
cd packages/figpress && python3 -m unittest discover -s tests && node --test "tests/*.test.mjs"
cd packages/figpress-bokeh && uv run pytest && node --test "tests/*.test.mjs"     # plotly: the same
cd packages/figpress-apps && uv run pytest && uv run python tests/make_fixtures.py && node --test js-tests/*.test.js
```

CI runs a package's jobs only when its folder (or `scripts/`, `.github/`) changes
(`scripts/changed.py`), plus the repository checks every time; `ci` is the single result.

## Shared code

`shared/` holds the code that figpress-plotly and figpress-bokeh both use: the fonts (`fonts_core.py`),
the maths parser (`mathtext.py`) and the PDF comparison (`compare_core.py`), with their tests under
`shared/tests/`. Each package still ships its own copy, so neither needs the other to install or run.

- `shared/manifest.json` lists each source and where it is copied in each package.
- `python3 scripts/sync_shared.py` writes the copies; `--check` fails if one differs from its source.
  Each copy starts with a line naming its source.
- Edit the source under `shared/`, run the script, and commit the source and the copies together. Never
  edit a copy: CI and the release workflow fail on drift.
- To share another piece, move it to `shared/`, add its entry (and its test) to the manifest, run the
  script, and replace each package's code with a short module that imports the copy.
- A change under `shared/` runs both packages' CI jobs and no others. To release it, bump and tag each
  package that holds a copy.

## Releasing a package

A release tag names the package and the version: `<package>/vYYYY.MM.DD[.N]` (N = 2, 3, … for
another release the same day; figpress-apps' bug-fix releases are N = 1, 2, …), for example `figpress/v2026.12.15`. The tag publishes only that
package, to PyPI and (if `release.json` says `"npm": true`) npm, with trusted publishing and no
stored token. `release.yml` resolves the package from the tag (`scripts/tag.py`), checks the tag
against the package's version, runs its tests (`release.json`'s `test`), builds, then publishes; a tag
that names no folder of `packages/` publishes nothing. A dry run, which publishes nothing:
`gh workflow run release.yml -f package=<name>`.

`main` takes pull requests only (squash merges). A release is a pull request that bumps the version
and the changelog, then the tag on the merged commit. The details per package are in its `AGENTS.md`.

## Adding a package

Add `packages/<name>/` with its project metadata and `release.json`, and an entry in
`packages/figpress/family.json`; CI fails if the folder and the list disagree
(`scripts/check_family.py`).

## Specs and the constitution

Features go through Spec Kit: specify, plan, tasks, implement. Family-wide features are in `specs/`;
a package's own specs are in `packages/<name>/specs/` with their numbers unchanged (run them with
`SPECIFY_FEATURE_DIRECTORY=packages/<name>/specs/NNN-…`). The constitution
(`.specify/memory/constitution.md`) has the family's rules in Part I and each package's principles in
Part II; read Part I and the part of the package you are changing before a spec or a plan.
`scripts/check_constitution.py` shows that the merge of the four constitutions lost no principle.
