# figpress

Packages for the figures of scientific papers: figures that go to press as print figures and to the
web as interactive ones.

The family's website, **<https://nstarkman.space/figpress/>**, lists every member with what it is
for and how to install it. Run `pipx run figpress` (or `npx @nstarkman/figpress`) for the same list.

This repository holds the family's packages under [`packages/`](packages/), the website
([`site/`](site/)) and the rules they share. Each package builds, tests and releases on its own; see
[AGENTS.md](AGENTS.md). The family is being folded into this repository one package at a time
([`specs/002-monorepo`](specs/002-monorepo/spec.md)); all four are here now.

| Package | Here | On the website |
|---|---|---|
| [`figpress`](packages/figpress/) | the family's home package: lists the members | PyPI, npm |
| [`figpress-plotly`](packages/figpress-plotly/) | a paper's figures in Plotly | PyPI, npm |
| [`figpress-bokeh`](packages/figpress-bokeh/) | a paper's figures in Bokeh | PyPI |
| [`figpress-apps`](packages/figpress-apps/) | interactive webapps that are the counterparts of a paper's figures; its gallery is at <https://nstarkman.space/figpress/apps/> | PyPI |

## Licence

MIT.
