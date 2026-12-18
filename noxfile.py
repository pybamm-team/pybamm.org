import shutil
import sys
from pathlib import Path

import nox

nox.options.reuse_existing_virtualenvs = True
nox.options.default_venv_backend = "none"
nox.options.sessions = ["build", "serve-dev"]
nox.needs_version = ">=2025.02.09"


@nox.session(name="themes")
def run_themes(session):
    """Initialise the pinned theme, including empty submodule checkouts."""
    theme = Path("themes/scientific-python-hugo-theme")
    if not (theme / "layouts/shortcodes/grid.html").is_file():
        session.run("git", "submodule", "update", "--init", "--recursive", str(theme))


@nox.session(name="html", requires=["themes"])
def build_html(session):
    """Build the Hugo site."""
    session.run("hugo", "--gc", "--minify")


@nox.session(name="search")
def add_search(session):
    """Index the rendered pages, skipping standalone HTML fragments."""
    session.run(
        "npx", "--yes", "pagefind@1.6.0", "--site", "public", "--glob", "**/index.html"
    )


@nox.session(requires=["clean", "html", "search"])
def build(session):
    """Build and verify the production site from a clean output directory."""
    session.run(sys.executable, "scripts/check_site.py")
    session.run("node", "scripts/check_search.mjs", "--index-only")


@nox.session(name="serve")
def serve(session):
    """Start Hugo with fast render enabled."""
    session.run("hugo", "server", "--printI18nWarnings")


@nox.session(name="serve-dev")
def serve_dev(session):
    """Re-render all pages on edits during development."""
    session.run("hugo", "server", "--printI18nWarnings", "--disableFastRender")


@nox.session(name="clean")
def clean_build(session):
    """Remove only Hugo's generated public directory."""
    if Path("public").exists():
        shutil.rmtree("public")


@nox.session(name="teams", venv_backend="uv")
def generate_teams(session):
    """Run 'generate_teams.py'."""
    session.install_and_run_script("scripts/generate_teams.py")
    session.notify("lint")


@nox.session(name="lint", venv_backend="uv")
def lint(session):
    """Install 'prek' and run linting on all files."""
    session.install("prek")
    session.run("prek", "--all-files")
