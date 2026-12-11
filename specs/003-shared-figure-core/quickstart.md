# Quickstart: checking the sharing

Run from the repository root after implementing.

```bash
python3 scripts/sync_shared.py --check             # exit 0, no output
python3 -m unittest tests.test_sync_shared          # the script and the manifest
```

## One fix reaches both (US1, SC-001)

Edit `shared/mathtext.py` (for example the `MEDIUM` constant) and its test in `shared/tests/`;
`python3 scripts/sync_shared.py` rewrites both copies; run each package's tests
(`uv --directory packages/figpress-plotly run pytest -q`, the same for bokeh): the shared test runs in both.

## Drift is caught (SC-002)

Append a space to `packages/figpress-bokeh/src/figpress_bokeh/_mathtext.py`:
`python3 scripts/sync_shared.py --check` exits 1 and names that file. Run `sync_shared.py` to repair.

## Nothing changed for users (US2, SC-003, SC-004)

Build each package's examples from the released wheel and from this branch, then compare the pairs:

```bash
# released: uvx --python 3.12 --with matplotlib --from figpress-plotly==<previous> figpress-plotly build figure.py:bands --out before/ --target pdf
# branch:   uv --directory packages/figpress-plotly run --with matplotlib figpress-plotly build figure.py:bands --out after/ --target pdf
uv --directory packages/figpress-plotly run figpress-plotly compare after/bands.pdf before/bands.pdf --tol 0.01   # all within 0.01 pt
uv build --wheel --directory packages/figpress-bokeh && uv venv --python 3.12 /tmp/v && uv pip install --python /tmp/v/bin/python packages/figpress-bokeh/dist/*.whl && /tmp/v/bin/python -c "import figpress_bokeh"
```

(`build` runs from an example's folder, `packages/<package>/examples/<name>/`.)

## CI and releases (US3, SC-005, SC-006)

`python3 scripts/changed.py origin/main HEAD` on a branch that edits only `shared/mathtext.py` prints
`packages=["figpress-bokeh","figpress-plotly"]`; on one that edits only a figpress-bokeh file, only that
package. `gh workflow run release.yml --ref <branch> -f package=figpress-bokeh` (a hand run publishes nothing) passes
its drift check and builds.
