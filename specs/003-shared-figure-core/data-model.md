# Data model: shared pieces

## Manifest (`shared/manifest.json`)

```json
{
  "shared": [
    {"source": "shared/fonts_core.py",   "copies": {"figpress-plotly": "src/figpress_plotly/_fonts_core.py",
                                                      "figpress-bokeh":  "src/figpress_bokeh/_fonts_core.py"}},
    {"source": "shared/mathtext.py",     "copies": {"figpress-plotly": "src/figpress_plotly/_mathtext.py",
                                                      "figpress-bokeh":  "src/figpress_bokeh/_mathtext.py"}},
    {"source": "shared/compare_core.py", "copies": {"figpress-plotly": "src/figpress_plotly/_compare_core.py",
                                                      "figpress-bokeh":  "src/figpress_bokeh/_compare_core.py"}},
    {"source": "shared/tests/test_mathtext.py", "copies": {"figpress-plotly": "tests/test_shared_mathtext.py",
                                                            "figpress-bokeh":  "tests/test_shared_mathtext.py"}}
  ]
}
```

- **Shared piece**: one `source`; its `copies` map a package folder name to a path inside
  `packages/<name>/`.
- **Dependants** of the feature: the union of the keys of `copies`; `changed.py` selects them for a
  path under `shared/`.
- **Copy**: the source's bytes preceded by a generated header (one line, naming the source). Drift =
  a copy whose bytes differ from header + source.

Rules: every `source` exists; every copy path is inside its package folder; no two entries write the
same path; a package named in `copies` exists under `packages/`.
