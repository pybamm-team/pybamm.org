# /// script
# requires-python = ">=3.11"
# dependencies = ["pydantic>=2.11,<3", "PyYAML>=6,<7", "requests>=2.32,<3"]
# ///
"""Find unannounced PyBaMM releases and draft a single, source-linked news post."""

import argparse
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

import requests
import yaml
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parents[1]
NEWS = ROOT / "content/news"
UPSTREAM = "pybamm-team/PyBaMM"
SITE = "pybamm-team/pybamm.org"
PROJECT = f"https://github.com/{UPSTREAM}"
# YY.MM.patch, then YY.MM.feature.patch. Both schemes use patch zero.
FEATURE = re.compile(r"(?:pybamm-)?v(\d{2}\.(?:[1-9]|1[0-2])(?:\.\d+)?\.0)")
DEFAULT_MODEL = "deepseek/deepseek-v4.1-flash-1214"
PULL = re.compile(re.escape(PROJECT) + r"/pull/(\d+)\b")


def github(path, *, raw=False):
    headers = {
        "Accept": "application/vnd.github.raw+json"
        if raw
        else "application/vnd.github+json"
    }
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    response = requests.get(
        f"https://api.github.com/repos/{path}", headers=headers, timeout=30
    )
    response.raise_for_status()
    return response.content.decode() if raw else response.json()


def pages(path):
    page = 1
    while True:
        batch = github(f"{path}?per_page=100&page={page}")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def release_tags(text):
    if not text.startswith("---\n"):
        return set()
    front = yaml.safe_load(text.split("\n---", 1)[0]) or {}
    return {v for k, v in front.items() if k.lower() == "releasetag"}


def announced():
    # A partially readable archive must not trigger a batch of duplicate drafts.
    def fail(error):
        raise error

    tags = set()
    for directory, _, files in os.walk(NEWS, onerror=fail):
        for filename in files:
            if not filename.endswith(".md"):
                continue
            text = (Path(directory) / filename).read_text(encoding="utf-8")
            tags.update(release_tags(text))
    return tags


def open_announcements():
    # GitHub lists open PRs by default. Read News blobs without checking out PR code.
    tags = set()
    for pr in pages(f"{SITE}/pulls"):
        for change in pages(f"{SITE}/pulls/{pr['number']}/files"):
            name = change["filename"]
            if (
                name.startswith("content/news/")
                and name.endswith(".md")
                and change["status"] != "removed"
            ):
                text = github(f"{SITE}/git/blobs/{change['sha']}", raw=True)
                tags.update(release_tags(text))
    return tags


def published(release):
    return datetime.fromisoformat(release["published_at"]).date()


def stable(release):
    return (
        not release["draft"]
        and not release["prerelease"]
        and bool(release["published_at"])
    )


def pending(since):
    known = announced()
    candidates = []
    for release in pages(f"{UPSTREAM}/releases"):
        tag = release["tag_name"]
        if (
            not stable(release)
            or not FEATURE.fullmatch(tag)
            or published(release) < since
            or tag in known
        ):
            continue
        known.add(tag)
        # Closing a draft without merging is a deliberate opt-out for this tag.
        if not github(f"{SITE}/pulls?state=all&head=pybamm-team:release-news/{tag}"):
            candidates.append(tag)
    if candidates:
        in_review = open_announcements()
        yield from (tag for tag in candidates if tag not in in_review)


def changelog(tag):
    text = github(f"{UPSTREAM}/contents/CHANGELOG.md?ref={tag}", raw=True)
    heading = f"# [{tag.removeprefix('pybamm-')}]({PROJECT}/tree/{tag})"
    sections = re.split(r"(?m)(?=^# \[v\d)", text)
    matches = [s.partition("\n")[2] for s in sections if s.startswith(heading)]
    # An unexpected version heading must not mix older PRs into this release.
    if (
        len(matches) != 1
        or not PULL.search(matches[0])
        or re.search(r"(?im)^[ \t#]*\[?v?\d+\.\d+", matches[0])
    ):
        raise ValueError(
            f"No unique section with pull requests for {tag} in CHANGELOG.md"
        )
    return matches[0].strip()


class Highlight(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    heading: str
    paragraph: str
    pull_requests: list[int] = Field(min_length=1, max_length=3)


class Article(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    title: str
    summary: str
    introduction: str
    highlights: list[Highlight] = Field(min_length=1, max_length=4)


def completion(model, version, notes):
    """Send only the public version and tagged notes with the editorial prompt."""
    # OpenRouter quotes token rates in USD per million tokens.
    if model == DEFAULT_MODEL:
        max_price = {"prompt": 0.034, "completion": 0.55, "request": 0}
    elif model == "openrouter/free" or re.fullmatch(r"[~\w.-]+/[\w.-]+:free", model):
        max_price = {"prompt": 0, "completion": 0, "request": 0}
    else:
        raise ValueError(
            f"Choose {DEFAULT_MODEL}, an OpenRouter :free model or openrouter/free"
        )

    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        raise ValueError("Set OPENROUTER_API_KEY to draft with OpenRouter")
    prompt = (
        Path(__file__).with_name("release_news_prompt.md").read_text(encoding="utf-8")
    )
    payload = {
        "model": model,
        "max_tokens": 6000,
        "messages": [
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": json.dumps({"version": version, "changelog": notes}),
            },
        ],
        "provider": {
            "require_parameters": True,
            "max_price": max_price,
        },
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "announcement",
                "strict": True,
                "schema": Article.model_json_schema(),
            },
        },
    }
    if model == DEFAULT_MODEL:
        # Leave room for the article within the shared 6,000-token budget.
        payload["reasoning"] = {"effort": "low"}
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}"},
        json=payload,
        timeout=120,
        allow_redirects=False,
    )
    response.raise_for_status()
    data = response.json()
    if "error" in data or not data.get("choices"):
        raise ValueError("OpenRouter returned no draft")
    choice = data["choices"][0]
    message = choice.get("message") or {}
    if (
        choice.get("finish_reason") != "stop"
        or message.get("refusal")
        or not message.get("content")
    ):
        raise ValueError("OpenRouter refused or returned an incomplete draft")
    return message["content"]


def write_copy(version, notes):
    model = os.getenv("RELEASE_NEWS_MODEL") or DEFAULT_MODEL
    article = Article.model_validate_json(completion(model, version, notes))
    prefix = f"PyBaMM {version} "
    if not article.title.startswith(prefix) or not article.summary.startswith(prefix):
        raise ValueError(
            "Title and summary must start with PyBaMM and the release version"
        )
    validate(article, notes)
    return article, model


def check_text(text, limit, *, field="paragraph", sources=""):
    # Hugo permits raw HTML and interprets shortcodes even inside code spans.
    if (
        not text.strip()
        or text != text.strip()
        or len(text) > limit
        or not text.isprintable()
        or re.search(r"[<>@\\]|\{\{|\}\}|://|www\.|``|~~~", text, re.IGNORECASE)
    ):
        raise ValueError(
            f"Expected one plain line of at most {limit} characters in {field}"
        )
    if field != "paragraph" and "`" in text:
        raise ValueError(f"Backticks are not allowed in {field}")
    parts = text.split("`")
    names = set(re.findall(r"`([^`\n]+)`", sources))
    # Keep only the qualified name at the start of a cited call.
    names.update(re.findall(r"`([a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)*)\(", sources))
    # A setting can supply two separate spans, e.g. `"heat of mixing"` and `"false"`.
    for quoted in re.findall(r'"[^"\n]+"', sources):
        names.update((quoted, quoted[1:-1]))
    if len(parts) % 2 == 0 or any(
        span not in names
        or not re.fullmatch(r'("?)\w[\w .\[\]/-]*\1|[a-zA-Z_]\w*=(?:True|False)', span)
        for span in parts[1::2]
    ):
        raise ValueError(
            f"Inline code in {field} must be an API name or option from the cited changes"
        )
    for part in parts[::2]:
        if marker := re.search(r"[\[\]*#|]", part):
            raise ValueError(f"Unexpected Markdown character {marker[0]!r} in {field}")


def change_sources(notes):
    entries = {}
    breaking = set()
    section = ""
    for item in re.split(r"(?m)^(?=- |#{1,2} )", notes):
        if item.startswith("#"):
            section = item.strip("# \n").lower()
            continue
        if not item.startswith("- "):
            continue
        for number in PULL.findall(item):
            entries.setdefault(int(number), []).append(item)
            if section == "breaking changes":
                breaking.add(int(number))
    return entries, breaking


def validate(article, notes):
    check_text(article.title, 75, field="title")
    if article.title.endswith((".", "!", "?")):
        raise ValueError("Omit end punctuation in the title")
    check_text(article.summary, 200, field="summary")
    check_text(article.introduction, 600, field="introduction")
    entries, breaking = change_sources(notes)
    used = set()
    for highlight in article.highlights:
        numbers = set(highlight.pull_requests)
        if len(numbers) != len(highlight.pull_requests) or numbers.difference(entries):
            raise ValueError("Each highlight must cite pull requests from this release")
        used.update(numbers)
        check_text(highlight.heading, 100, field="heading")
        sources = "\n".join(item for n in numbers for item in entries[n])
        check_text(highlight.paragraph, 1200, sources=sources)
    if breaking and used.isdisjoint(breaking):
        raise ValueError("Draft is missing the breaking changes")


def author(number):
    pr = github(f"{UPSTREAM}/pulls/{number}")
    login = (pr["user"] or {}).get("login", "")
    if not pr["merged_at"] or not re.fullmatch(r"[a-zA-Z0-9-]+", login):
        raise ValueError(f"Cannot verify the contributor for #{number}")
    return login


def render(tag, day, article, authors):
    lines = [
        "---",
        f"releaseTag: {tag}",
        f"title: {json.dumps(article.title, ensure_ascii=False)}",
        f"date: {day}",
        f"summary: {json.dumps(article.summary, ensure_ascii=False)}",
        "shortcutDepth: 1",
        "---",
        "",
        article.introduction,
    ]
    for highlight in article.highlights:
        logins = dict.fromkeys(authors[n] for n in highlight.pull_requests)
        credits = ", ".join(f"[{name}](https://github.com/{name})" for name in logins)
        lines.extend(
            [
                "",
                f"## {highlight.heading}",
                f"_Contributed by {credits}_",
                "",
                highlight.paragraph,
            ]
        )
    lines.extend(
        [
            "",
            (
                "Thank you to all the [contributors](/teams/) who made this release possible. "
                'See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.'
            ),
            "",
        ]
    )
    return "\n".join(lines)


def review_notes(tag, article, authors, model):
    lines = [
        (
            f"Drafted with {model} from the [release]({PROJECT}/releases/tag/{tag}) and its "
            f"[versioned changelog]({PROJECT}/blob/{tag}/CHANGELOG.md)."
        ),
        "",
        (
            "Check the headline against the first highlight and its sources. "
            "Read each highlight without the API names. Is it clear what a modeller "
            "can do or which results might change? Combine overlapping topics and "
            "cut details that belong in the changelog."
        ),
        "",
        "Check the summary, numbers, exceptions, upgrade advice and credits against these sources.",
        "",
    ]
    for highlight in article.highlights:
        links = ", ".join(
            f"[#{n} by {authors[n]}]({PROJECT}/pull/{n})"
            for n in highlight.pull_requests
        )
        lines.append(f"- **{highlight.heading}** — {links}")
    return "\n".join(lines) + "\n"


def draft(tag, *, preview=False, pr_body=None):
    match = FEATURE.fullmatch(tag)
    if not match:
        raise ValueError(f"Expected a PyBaMM feature release tag, got {tag!r}")
    release = github(f"{UPSTREAM}/releases/tags/{tag}")
    if release["tag_name"] != tag or not stable(release):
        raise ValueError("Expected a published, stable release")
    day = published(release)
    version = match[1]
    if version.count(".") == 2:
        version = version.removesuffix(".0")
    path = NEWS / day.strftime("%Y/%m/%d") / f"pybamm-{version}.md"
    if not preview and (path.exists() or tag in announced()):
        raise ValueError(f"An article already exists for {tag}")

    notes = changelog(tag)
    article, model = write_copy(version, notes)
    numbers = {n for h in article.highlights for n in h.pull_requests}
    authors = {n: author(n) for n in sorted(numbers)}
    post = render(tag, day, article, authors)
    if preview:
        print(post, end="")
        return

    if pr_body:
        with pr_body.open("x", encoding="utf-8") as review:
            review.write(review_notes(tag, article, authors, model))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        f.write(post)
    print(path.relative_to(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        "--draft", metavar="TAG", help="Write a new article and print its path"
    )
    action.add_argument(
        "--preview", metavar="TAG", help="Print a draft without changing the site"
    )
    parser.add_argument(
        "--pr-body", type=Path, help="Write review notes alongside --draft"
    )
    parser.add_argument(
        "--since",
        type=date.fromisoformat,
        default=os.getenv("RELEASE_NEWS_SINCE") or "2025-01-01",
        help="Earliest publication date for discovery (default 2025-01-01)",
    )
    args = parser.parse_args()
    if args.pr_body and not args.draft:
        parser.error("--pr-body requires --draft")
    if args.draft or args.preview:
        draft(
            args.draft or args.preview, preview=bool(args.preview), pr_body=args.pr_body
        )
    else:
        print(json.dumps(list(pending(args.since))))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, yaml.YAMLError, requests.RequestException) as error:
        sys.exit(f"Release news failed: {error}")
