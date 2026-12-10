# Quickstart: checking the move

Run after each stage; the full list runs after stage 4. Prerequisites: `git`, `gh` (signed in),
`uv`, Node ≥ 20, Chrome or Chromium for the Python packages' print tests.

## One clone has everything (US1)

```bash
git clone https://github.com/nstarman/figpress && cd figpress
ls packages                                   # figpress figpress-apps figpress-bokeh figpress-plotly
git log --oneline -- packages/figpress-bokeh | wc -l      # the old repository's commit count, plus the move
git tag | grep '/v'                           # figpress-apps/v2026.11.01 … and the others, prefixed
for p in figpress figpress-plotly figpress-bokeh figpress-apps; do
  uv --directory packages/$p run --group dev pytest -q || exit 1        # figpress: python3 -m unittest
done
node --test "packages/figpress-bokeh/tests/*.test.mjs"
```

Expected: the same tests pass as in `specs/002-monorepo/baseline.md`.

## Path-aware CI (US1, SC-004)

Open a pull request that edits one line of `packages/figpress-bokeh/README.md`: the Actions run shows
figpress-bokeh's jobs and the aggregate `ci`, and no figpress-apps job. Edit a line in two packages:
both run. Edit only `AGENTS.md` at the root: the aggregate reports success with no package job.

## A release publishes one package (US2, SC-002)

```bash
python3 scripts/tag.py figpress-bokeh/v2026.12.15      # parses; prints package and version; no push
gh workflow run release.yml -f package=figpress-bokeh -f ref=main -f publish=false   # a dry run
```

The dry run resolves, checks and builds only that package and publishes nothing. A real release is a
version-bump pull request, then `git tag figpress-bokeh/v… && git push origin figpress-bokeh/v…`.
Check `pip index versions figpress-bokeh`, and that the package page links the monorepo.

## Everything published still works (US3, SC-003)

```bash
python3 scripts/check_inventory.py            # contracts/compatibility.md against the live addresses
curl -sIL https://nstarkman.space/figpress-apps/globe/ | grep -iE "^(HTTP|location)"
```

Expected: every row passes; the old gallery path answers 200 with a page that redirects (a meta refresh and
a script, so `curl` stops there) to `https://nstarkman.space/figpress/apps/globe/`. In a browser, open the paper's link and the globe loads and responds.

## One list, one constitution (US4, US5)

```bash
python3 scripts/check_family.py                 # family.json matches packages/*
python3 -m unittest tests.test_family          # the same check as a test
python3 scripts/check_links.py                 # relative links in every specs/ folder resolve
```

Add a folder `packages/figpress-demo/` with a `pyproject.toml` and no list entry: the first
check fails and names it ("packages/figpress-demo is not in family.json"). Delete the folder again.
