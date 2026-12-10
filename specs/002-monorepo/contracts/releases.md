# Contract: tags, releases and trusted publishers

## Tags and branches

| Thing | Name | Example |
|---|---|---|
| Release tag | `<package>/vYYYY.MM.DD` | `figpress-bokeh/v2026.12.15` |
| Same-day follow-up | `<package>/vYYYY.MM.DD.N`, N = 2, 3, … (figpress-apps' bug-fix releases, which backports use, start at N = 1) | `figpress-apps/v2026.12.15.2`, `figpress-apps/v2026.11.01.1` |
| Backport branch | `versions/<package>/<tag>.x` where `<tag>` is `vYYYY.MM.DD` or `v0.1` | `versions/figpress-apps/v2026.11.01.x` |
| Imported old tag | the old tag under the prefix | `v2026.11.01` becomes `figpress-apps/v2026.11.01` |

`<package>` is the name of a folder in `packages/`. Versions on the indexes are unchanged:
PyPI `YYYY.MM.DD[.N]` (PyPI shows it with leading zeros dropped), npm `YYYYMMDD.0.N`.

`scripts/tag.py` accepts N from 1; each package's own `scripts/version.py` enforces where its numbering starts (2 for a second release on the same day in figpress, figpress-plotly and figpress-bokeh; 1 for figpress-apps).

A tag that matches `*/v*` but whose prefix is not a package folder does nothing and says so in the
run. A tag without a prefix (`v2026.12.01`) matches nothing: the old bare tags stay as history.

## What a release does

```text
tag figpress-bokeh/v2026.12.15
  └─ resolve   package=figpress-bokeh  version=2026.12.15   (fails: no such folder)
  └─ check     packages/figpress-bokeh/scripts/version.py check v2026.12.15   (fails: mismatch)
  └─ build     that package's tests, then its build (uv build; npm pack if it has an npm index)
  └─ pypi      environment pypi, trusted publishing, skip-existing
  └─ npm       environment npm, only if the package is on npm; skipped if the version is there
```

Nothing is published before `check` and `build` pass. No other package is built.

`scripts/version.py` is in every package (figpress-apps gains one); it maps a tag to the PyPI and
npm versions and checks the files. `packages/<name>/release.json` says what the workflow needs:
`{"npm": true|false, "node": "24"}`.

## Trusted publishers to register (the maintainer's; steps in the plan's tasks)

| Index | Project | Repository | Workflow | Environment | Status today |
|---|---|---|---|---|---|
| PyPI | `figpress` | `nstarman/figpress` | `release.yml` | `pypi` | registered; unchanged |
| npm | `@nstarkman/figpress` | `nstarman/figpress` | `release.yml` | `npm` | registered 2026-12-09; unchanged |
| PyPI | `figpress-plotly` | `nstarman/figpress` | `release.yml` | `pypi` | to add (keep the old entry) |
| npm | `@nstarkman/figpress-plotly` | `nstarman/figpress` | `release.yml` | `npm` | to add; allow `npm publish`; the old entry may not exist |
| PyPI | `figpress-bokeh` | `nstarman/figpress` | `release.yml` | `pypi` | to add |
| PyPI | `figpress-apps` | `nstarman/figpress` | `release.yml` | `pypi` | to add |

An npm trusted publisher is "pending validation" until its first publish; each is validated by the
package's first monorepo release.

## GitHub environments and secrets

`nstarman/figpress` already has `github-pages`, `pypi` and `npm`. The Cloudflare preview needs the
repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, which the maintainer sets
again (a secret's value cannot be copied; the old repository's are not readable).
