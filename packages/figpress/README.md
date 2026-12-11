# figpress

Packages for the figures of scientific papers: figures that go to press as print figures and to
the web as interactive ones.

The family's website, **<https://nstarkman.space/figpress/>**, lists every member with what it is
for and how to install it. The members today:

- **[figpress-plotly](https://github.com/nstarman/figpress/tree/main/packages/figpress-plotly)**: a paper's figures in Plotly.
  One definition gives the print figure the paper publishes and a matching interactive web figure
  that can do more.
- **[figpress-bokeh](https://github.com/nstarman/figpress/tree/main/packages/figpress-bokeh)**: a paper's figures in Bokeh,
  with the same one-definition approach, and several panels placed exactly on one page.
- **[figpress-apps](https://github.com/nstarman/figpress/tree/main/packages/figpress-apps)**: interactive apps that are the
  counterparts of a paper's figures, built from the paper's own data and published next to the
  PDF. Formerly figkit.

This repository hosts the website and the small `figpress` package, on
[PyPI](https://pypi.org/project/figpress/) as `figpress` and on
[npm](https://www.npmjs.com/package/@nstarkman/figpress) as `@nstarkman/figpress`, which prints the
same list:

```bash
pipx run figpress        # or: uvx figpress
npx @nstarkman/figpress
```

## Developing

This is `packages/figpress/` of the [figpress repository](https://github.com/nstarman/figpress), which
holds the family's packages. From this folder:

```bash
python3 -m unittest discover -s tests     # CLI, versions
node --test "tests/*.test.mjs"            # npm CLI
```

From the repository root, `python3 site/build_site.py` builds the website (`_site/index.html`).

The members are listed once, in [`family.json`](family.json); the website and both packages read
it. Releases are dated: see [AGENTS.md](AGENTS.md).

## Licence

MIT.
