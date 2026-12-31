# pybamm.org

[![Netlify](https://api.netlify.com/api/v1/badges/c4c60d47-1de1-4d0a-8a25-726d3cf100c8/deploy-status)](https://app.netlify.com/sites/pybamm-developer-preview/deploys)
[![Build and checks](https://github.com/pybamm-team/pybamm.org/actions/workflows/links.yml/badge.svg)](https://github.com/pybamm-team/pybamm.org/actions/workflows/links.yml)
[![pre-commit.ci](https://results.pre-commit.ci/badge/github/pybamm-team/pybamm.org/main.svg)](https://results.pre-commit.ci/latest/github/pybamm-team/pybamm.org/main)

Source code for [pybamm.org](https://pybamm.org), released under the
BSD-3-Clause License.

## Build and preview

Install [Hugo](https://gohugo.io/installation/), Python 3.11 or later,
[Nox](https://nox.thea.codes/), and Node.js with npm. Use the versions in
[netlify.toml](netlify.toml) to reproduce deployment. The build uses plain CSS
and needs no Sass compiler.

```sh
git clone --recurse-submodules https://github.com/pybamm-team/pybamm.org.git
cd pybamm.org
nox
```

The default Nox session runs the production build and starts the development
server. To run the same checks as Netlify without starting a server, use
`nox -s build`. This clears the generated `public/` directory, initialises the
theme if needed, runs Hugo, indexes the pages with Pagefind and checks the
output. Network access is needed to fetch uncached upstream documents and
dependencies.

While editing, use `nox -s serve` for fast rendering or `nox -s serve-dev` for
a complete render on each edit. Hugo does not update the search index on
edits. Stop the server and rerun `nox` to refresh it. Without a previously
built index the local preview hides the search button.

### Checks

- `python scripts/check_site.py` checks the built pages, links and fragments,
  structured data, redirect destinations, permanent report URLs, policies, releases, videos and feeds.
- `python scripts/test_upstream.py` uses local Markdown fixtures to check that
  Hugo rejects malformed release headings and empty policy sections.
- `nox -s build` runs `node scripts/check_search.mjs --index-only` to check that
  Pagefind returns readable results and excludes the 404 page. CI also runs
  `node scripts/check_search.mjs` to check the top three results for representative
  queries. A change in ranking alone cannot block a Netlify deploy.
- CI uses Lychee to check local links in `README.md` and `llms.txt`, then
  external links across the site, including archived projects. It also tests
  both colour schemes and viewport sizes in Chromium with third-party requests blocked.
  To repeat the browser checks after a build, run

```sh
npm install --no-save --package-lock=false playwright@1.66.0
npx playwright install --only-shell chromium
node scripts/check_browser.cjs
```

Install [prek](https://github.com/j178/prek) and run `prek install` to check
changes before each commit. Use `prek --all-files` or `nox -s lint` for the
whole repository.

## Teams

To regenerate the Teams page, run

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

## News and feeds

To add an item in `content/news/YYYY/MM/DD/`, give the Markdown file this front matter.

```markdown
---
title: "Title of the news item"
date: YYYY-MM-DD
summary: "Summary of the news item"
---
```

Dated news items appear on News and in both RSS feeds. For a release story,
set `releaseTag` to the exact Git tag and follow the [25.10 example](content/news/2025/10/29/pybamm-25.10.md)
to link its versioned changelog. Preserve old URLs and add an update linking
to current information when registration or applications close. To include a
guide in the root feed, give it an explicit `date` and `feed: true`.

### Drafting release announcements

[Draft release announcements](.github/workflows/release-news.yml) checks
GitHub daily for stable feature releases published since 1 January 2025.
Each package gets its own article, even when several ship on the same day.
The workflow uses the GitHub publication date and skips patch releases,
prereleases, drafts and releases already covered by News.

| Package | Example release ID | Source for the announcement |
| --- | --- | --- |
| PyBaMM | `pybamm-v26.7.1.0` | Version section of the tagged `CHANGELOG.md` |
| pybammsolvers | `pybammsolvers-v0.14.0` | GitHub release notes for that solver tag |
| PyBaMM Model Zoo | `pybamm-model-zoo-v0.2.0` | Version section of the tagged `packages/pybamm-model-zoo/CHANGELOG.md` |

PyBaMM accepts both the original `v` tags and the newer `pybamm-v` tags.
The final component is the patch number, so `26.7.1.0` is a feature release.
The other two packages use three-part versions and retain the final zero
in their titles and filenames. Use the full solver release ID even for
0.1.0 through 0.8.0. Those posts record the original tag (such as `v0.8.0`)
and `releaseRepository: pybamm-team/pybammsolvers` so links and credits
point to the standalone repository.

Run discovery locally with `uv run scripts/release_news.py` or select
**Run workflow** on `main` and leave **List missing tags** checked.
Discovery reads GitHub and makes no model requests. To change the start
date, set the repository variable `RELEASE_NEWS_SINCE` to `YYYY-MM-DD`.
Locally, `--since YYYY-MM-DD` overrides the environment variable.

GitHub Actions uses [Anthropic workload identity federation](https://platform.claude.com/docs/en/manage-claude/wif-providers/github-actions).
In **Settings → Secrets and variables → Actions → Variables**, set
`ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_ORGANIZATION_ID` and
`ANTHROPIC_WORKSPACE_ID`. These are identifiers. No API key secret is needed.
The [OIDC script](scripts/release_news_oidc.sh) requests a GitHub identity
token for the audience `https://api.anthropic.com`. The Anthropic SDK
exchanges it for short-lived workspace access. The script removes the
identity token file on exit.

The federation rule trusts only `repo:pybamm-team/pybamm.org:ref:refs/heads/main`.
Adding a GitHub environment to the draft or access check job changes that
subject and requires an update to the rule.

To test the exchange after merging, select **Run workflow** on `main` and
tick **Only verify Anthropic access**. This option skips discovery and
drafting, reads the configured model's metadata and prints its ID. It
works even when every release has an announcement.

Drafts and local previews use Anthropic's Messages API with
`claude-haiku-5-5` by default. To use another model,
set the optional repository variable `RELEASE_NEWS_MODEL` to a Claude API
model ID that supports [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs).

Each draft or preview makes one generation request with a limit of 6,000 output
tokens, including thinking. [Anthropic's API rates](https://platform.claude.com/docs/en/about-claude/pricing)
apply to input and output tokens. Actions reports request and validation
failures, and the next daily run checks again.

Some releases can never be drafted. For example, a tagged changelog may have
a malformed heading, or a solver release may link no creditable pull
requests. Such a release fails every day until you write its post by hand
or add its release ID to the repository variable `RELEASE_NEWS_SKIP`.
Separate several IDs with spaces or commas. Discovery never lists a
skipped release.

To try the writer locally, put `ANTHROPIC_API_KEY` in a `.env` file at
the repository root. Preview calls the selected model and prints the
Markdown without changing the site, even for an existing announcement.
If you already export the key in your shell, omit `--env-file .env`.
Each preview looks up the author of every linked pull request, which can
exceed GitHub's anonymous rate limit. Run `export GITHUB_TOKEN=$(gh auth token)`
first.

```sh
uv run --env-file .env scripts/release_news.py --check-auth
uv run --env-file .env scripts/release_news.py --preview pybamm-v26.7.1.0
uv run --env-file .env scripts/release_news.py --preview pybammsolvers-v0.14.0
uv run --env-file .env scripts/release_news.py --preview pybamm-model-zoo-v0.2.0
uv sync --locked --script scripts/release_news.py
"$(uv python find --script scripts/release_news.py)" scripts/test_release_news.py
```

Locally, `--check-auth` verifies the credentials available to the SDK on
your machine. Use the workflow on `main` to verify GitHub's identity.
The offline tests use simulated responses and require Bash, Git and `jq`.
The last two commands run them in the same locked environment as the writer.
The workflow installs the versions pinned in
[scripts/release_news.py.lock](scripts/release_news.py.lock) and stops if
the lock is out of date. After changing the dependencies in the script
header, run `uv lock --script scripts/release_news.py`.
To write a missing announcement locally, use `--draft RELEASE_ID` in
place of `--preview RELEASE_ID`.

The writer sends the [editorial prompt](scripts/release_news_prompt.md),
package name, version and public notes for that release to Anthropic.
Python adds the package name, version and colon to the lead topic, for
example “PyBaMM 26.12.0.0: Three-electrode impedance spectroscopy”.
Quote the whole title in YAML when editing it by hand. Check that it
matches the first highlight. Before calling the model, the generator
checks the author of every linked pull request in the source repository.
It leaves out changes it cannot credit, such as bot-authored, unmerged
or missing PRs, and stops if no PR references remain. For solver
notes, include full PR links in each bullet or paragraph. Each entry gets
its own ID, even when one PR covers several changes. The writer cites
these IDs, and the generator derives credits from the linked PRs. If any
verified entry is under a breaking changes heading, the draft must cite
at least one such entry. Check that the highlighted paragraph explains
the change and any upgrade steps. Add and test runnable examples during review.

Allow GitHub Actions to create pull requests in the repository's Actions
settings. The scheduled run and manual runs with discovery-only mode off
check each article with Hugo and open a draft PR on `release-news/<release-id>`.
The draft job can request the Anthropic identity but cannot write to the
repository. A separate publish job, which runs no Python packages or Hugo,
pushes the checked article and opens the PR.
Choose highlights by their impact on readers. Each section should explain
what someone can do or how to interpret a result, even if they skip the
API names. Review the linked sources, credits and upgrade guidance before
merging. GitHub may ask a maintainer to approve the PR checks. Discovery
skips release tags in open News PRs, including manually written posts.
It warns about and ignores a post in an open PR whose front matter it cannot
read, so fix that YAML to avoid a duplicate draft. Closing a generated PR
opts out of that announcement. Reopen it to resume
review. If a run stops after pushing, the next run rechecks the saved
article before opening the PR. The publish job checks that the branch
still points to the checked commit. Edited branches need manual review.

## Job listings

Add approved listings to [data/jobs.yaml](data/jobs.yaml), replacing the empty
list with entries like this example.

```yaml
- title: Research software engineer
  employer: Example University
  location: Oxford, UK
  url: https://example.org/jobs/123
  posted: "2026-11-01"
  closes: "2026-12-15"
```

Use calendar dates in UTC. The build shows a role from the posting date
through the optional closing date, for at most 90 days including the posting
day. After the final listing expires the board shows an empty state. Set fees
and the shared payment link in `params.jobs` in `config.yaml`. The daily Netlify
build refreshes these time-dependent pages when the hook is configured.

## Upstream content

The [upstream Markdown partial](layouts/partials/upstream-markdown.html)
fetches directly from the main branch of PyBaMM. Hugo caches responses for
one hour. `external-content-simple` renders the Code of Conduct, release policy
and model zoo policy. Its arguments are the upstream path and a required
heading. The local page supplies the title. `external-pybamm-changelog-content`
renders the requested number of recent releases from CHANGELOG.md.

The build fails if a document or required section is missing or empty, or if
a release heading changes format. Check the source file and its headings before changing
the template or the corresponding checks. Netlify keeps the previous deploy
when a new build fails. The optional PyPI lookup on the homepage falls back
to a release notes link. Hugo also fetches the PyBaMM star count from GitHub
at build time. If the API is unavailable the navigation keeps the plain
GitHub link. To refresh the site between merges, the daily
workflow uses the Netlify build hook in the `NETLIFY_BUILD_HOOK` repository secret.

Edit [data/publications.yaml](data/publications.yaml) to update the selected
papers on the citation page.

## Homepage and browser model

The homepage uses `layouts/index.html` and the introduction and notebook entries in
`content/_index.md`. Edit the calls to action in `params.hero.buttons` in
`config.yaml`. The three small plots are schematic notebook illustrations.
The particle diagrams and voltage trace use live simulation results.

Keep the documentation, installation and example links in `params.docs` in
`config.yaml`. The navigation and Markdown pages share these stable URLs.
For example, use `[documentation]({{% param "docs.home" %}})` in a page.
The stable docs host the notebook collection, launch links and API reference.
[Learn](content/learn.md) supplies the first Python example for both Learn
and the homepage. The Learn menu lives in `params.navbar`. The documentation
site has its own navigation configuration in the PyBaMM repository.

[Training](content/training.md) keeps the setup versions used at each event.
Add workshops and recordings to its front matter. Each recording links to
YouTube directly. When a visitor selects one, [recordings.js](assets/js/recordings.js)
opens the player with that recording and removes it on close.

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

The [guide](content/battery-modelling/_index.md) uses the homepage's browser model
and particle display. Its opening table and voltage curves are available
without JavaScript. Its `faq` entries supply both the visible answers and the
JSON-LD. Give new pages under `content/battery-modelling/` a publication
date and list their topics and sources in `about` and `citations`.

To regenerate the five charts in `assets/figures/`, check the [parameter set
comparison](content/battery-modelling/parameter-sets.md) and repeat the
[DFN timings](content/battery-modelling/dfn.md), run this from the repository root.

```sh
uv run scripts/battery_modelling_charts.py
```

Hugo serves this script as a download and reads its pinned PyBaMM version for
the label. When changing the pin, regenerate the charts and check the values
and timing notes in the guides. If you change the plot dimensions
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

## Layout and assets

[The base template](layouts/_default/baseof.html) sets the colour scheme
before rendering and lists the files in the shared stylesheet. Add shared
styles in `assets/css/` and import browser code from [site.js](assets/js/site.js).
Hugo fingerprints both bundles. The [navigation template](layouts/partials/navbar.html)
inlines [navigation.js](assets/js/navigation.js) so the mobile menu starts
collapsed before the shared script loads. With JavaScript disabled, the links
remain visible. The homepage and battery modelling guide
load their own additional styles and scripts from `assets/workbench/`.
Only Training loads the recording player script. Learn and Training each
load a separate stylesheet for their page layout.
Pagefind loads on the first search, using the index built by Nox.

Edit the partner descriptions and logo widths in [About](content/about/index.md).
Keep original logos in `static/images/logos/`. The [About template](layouts/_default/about.html)
serves SVGs directly and scales PNGs for high-density displays. The widths
are in CSS pixels and the [page styles](assets/css/about.css) constrain them
on narrow screens.

The [Scientific Python Hugo theme](https://github.com/scientific-python/scientific-python-hugo-theme)
is pinned as a submodule. Check these dependencies before changing its revision.

- The shared CSS uses the theme's Chroma syntax highlighting palette.
- The footer uses the SVG icons and the site uses the analytics partial.
- The `admonition`, `grid`, `button`, `figure` and `include-html` shortcodes
  supply markup styled in `assets/css/articles.css`. Pages that need the
  theme's MathJax detection can opt in with `math: true`.

## Fonts

The site uses the Latin variable weight file from `@fontsource-variable/inter`
5.3.2. Its SIL Open Font License is in `static/fonts/Inter-LICENSE.txt`.

## Deployment

The website is built using the [Hugo](https://gohugo.io) static site generator
and is hosted on [Netlify](https://pybamm-developer-preview.netlify.app/).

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
