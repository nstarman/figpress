# Contract: `scripts/sync_shared.py`

```text
python3 scripts/sync_shared.py            write every copy named in shared/manifest.json
python3 scripts/sync_shared.py --check    write nothing; exit 1 and name each file that differs
```

- Exit 0: copies are current (or were written). Exit 1: `--check` found drift, one line per file:
  `drift: packages/figpress-bokeh/src/figpress_bokeh/_mathtext.py differs from shared/mathtext.py`.
  Exit 2: a manifest rule is broken (missing source, path outside its package, duplicate target),
  message on stderr.
- Standard library only; reads the manifest next to `shared/`; deterministic (same bytes every run).
- Each copy begins `# Generated from shared/<source> by scripts/sync_shared.py; edit the source, not this file.`
  followed by the source unchanged.

# Contract: path selection (`scripts/changed.py`)

A changed path under `shared/` selects every package named in `shared/manifest.json`'s `copies`; it
does not select the site, figpress, or figpress-apps. Other rules are unchanged.

# Contract: users see no change

Import names (`figpress_plotly`, `figpress_bokeh` and their public modules and functions), command-line
names, install commands, published names, and every example's output are as in the previous release.
New underscore modules are private.
