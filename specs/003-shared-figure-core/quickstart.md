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

```bash
# previous release vs this branch, every example, both packages
uvx --from figpress-plotly==<previous> figpress-plotly example -o /tmp/before.pdf   # see each package's README for the example command
uv --directory packages/figpress-plotly run figpress-plotly example -o /tmp/after.pdf
uv --directory packages/figpress-plotly run figpress-plotly compare /tmp/after.pdf /tmp/before.pdf   # nothing moved
uv build --directory packages/figpress-bokeh && python3 -m venv /tmp/v && /tmp/v/bin/pip install packages/figpress-bokeh/dist/*.whl && /tmp/v/bin/python -c "import figpress_bokeh"
```

## CI and releases (US3, SC-005, SC-006)

`python3 scripts/changed.py origin/main HEAD` on a branch that edits only `shared/mathtext.py` prints
`packages=["figpress-bokeh","figpress-plotly"]`; on one that edits only a figpress-bokeh file, only that
package. `gh workflow run release.yml -f package=figpress-bokeh -f ref=<branch> -f publish=false` passes
its drift check and builds.
