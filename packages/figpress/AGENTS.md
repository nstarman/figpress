# AGENTS.md

figpress is the home of the figpress family (packages for the figures of scientific papers, in
print and on the web): its website and the small `figpress` package on PyPI and npm. Read
the root `.specify/memory/constitution.md` first (Part I, the family's rules); it overrides this file.

## Layout

```
family.json                 the family's members: the one list; the website and both packages read it
scripts/version.py          tag → PyPI and npm versions; check / set
src/figpress/               the PyPI package (`figpress`, `python -m figpress`)
bin/figpress.js             the npm package's CLI
tests/                      python3 -m unittest discover -s tests; node --test "tests/*.test.mjs"
release.json                what the release workflow needs: {"npm": true, "test": "<command>"}
```

This folder is `packages/figpress/` of the figpress monorepo: the root `AGENTS.md` describes the
whole repository, the website builder is `../../site/`, and the checks that a package folder and
this list agree are `../../scripts/check_family.py`.

## Adding a member

Add an entry to `family.json` (name, purpose, repository, docs, indexes, released) and open a pull
request. Set `released` to true once the member's first release is on its indexes. A package folder
in `packages/` that is not listed, or a name that differs from its folder, fails CI
(`../../scripts/check_family.py`). This package, the list's home, is not itself a member.

## Releasing

Versions are dates. A tag `figpress/vYYYY.MM.DD` (or `figpress/vYYYY.MM.DD.N`, N = 2, 3, … for another
release the same day) publishes PyPI `YYYY.MM.DD[.N]` and npm `YYYYMMDD.0.N` (N = 0 for the day's
first). `main` takes pull requests only, so a release is a version-bump pull request, then the tag:

```bash
cd packages/figpress && python3 scripts/version.py set v2026.12.15    # writes src/figpress/__init__.py and package.json
# add a "## 2026.12.15" section to CHANGELOG.md; open a pull request; squash-merge it; then:
git switch main && git pull && git tag figpress/v2026.12.15 && git push origin figpress/v2026.12.15
```

`release.yml` (shared by every package: see the root `AGENTS.md`) checks the versions against the tag,
runs this package's tests, builds, and publishes with trusted publishing from the `pypi` and `npm`
environments; a version already on an index is skipped. No token is stored. A dry run (tests and
build, nothing published): `gh workflow run release.yml -f package=figpress`.
