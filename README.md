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

To update the [Teams page](content/teams.md), edit `teams/MAINTAINERS` and
`teams/EMERITUS-MAINTAINERS` for active and emeritus membership. List active
maintainers’ public affiliations in `teams/affiliations.toml`, keyed by GitHub
login. Omit an entry if the affiliation is unknown.

`scripts/generate_teams.py` uses `GITHUB_TOKEN` or an authenticated GitHub CLI
to refresh names and avatars. Review the generated changes in `static/teams/`
and commit them with the roster changes.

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

News items appear on the News page. The homepage links to the latest PyBaMM release on PyPI. If the lookup fails, it still links to the release notes. The daily rebuild workflow uses the Netlify build hook in the `NETLIFY_BUILD_HOOK` repository secret.

## Homepage and browser model

The homepage uses `layouts/index.html` and the introduction and notebook entries in
`content/_index.md`. Edit the calls to action in `params.hero.buttons` in
`config.yaml`. The three small plots are schematic notebook illustrations.
The particle diagrams and voltage trace use live simulation results.

Keep the documentation, installation and example links in `params.docs` in
`config.yaml`. The navigation and Markdown pages share these stable URLs.
For example, use `[documentation]({{% param "docs.home" %}})` in a page.

Hugo fingerprints and serves the prebuilt module in `assets/workbench/spm.wasm`.
Normal site builds need no model compiler. If the module cannot load, the
homepage shows a runnable Python experiment. The interactive view uses an
isothermal single particle model with Chen2020 parameters and one-second
constant-current steps. The contrast checkbox affects only the particle rendering.

To change the model, edit `scripts/build_workbench.py`. Regenerate the module
with Clang (wasm32 target) and wasm-ld on your PATH, then check it using Node.js
and PyBaMM. Run both commands from the repository root with uv installed.

```sh
uv run scripts/build_workbench.py
uv run scripts/check_workbench.py
```

The second command can run independently. It compares the shipped module's
CSV data with the Python snippets generated for the three presets, a custom
load, full discharge current and rest. At a change of current, the CSV
samples the new step. The check evaluates the Python solution just after
the boundary to use the same convention. It also checks that the Python
example shown when the module cannot load, in `layouts/partials/workbench.html`,
matches the code generated for the discharge and rest preset.

## Battery modelling guide

The [guide](content/battery-modelling.md) uses the homepage's browser model
and particle display. Its opening table and voltage curves are available
without JavaScript. To regenerate the four charts in `assets/figures/` and
check the values quoted in the guide, run this from the repository root.

```sh
uv run scripts/battery_modelling_charts.py
```

Hugo also serves this script as a download. If you change the plot dimensions
or axis ranges, update the coordinate mapping in `assets/workbench/explorer.js`.

## Ask PyBaMM

Edit the three suggested questions under `params.ask.questions` in `config.yaml`.
The header, footer and article links to `params.ask.url` open one dialog per page.
The site loads the [Ionworks chat](https://ionworks.com/experts/expert/pybamm)
on first use. Keeping its iframe mounted preserves drafts when the dialog
closes. Navigating to another page creates a new session.

To check the integration, open Ask PyBaMM, type a draft, press Escape and
reopen it from the footer. The draft should still be there. The dialog also
provides a direct link for browsers that block third-party frames. If the chat's
host cannot be reached, the dialog says so and points to that link.

## Theme

The site uses the
[Scientific Python Hugo theme](https://github.com/scientific-python/scientific-python-hugo-theme),
pinned as a submodule. It replaces most of the theme's templates in `layouts/`,
and `assets/js/shortcuts.js` and `assets/js/copy-code-blocks.js` replace the
theme scripts of the same name. It still relies on these theme internals, so
check them before updating the submodule:

- `baseof.html`: the page skeleton and the `title` and `main` blocks.
- `partials/css.html`: compiles the theme styles and every file in `assets/css/`.
- `assets/js/00_dark.js`: sets `data-theme`, which selects the light or dark colours.
- `assets/js/search.js`: opens the Pagefind dialog from `#search-button` and ⌘K or Ctrl+K.
- `partials/svg-icon.html`: the footer's social icons.
- Shortcodes used in content, such as `admonition`, `grid`, `button` and `include-html`.

## Fonts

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

3. Use `assets/css/` for shared styles. Hugo loads these styles after the theme's CSS.
   For layout specific to the homepage, edit `assets/workbench/home.css`.

For more information, please refer to the [Hugo documentation](https://gohugo.io/documentation/) and the [Scientific Python Hugo theme guides](https://theme.scientific-python.org/shortcodes/).

## Analytics

The website uses a privacy-friendly analytics service called [Plausible](https://plausible.io/). The analytics data is available for authorised users at [https://plausible.io/pybamm.org](https://plausible.io/pybamm.org).

In the site settings under **Goals**, create four [custom event goals](https://plausible.io/docs/custom-event-goals)
with these exact names.

| Event | When it counts |
| --- | --- |
| `Get started` | A visitor follows the main Get started link on the homepage. |
| `Open notebook` | A visitor follows a notebook link in the page content. |
| `Open Ask PyBaMM` | The chat dialog opens. |
| `Play simulation` | A visitor starts or resumes the homepage simulation. |

Only pybamm.org sends these events. They carry no custom properties, chat
content or simulation inputs. The site works with the tracker blocked.
