# Contract: the compatibility inventory

Everything below works before the move and MUST work after it (FR-007 to FR-010, SC-003). Each row
says what to check and what a pass looks like. The final step of the plan runs this list.

## Published packages

| Check | Pass |
|---|---|
| `pip install figpress-apps==<each version on PyPI>` (clean venv, `--no-deps` is enough) | installs; `figpress_apps.__version__` equals the pin |
| `pip install figpress-plotly==<each>`, `figpress-bokeh==2026.11.24`, `figpress==<each>` | same |
| `npm install @nstarkman/figpress@<each>`, `@nstarkman/figpress-plotly@<each>` | installs; `npm view` lists the version |
| `pipx run figpress`, `npx @nstarkman/figpress` | prints the member list |
| A release made after the move, for each package | appears on the index; the package page's repository link is the monorepo |

## Addresses

| Address | Pass |
|---|---|
| `https://nstarkman.space/figpress/` | the family website, same content |
| `https://nstarkman.space/figpress-apps/` | redirects to `https://nstarkman.space/figpress/apps/` (the gallery index) |
| `https://nstarkman.space/figpress-apps/globe/` and `…/globe.html` (the example the paper links to) | redirect to the same paths under `/figpress/apps/` and the example loads and runs |
| `https://nstarkman.space/figpress-apps/<any other path>` | redirects to the same path under `/figpress/apps/`, or to the gallery index if it no longer exists |
| `https://nstarman.github.io/figpress-apps/` | same as the line above (it is the same site under another host name) |
| `https://github.com/nstarman/figpress-plotly`, `…/figpress-bokeh`, `…/figpress-apps` | open; the README says the package moved and links to `packages/<name>` in `nstarman/figpress`; the repository is archived |
| `https://github.com/nstarman/figpress-apps/releases/tag/v<each>` and the same for the other repositories' tags | open and show their notes |
| `https://github.com/nstarman/figpress-apps/tree/v2026.11.01/skills/figpress-apps` and `…/figpress-apps-upgrade` | open (the website's skill list links them) |

## Pins

| Pin | Pass |
|---|---|
| `nstarman/skills` `.claude-plugin/marketplace.json`: `nstarman/figpress-apps`, path `skills/<name>`, ref `v2026.11.01` (two entries) | the plugin installs from the archived repository |
| `nstarman/skills` `registry/figpress-apps-upgrade.json`: same repo, path and ref | resolves |
| `nstarman.github.io` `config/skills.json`: `href` and `from` of the two figpress-apps skills | the links open |
| syw-site: README link to `nstarman/figpress-apps`; CI comment naming figpress-apps' `tests.yml` | the link opens (a comment is not a link, and is updated with the next syw-site change) |
| A paper pinning `figpress-apps==<old>` that needs a fix | a release `<old>.N` can be made from `versions/figpress-apps/<old>.x` and installs |

## After the first monorepo release of figpress-apps

The marketplace entries, `registry/*.json`, `skills.json` and syw-site's links are changed (one pull
request each, in `nstarman/skills`, `nstarman.github.io` and `nstarman/syw-site`) to:
repository `nstarman/figpress`, path `packages/figpress-apps/skills/<name>`, ref
`figpress-apps/v<new>`. The old rows keep their meaning for anyone who pinned them.
