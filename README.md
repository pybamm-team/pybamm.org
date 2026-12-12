# pybamm.org

[![Netlify](https://api.netlify.com/api/v1/badges/c4c60d47-1de1-4d0a-8a25-726d3cf100c8/deploy-status)](https://app.netlify.com/sites/pybamm-developer-preview/deploys)
[![Links](https://github.com/pybamm-team/pybamm.org/actions/workflows/links.yml/badge.svg)](https://github.com/pybamm-team/pybamm.org/actions/workflows/links.yml)
[![pre-commit.ci](https://results.pre-commit.ci/badge/github/pybamm-team/pybamm.org/main.svg)](https://results.pre-commit.ci/latest/github/pybamm-team/pybamm.org/main)

Source code for [pybamm.org](https://pybamm.org), released under the
BSD-3-Clause License.


## Steps to contribute

1. Fork this repository
2. Install the extended version of Hugo from [https://gohugo.io/installation/](https://gohugo.io/installation/)
   and [`dart-sass`](https://sass-lang.com/dart-sass/) and add them to your `PATH`
3. Clone your forked repository and add the theme repository as a submodule,
   from [https://github.com/scientific-python/scientific-python-hugo-theme](https://github.com/scientific-python/scientific-python-hugo-theme). You
   may update the submodule and pull the latest changes with

```bash
git submodule update --init --recursive
```

or clone directly with

```bash
git clone --recurse-submodules https://github.com/pybamm-team/pybamm.org.git
```

4. Create pages and run the server locally with

```bash
nox
```

or alternatively

```bash
nox -s html
nox -s serve
```

In development mode, run the server with

```bash
nox -s html
nox -s serve-dev
```

You may use `nox -s clean` to clean up build artefacts.

5. Before committing your changes, install [`prek`](https://github.com/j178/prek),
   update the hooks, and run with

```bash
pip install prek
prek install
```

to ensure that there are no style errors before committing your changes. The
current hooks provide support for checking spelling errors and typos, Markdown
style, and common file-based issues.

Rather than just the files changed due to a commit, you may run the hooks on
all files using the `prek -a`/`prek --all-files` command.

You may use a shorthand `nox -s lint` to do the same, though you'll need to
install `prek` manually separately.

6. To generate the teams page, run

```bash
nox -s teams
```

It is recommended to verify the changes to the teams page before committing. The teams page is generated from the files in `static/teams/` and the script `scripts/get_teams_info.py` and the output is displayed in `content/teams.md`.

> [!CAUTION]
> The `nox -s teams` command will overwrite the files in the `static/teams/` directory.

Alternatively, the teams page can be generated via a pull request by manually triggering the `teams.yml` workflow.

7. To add a news item, create a new `.md` file in `content/news/YYYY/MM/DD/` with the
   following YAML frontmatter

```markdown
---
title: "Title of the news item"
date: YYYY-MM-DD
summary: "Summary of the news item"
---
```

News items appear at `/news/`. The homepage release link uses the latest PyBaMM version on PyPI, fetched at build time. If the version is unavailable, visitors can still open the release notes. The daily rebuild workflow uses the Netlify build hook in the `NETLIFY_BUILD_HOOK` repository secret.

## Homepage discharge example

Hugo bundles `assets/discharge/plot.js` and the prebuilt `spm.wasm` only on the
homepage. Regular builds need no Python packages or compiler for the example.
The browser evaluates a PyBaMM single particle model for a 5 Ah Chen2020 cell
at 25 °C. It accepts a constant positive discharge rate and stops at 2.5 V.
Compare rates runs the same model twice and plots both terminal voltages on a
shared time axis. The CSV includes a C-rate column in this mode and each
discharge ends at its own cut-off. The Code view reproduces the selected
experiment in Python. All simulation data stays in the browser.

To check the shipped binary against PyBaMM, install Node and run
`uv run scripts/build_spm.py --check`. To regenerate it, put a WebAssembly-capable
Clang and `wasm-ld` on your PATH and run `uv run scripts/build_spm.py`. The
script exports the discretised equations via CasADi, compiles them and tests
all five rates before replacing the binary. It compares both voltage traces
with IDAKLU at every whole second to within 0.1 mV and the time to cut-off
to within one second.

The one-second matrix exponential is specific to linear, constant-coefficient
diffusion at constant current. Revisit it before changing the model or parameter
set. Keep the model version and assumptions in `content/learn.md`, the worked
example in `content/battery-modelling.md`, the Python snippets in
`layouts/partials/discharge.html` and the validation rates in sync.

The site uses the Latin variable weight file from `@fontsource-variable/inter`
5.3.2. Its SIL Open Font License is in `static/fonts/Inter-LICENSE.txt`.

## Deployment

The website is built using the [Hugo](https://gohugo.io) static site generator
and is hosted on [Netlify](https://pybamm-developer-preview.netlify.app/).

## Style guidelines (shortcodes, content, etc.)

Some shortcodes for adding general-purpose buttons and links are available in `layouts/shortcodes/` and can be used as follows:

```markdown
{{< name-of-shortcode shortcode-parameters >}}
```

2. There are also special shortcodes: `external-pybamm-changelog-content` and `external-content-simple` to avoid truncated data from the GitHub API v.s. what is served by the raw GitHub CDN URLs. They are used only for the Code of Conduct and the CHANGELOG pages, respectively. We use [the GitHack CDN](https://raw.githack.com/) to serve the contents for these pages. The content is stored in the main PyBaMM repository on GitHub and is automatically updated when the file in the repository is changed. The title MUST be present in the frontmatter, since Hugo has to use it at build time, not runtime.

3. To change how things look, edit `assets/css/overrides.css` or add any additional CSS file to the `assets/css/` directory. These files are loaded after the theme-specific CSS files, so they can be used to override any styles set by the theme.

For more information, please refer to the [Hugo documentation](https://gohugo.io/documentation/) and the [Scientific Python Hugo theme guides](https://theme.scientific-python.org/shortcodes/).

## Analytics

The website uses a privacy-friendly analytics service called [Plausible](https://plausible.io/). The analytics data is available for authorised users at [https://plausible.io/pybamm.org](https://plausible.io/pybamm.org).
