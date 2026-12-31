# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "anthropic>=2.22,<3", "pydantic>=2.11,<3", "PyYAML>=6,<7", "requests>=2.32,<3",
# ]
# ///
"""Find unannounced PyBaMM releases and draft a single, source-linked news post."""

import argparse
import json
import os
import re
import sys
from contextlib import contextmanager, suppress
from dataclasses import dataclass, replace
from datetime import date, datetime
from pathlib import Path

import anthropic
import requests
import yaml
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parents[1]
NEWS = ROOT / "content/news"
UPSTREAM = "pybamm-team/PyBaMM"
ARCHIVE = "pybamm-team/pybammsolvers"
SITE = "pybamm-team/pybamm.org"
PROJECT = f"https://github.com/{UPSTREAM}"
# YY.MM.patch, then YY.MM.feature.patch. Both schemes use patch zero.
CORE = re.compile(r"(?:pybamm-)?v(\d{2}\.(?:[1-9]|1[0-2])(?:\.\d+)?\.0)")
SEMVER = re.compile(
    r"(pybammsolvers|pybamm-model-zoo)-v((?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.0)"
)
# The first eight solver feature releases predate the move to the monorepo.
ARCHIVED = {f"pybammsolvers-v0.{minor}.0" for minor in range(1, 9)}
PACKAGES = {
    "pybamm": "PyBaMM",
    "pybammsolvers": "pybammsolvers",
    "pybamm-model-zoo": "PyBaMM Model Zoo",
}
DEFAULT_MODEL = "claude-haiku-5-5"
# Matches "Breaking changes", "Breaking change" or "💥 Breaking Changes", not "Non-breaking".
BREAKING = re.compile(r"(?<![\w-])breaking\b", re.IGNORECASE)


@dataclass(frozen=True)
class Release:
    key: str
    package: str
    version: str

    @property
    def label(self):
        return f"{PACKAGES[self.package]} {self.version}"

    @property
    def repo(self):
        return ARCHIVE if self.key in ARCHIVED else UPSTREAM

    @property
    def tag(self):
        return f"v{self.version}" if self.repo == ARCHIVE else self.key

    @property
    def project(self):
        return f"https://github.com/{self.repo}"

    @property
    def changelog(self):
        if self.package == "pybamm-model-zoo":
            return "packages/pybamm-model-zoo/CHANGELOG.md"
        if self.package == "pybamm":
            return "CHANGELOG.md"
        # Solver releases have their own GitHub notes, not a tagged changelog.
        return None

    def path(self, day):
        return NEWS / day.strftime("%Y/%m/%d") / f"{self.package}-{self.version}.md"

    def source_url(self, tag):
        if self.changelog:
            return f"{self.project}/blob/{tag}/{self.changelog}"
        return f"{self.project}/releases/tag/{tag}"


def feature(key):
    if match := CORE.fullmatch(key):
        version = match[1]
        if version.count(".") == 2:
            version = version.removesuffix(".0")
        return Release(key, "pybamm", version)
    if match := SEMVER.fullmatch(key):
        return Release(key, match[1], match[2])
    return None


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


def fields_of(text):
    # Raw GitHub blobs retain Windows line endings, unlike Path.read_text().
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    front = yaml.safe_load(text.split("\n---", 1)[0]) or {}
    if isinstance(front, dict):
        # YAML reads keys such as `yes` as booleans, which cannot name a field.
        return {k.lower(): v for k, v in front.items() if isinstance(k, str)}
    raise ValueError("Front matter is not a mapping")


def release_tags(text):
    fields = fields_of(text)
    tag = fields.get("releasetag")
    # Every release tag is a string, so no other value can announce one.
    if not tag or not isinstance(tag, str):
        return set()
    if fields.get("releaserepository") == ARCHIVE:
        return {f"pybammsolvers-{tag}"}
    return {tag}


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
                try:
                    text = github(f"{SITE}/git/blobs/{change['sha']}", raw=True)
                    tags.update(release_tags(text))
                # Deeply nested YAML exhausts the parser's recursion limit.
                except (ValueError, RecursionError, yaml.YAMLError) as error:
                    # One escaped line of PR text cannot issue workflow commands.
                    reason = (str(error).splitlines() or [""])[0]
                    print(
                        f"::warning::Ignoring {name!r} in pull request "
                        f"#{pr['number']}: {reason!r}",
                        file=sys.stderr,
                    )
    return tags


def published(release):
    return datetime.fromisoformat(release["published_at"]).date()


def stable(release):
    return (
        not release["draft"]
        and not release["prerelease"]
        and bool(release["published_at"])
    )


def releases(known):
    for entry in pages(f"{UPSTREAM}/releases"):
        tag = entry["tag_name"]
        if feature(tag) and tag not in ARCHIVED:
            yield tag, entry
    # Once the backfill is published, daily discovery only needs the monorepo.
    if not ARCHIVED.issubset(known):
        for entry in pages(f"{ARCHIVE}/releases"):
            key = "pybammsolvers-" + entry["tag_name"]
            if key in ARCHIVED:
                yield key, entry


def pending(since, skip=frozenset()):
    # Skipped releases also count towards the archive backfill.
    known = announced() | skip
    candidates = []
    for tag, release in releases(known):
        if not stable(release) or published(release) < since or tag in known:
            continue
        known.add(tag)
        # Closing a draft without merging is a deliberate opt-out for this tag.
        if not github(f"{SITE}/pulls?state=all&head=pybamm-team:release-news/{tag}"):
            candidates.append(tag)
    if candidates:
        in_review = open_announcements()
        yield from (tag for tag in candidates if tag not in in_review)


def changelog(release):
    path, tag = release.changelog, release.tag
    text = github(f"{release.repo}/contents/{path}?ref={tag}", raw=True)
    if release.package == "pybamm-model-zoo":
        start = rf"^## \[{re.escape(release.version)}\] - [0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}[ \t]*$"
        boundary = r"^## \[(?:[0-9]+\.[0-9]+\.[0-9]+|Unreleased)\]"
    else:
        heading = f"# [{tag.removeprefix('pybamm-')}]({PROJECT}/tree/{tag})"
        start = "^" + re.escape(heading)
        boundary = r"^# \[v\d"
    sections = re.split(f"(?m)(?={boundary})", text)
    matches = [
        s.partition("\n")[2] for s in sections if re.match(start, s, re.MULTILINE)
    ]
    # An unexpected version heading must not mix older PRs into this release.
    # Wrapped lines that start with a version number are not headings.
    stray = r"(?im)^(?:#{1,6}[ \t]*\[?|\[)v?\d+\.\d+"
    if len(matches) != 1 or re.search(stray, matches[0]):
        raise ValueError(f"No unique section for {tag} in {path}")
    return matches[0].strip()


def solver_notes(release, body):
    """Normalise GitHub bullets, short PR references and single-paragraph releases."""

    def expand(match):
        number = match[1]
        # A bare #number can also be an issue. Never give it a PR citation.
        try:
            issue = github(f"{release.repo}/issues/{number}")
        except requests.HTTPError as error:
            # A deleted or mistyped reference has nothing to cite.
            if getattr(error.response, "status_code", None) not in (404, 410):
                raise
            return match[0]
        if issue.get("pull_request"):
            return f"([#{number}]({release.project}/pull/{number}))"
        return match[0]

    body = (body or "").replace("\r\n", "\n").strip()
    body = re.split(r"(?im)^(?:## New Contributors|\*\*Full changelog\*\*)", body)[0]
    body = re.sub(r"(?m)^(?:[*+]|[0-9]+\.) ", "- ", body)
    # A prose paragraph can sit under one heading and a list under the next.
    # Keep wrapped lines together and ignore introductions with no PR link.
    body = re.sub(r"(?m)^(#{1,6} .*)$", r"\n\n\1\n\n", body)
    notes = []
    for block in re.split(r"(?m)\n\s*\n|(?=^- )", body):
        block = block.strip()
        if re.match(r"^#{1,6} ", block):
            notes.append(block)
            continue
        block = re.sub(r"\(#([0-9]+)\)", expand, block)
        if pull_numbers(block, release.project):
            notes.append("- " + block.removeprefix("- "))
    return "\n".join(notes)


@dataclass(frozen=True)
class Change:
    section: str
    breaking: bool
    text: str
    pull_requests: tuple[int, ...]


class Highlight(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    heading: str
    paragraph: str
    change_ids: list[int] = Field(min_length=1, max_length=3)

    def pull_requests(self, changes):
        numbers = (n for i in self.change_ids for n in changes[i].pull_requests)
        return list(dict.fromkeys(numbers))


class Article(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    topic: str
    summary: str
    introduction: str
    highlights: list[Highlight] = Field(min_length=1, max_length=4)


def release_model():
    model = os.getenv("RELEASE_NEWS_MODEL") or DEFAULT_MODEL
    if not re.fullmatch(r"claude-[a-z0-9-]+", model):
        raise ValueError("Set RELEASE_NEWS_MODEL to a Claude API model ID")
    return model


@contextmanager
def anthropic_client():
    # Let the SDK exchange the Actions identity or use a local API key.
    with anthropic.Anthropic(
        max_retries=0,
        timeout=120,
        http_client=anthropic.DefaultHttpxClient(follow_redirects=False),
    ) as client:
        if not (client.api_key or client.auth_token or client.credentials):
            raise ValueError(
                "Set ANTHROPIC_API_KEY locally or configure federation in Actions"
            )
        yield client


def completion(model, label, notes):
    """Send only the package, version and public notes with the editorial prompt."""
    prompt = (
        Path(__file__).with_name("release_news_prompt.md").read_text(encoding="utf-8")
    )
    with anthropic_client() as client:
        message = client.messages.create(
            model=model,
            max_tokens=6000,
            system=prompt,
            messages=[
                {
                    "role": "user",
                    "content": json.dumps({"release": label, "notes": notes}),
                }
            ],
            output_config={
                "format": {
                    "type": "json_schema",
                    "schema": anthropic.transform_schema(Article),
                }
            },
        )
    if message.stop_reason != "end_turn":
        raise ValueError(
            f"Anthropic did not complete the draft (stop_reason={message.stop_reason!r})"
        )
    # Adaptive thinking can put other blocks before the structured response.
    texts = [
        block.text
        for block in message.content or []
        if isinstance(block, anthropic.types.TextBlock)
    ]
    if len(texts) != 1 or not isinstance(texts[0], str) or not texts[0].strip():
        raise ValueError("Expected one draft from Anthropic")
    return texts[0]


def write_copy(release, changes):
    model = release_model()
    if not changes:
        raise ValueError(f"No pull requests in the release notes for {release.key}")
    notes = [
        {"id": i, "section": c.section, "breaking": c.breaking, "text": c.text}
        for i, c in changes.items()
    ]
    article = Article.model_validate_json(completion(model, release.label, notes))
    validate(article, release, changes)
    return article, model


def check_text(text, limit, *, field="paragraph", sources=""):
    # Hugo permits raw HTML and interprets shortcodes even inside code spans.
    if (
        not text.strip()
        or text != text.strip()
        or len(text) > limit
        or not text.isprintable()
        or re.search(r"[@\\]|\{\{|\}\}|://|www\.|``|~~~", text, re.IGNORECASE)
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
    # A cited keyword assignment such as `on_failure="warn"` supplies the option name.
    names.update(re.findall(r'`([a-zA-Z_]\w*)[ \t]*=[ \t]*"[^"\n]+"`', sources))
    # A setting can supply two separate spans, e.g. `"heat of mixing"` and `"false"`.
    for quoted in re.findall(r'"[^"\n]+"', sources):
        names.update((quoted, quoted[1:-1]))
    if len(parts) % 2 == 0 or any(
        span not in names
        or not re.fullmatch(
            r'("?)\w[\w .\[\]/-]*\1|[a-zA-Z_]\w*=(?:True|False)'
            # Cited units and dependency versions can also appear in code.
            r"|\[\w[\w.-]*\]"
            r"|[a-zA-Z0-9][\w.-]*(?:>=|<=|==|~=|>|<)[0-9]+(?:\.[0-9]+)+",
            span,
        )
        for span in parts[1::2]
    ):
        raise ValueError(
            f"Inline code in {field} must match a name, option, unit or version from the cited changes"
        )
    for part in parts[::2]:
        if marker := re.search(r"[<>\[\]*#|]", part):
            raise ValueError(f"Unexpected Markdown character {marker[0]!r} in {field}")


def pull_numbers(item, project):
    return [int(n) for n in re.findall(re.escape(project) + r"/pull/([0-9]+)\b", item)]


def change_sources(notes, project):
    """Give each cited bullet its own ID, even when several refer to one PR."""
    changes = {}
    section = ""
    depth = None  # Level of the open breaking-changes heading
    for item in re.split(r"(?m)^(?=- |#{1,6} )", notes):
        if heading := re.match(r"(#+) (.*)", item):
            level = len(heading[1])
            section = heading[2].strip()
            # Only the heading line names the section. Sub-headings stay inside it.
            if depth is None or level <= depth:
                depth = level if BREAKING.search(section) else None
            continue
        if item.startswith("- ") and (numbers := pull_numbers(item, project)):
            changes[len(changes) + 1] = Change(
                section, depth is not None, item[2:].strip(), tuple(numbers)
            )
    return changes


def credited(release, notes):
    """Unlink PRs the post cannot credit, so the model cannot cite them.

    Changelog bullets often link an issue or a superseded PR next to the merged
    one. Keep those bullets, but drop any whose links are all uncreditable,
    such as Dependabot bumps.
    """
    changes = change_sources(notes, release.project)
    authors = {}
    linked = {n for change in changes.values() for n in change.pull_requests}
    for number in sorted(linked):
        with suppress(ValueError):
            authors[number] = author(number, release.repo)
    url = re.escape(release.project) + r"/pull/([0-9]+)\b"

    def unlink(match):
        return match[0] if int(match[2]) in authors else match[1]

    def unlink_bare(match):
        return match[0] if int(match[1]) in authors else f"#{match[1]}"

    kept = {}
    for i, change in changes.items():
        numbers = tuple(n for n in change.pull_requests if n in authors)
        if not numbers:
            continue
        text = re.sub(rf"\[([^\]]*)\]\({url}[^)]*\)", unlink, change.text)
        text = re.sub(url, unlink_bare, text)
        kept[i] = replace(change, text=text, pull_requests=numbers)
    return kept, authors


def validate(article, release, changes):
    check_text(article.topic, 75 - len(release.label) - 2, field="title")
    if (
        ":" in article.topic
        or release.label in article.topic
        or article.topic.endswith((".", "!", "?"))
    ):
        raise ValueError(
            "Give one title topic without the release prefix or end punctuation"
        )
    if not article.summary.startswith(release.label + " "):
        raise ValueError("Summary must start with the package and release version")
    check_text(article.summary, 200, field="summary")
    check_text(article.introduction, 600, field="introduction")
    used = set()
    for highlight in article.highlights:
        ids = set(highlight.change_ids)
        if len(ids) != len(highlight.change_ids) or ids.difference(changes):
            raise ValueError(
                "Each highlight must cite distinct changes from this release"
            )
        used.update(ids)
        check_text(highlight.heading, 100, field="heading")
        sources = "\n".join(changes[i].text for i in ids)
        check_text(highlight.paragraph, 1200, sources=sources)
    breaking = {i for i, change in changes.items() if change.breaking}
    if breaking and used.isdisjoint(breaking):
        raise ValueError("Draft is missing the breaking changes")


def author(number, repo):
    try:
        pr = github(f"{repo}/pulls/{number}")
    except requests.HTTPError as error:
        # A link to an issue or a deleted PR has no contributor to credit.
        if getattr(error.response, "status_code", None) != 404:
            raise
        raise ValueError(f"Cannot verify the contributor for #{number}") from error
    login = (pr["user"] or {}).get("login", "")
    if not pr["merged_at"] or not re.fullmatch(r"[a-zA-Z0-9-]+", login):
        raise ValueError(f"Cannot verify the contributor for #{number}")
    return login


def render(release, day, article, changes, authors):
    title = f"{release.label}: {article.topic}"
    source = release.source_url('{{% param "releaseTag" %}}')
    link = "CHANGELOG" if release.changelog else "release notes"
    lines = [
        "---",
        f"releaseTag: {release.tag}",
        f"title: {json.dumps(title, ensure_ascii=False)}",
        f"date: {day}",
        f"summary: {json.dumps(article.summary, ensure_ascii=False)}",
        "shortcutDepth: 1",
        "---",
        "",
        article.introduction,
    ]
    if release.repo == ARCHIVE:
        lines.insert(2, f"releaseRepository: {release.repo}")
    for highlight in article.highlights:
        logins = dict.fromkeys(authors[n] for n in highlight.pull_requests(changes))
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
                f"See the [{link}]({source}) for the full list of changes."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def review_notes(release, article, changes, authors, model):
    source = f"[{release.label}]({release.project}/releases/tag/{release.tag})"
    if release.changelog:
        source += f" and its [versioned changelog]({release.source_url(release.tag)})"
    lines = [
        f"Drafted with {model} from {source}.",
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
            f"[#{n} by {authors[n]}]({release.project}/pull/{n})"
            for n in highlight.pull_requests(changes)
        )
        breaking = any(changes[i].breaking for i in highlight.change_ids)
        label = " (check breaking change)" if breaking else ""
        lines.append(f"- **{highlight.heading}**{label} — {links}")
    return "\n".join(lines) + "\n"


def draft(tag, *, preview=False, pr_body=None):
    release = feature(tag)
    if not release:
        raise ValueError(f"Expected a supported feature release tag, got {tag!r}")
    entry = github(f"{release.repo}/releases/tags/{release.tag}")
    if entry["tag_name"] != release.tag or not stable(entry):
        raise ValueError("Expected a published, stable release")
    day = published(entry)
    path = release.path(day)
    if not preview and (path.exists() or tag in announced()):
        raise ValueError(f"An article already exists for {tag}")

    notes = (
        changelog(release)
        if release.changelog
        else solver_notes(release, entry.get("body"))
    )
    # Bot, unmerged and missing PRs are removed before the paid request, not after it.
    changes, authors = credited(release, notes)
    article, model = write_copy(release, changes)
    post = render(release, day, article, changes, authors)
    if preview:
        print(post, end="")
        return

    if pr_body:
        with pr_body.open("x", encoding="utf-8") as review:
            review.write(review_notes(release, article, changes, authors, model))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        f.write(post)
    print(path.relative_to(ROOT))


def check_post(tag, filename):
    """Verify both new and recovered posts before opening a PR."""
    release = feature(tag)
    path = ROOT / filename
    fields = fields_of(path.read_text(encoding="utf-8"))
    if (
        not release
        or fields.get("releasetag") != release.tag
        or fields.get("releaserepository", UPSTREAM) != release.repo
        or not isinstance(fields.get("date"), date)
        or path != release.path(fields["date"])
        or not fields.get("title", "").startswith(release.label + ": ")
    ):
        raise ValueError(f"Article does not match {tag}")
    return f"Announce {release.label}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        "--check-auth",
        action="store_true",
        help="Check Anthropic access without generating a draft",
    )
    action.add_argument(
        "--draft", metavar="TAG", help="Write a new article and print its path"
    )
    action.add_argument(
        "--preview", metavar="TAG", help="Print a draft without changing the site"
    )
    action.add_argument(
        "--check-post",
        nargs=2,
        metavar=("TAG", "FILE"),
        help="Check a draft and print its PR title",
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
    if args.check_auth:
        with anthropic_client() as client:
            model = client.models.retrieve(release_model())
        print(f"Verified Anthropic access to {model.id}")
    elif args.check_post:
        print(check_post(*args.check_post))
    elif args.draft or args.preview:
        draft(
            args.draft or args.preview, preview=bool(args.preview), pr_body=args.pr_body
        )
    else:
        skip = set(re.split(r"[\s,]+", os.getenv("RELEASE_NEWS_SKIP", ""))) - {""}
        print(json.dumps(list(pending(args.since, skip))))


if __name__ == "__main__":
    try:
        main()
    except (
        OSError,
        ValueError,
        yaml.YAMLError,
        requests.RequestException,
        anthropic.AnthropicError,
    ) as error:
        sys.exit(f"Release news failed: {error}")
