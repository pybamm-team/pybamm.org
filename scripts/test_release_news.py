"""Offline tests for discovery, model boundaries and release announcement files."""

import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

import anthropic
import httpx2
import release_news as news
import requests
import yaml

TAG = "pybamm-v26.7.1.0"
CORE = news.feature(TAG)
SOLVER = "pybammsolvers-v0.14.0"
ZOO = "pybamm-model-zoo-v0.2.0"
NOTES = f"""## Breaking changes

- The default for `voltage as a state` changed. ([#5670]({news.PROJECT}/pull/5670))

## Features

- Parameter support. ([#5663]({news.PROJECT}/pull/5663))
"""
CHANGES = news.change_sources(NOTES, CORE.project)
EXPECTED_NOTES = [
    {
        "id": 1,
        "section": "Breaking changes",
        "breaking": True,
        "text": f"The default for `voltage as a state` changed. ([#5670]({news.PROJECT}/pull/5670))",
    },
    {
        "id": 2,
        "section": "Features",
        "breaking": False,
        "text": f"Parameter support. ([#5663]({news.PROJECT}/pull/5663))",
    },
]
LOG = f"""<!-- towncrier release notes start -->
# [v26.7.1.0]({news.PROJECT}/tree/{TAG}) - 2026-07-21
{NOTES}
# [v26.7.0.0]({news.PROJECT}/tree/pybamm-v26.7.0.0)
- Earlier version. ([#123]({news.PROJECT}/pull/123))
"""
COPY = {
    "topic": "Voltage accuracy during current pulses",
    "summary": "PyBaMM 26.7.1.0 restores a voltage default.",
    "introduction": "We have changed the default treatment of voltage.",
    "highlights": [
        {
            "heading": "Voltage during a pulse",
            "paragraph": "The `voltage as a state` option has a new default.",
            "change_ids": [1],
        }
    ],
}


def source_prs(notes, project):
    changes = news.change_sources(notes, project).values()
    return (
        {n for change in changes for n in change.pull_requests},
        {n for change in changes if change.breaking for n in change.pull_requests},
    )


def release(tag=TAG, **kwargs):
    return {
        "tag_name": tag,
        "draft": False,
        "prerelease": False,
        "published_at": "2026-07-22T07:30:00Z",
    } | kwargs


def merged(login="example"):
    return {"user": {"login": login}, "merged_at": "2026-07-20"}


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.news = root / "content/news"
        self.news.mkdir(parents=True)
        self.enterContext(patch.multiple(news, ROOT=root, NEWS=self.news))
        self.github = self.enterContext(patch.object(news, "github"))
        self.copy = self.enterContext(
            patch.object(news, "completion", return_value=json.dumps(COPY))
        )
        self.enterContext(patch.dict(os.environ, clear=True))

    def test_discovery_checks_all_pages_and_excludes_unsupported_tags(self):
        (self.news / "old.md").write_text('---\nreleaseTag: "v25.12.0"\n---\n')
        first = [release("unknown-v0.14.0")] * 100
        second = [
            release(t)
            for t in (
                "v25.12.0",
                "v26.3.1",
                "pybamm-v26.7.1.1",
                "pybamm-v26.7.1.0rc1",
                "pybamm-model-zoo-v26.7.1.0",
                "v26.6.1.0",
                TAG,
                TAG,
            )
        ]
        second += [
            release("v24.9.0", published_at="2024-09-03T00:00:00Z"),
            release("v26.3.0", draft=True),
            release("v26.4.0", prerelease=True),
        ]
        self.github.side_effect = [first, second, [{"state": "open"}], [], [], []]
        self.assertEqual(list(news.pending(date(2025, 1, 1))), [TAG])
        self.assertIn("page=2", self.github.call_args_list[1].args[0])
        self.assertIn(
            "head=pybamm-team:release-news/v26.6.1.0",
            self.github.call_args_list[2].args[0],
        )
        self.copy.assert_not_called()

    def test_package_discovery_keeps_semver_and_separates_repositories(self):
        old = "pybammsolvers-v0.2.0"
        main = [
            release(t)
            for t in (
                SOLVER,
                ZOO,
                ZOO,
                "pybammsolvers-v0.11.1",
                "pybamm-model-zoo-v0.1.1",
                "pybammsolvers-v0.14.0rc1",
                "pybamm-model-zoo-v0.1.0-beta",
                "v0.2.0",
                "pybammsolvers-v1.0.0",
                "pybamm-model-zoo-v1.0.0",
            )
        ]
        # The same bare tag exists in the old solver repo and PyBaMM itself.
        (self.news / "old.md").write_text("---\nreleaseTag: v0.2.0\n---\n")

        def api(path):
            if path.startswith(news.UPSTREAM + "/releases"):
                return main
            if path.startswith(news.ARCHIVE + "/releases"):
                return [release("v0.2.0"), release("v0.2.1")]
            return []

        self.github.side_effect = api
        expected = [SOLVER, ZOO, "pybammsolvers-v1.0.0", "pybamm-model-zoo-v1.0.0", old]
        self.assertEqual(list(news.pending(date(2025, 1, 1))), expected)
        self.copy.assert_not_called()

    def test_archive_is_skipped_after_backfill(self):
        with patch.object(news, "announced", return_value=set(news.ARCHIVED)):
            self.github.return_value = []
            self.assertEqual(list(news.pending(date(2025, 1, 1))), [])
        self.github.assert_called_once_with(
            f"{news.UPSTREAM}/releases?per_page=100&page=1"
        )

    def test_solver_sources_accept_prose_and_verified_short_references(self):
        solver = news.feature(SOLVER)
        self.github.side_effect = [{"pull_request": {"url": "verified"}}, {}]
        notes = news.solver_notes(
            solver, "## Breaking changes\n- A change (#42) and an issue (#43)"
        )
        entries, breaking = source_prs(notes, solver.project)
        self.assertEqual(entries, {42})
        self.assertEqual(breaking, {42})
        notes = news.solver_notes(solver, f"A change ([#42]({news.PROJECT}/pull/42)).")
        self.assertEqual(source_prs(notes, solver.project)[0], {42})

    def test_solver_headings_count_with_any_list_style_or_none(self):
        solver = news.feature(SOLVER)
        pr = f"{news.PROJECT}/pull"
        for body in (
            f"## Breaking changes\nDrops 3.10 ({pr}/42).\n\n## Features\nFaster ({pr}/43).",
            f"## Breaking changes\nDrops 3.10 ({pr}/42).\n## Features\n- Faster ({pr}/43).",
            f"Intro.\n#### Breaking changes\n- Drops 3.10 in {pr}/42\n#### Features\n- Faster in {pr}/43",
            f"### Breaking\n1. Drops 3.10 ({pr}/42)\n### Features\n+ Faster ({pr}/43)",
        ):
            with self.subTest(body=body):
                notes = news.solver_notes(solver, body)
                entries, breaking = source_prs(notes, solver.project)
                self.assertEqual((entries, breaking), ({42, 43}, {42}))
                self.assertNotIn("Intro", notes)
        self.github.assert_not_called()

    def test_deleted_or_mistyped_solver_reference_is_left_uncited(self):
        solver = news.feature(SOLVER)
        for status in (404, 410):
            with self.subTest(status=status):
                self.github.side_effect = [
                    requests.HTTPError(response=Mock(status_code=status)),
                    {"pull_request": {"url": "verified"}},
                ]
                notes = news.solver_notes(solver, "- Fix (#9) and change (#42)")
                self.assertEqual(
                    notes, f"- Fix (#9) and change ([#42]({news.PROJECT}/pull/42))"
                )
        self.github.side_effect = [requests.HTTPError(response=Mock(status_code=500))]
        with self.assertRaises(requests.HTTPError):
            news.solver_notes(solver, "- Fix (#9)")

    def test_mixed_solver_sections_verify_prose_and_drop_uncredited_changes(self):
        solver = news.feature(SOLVER)
        body = f"""## Breaking changes
Drops Python 3.10
({solver.project}/pull/42).

## Features
- Faster solves ({solver.project}/pull/43).
- No credit.
- Unmerged ({solver.project}/pull/44).
"""
        self.github.side_effect = [
            release(SOLVER, body=body),
            merged("alice"),
            merged("bob"),
            {"merged_at": None, "user": {"login": "carol"}},
        ]
        self.copy.return_value = json.dumps(
            COPY
            | {
                "summary": f"{solver.label} speeds up solves.",
                "highlights": [
                    {
                        "heading": "Speed",
                        "paragraph": "Solves are faster.",
                        "change_ids": [2],
                    }
                ],
            }
        )
        with self.assertRaisesRegex(ValueError, "breaking"):
            news.draft(SOLVER)
        self.assertEqual(
            [c.args[0] for c in self.github.call_args_list[1:]],
            [f"{solver.repo}/pulls/{n}" for n in (42, 43, 44)],
        )
        sent = self.copy.call_args.args[2]
        self.assertEqual(
            [(e["id"], e["breaking"]) for e in sent], [(1, True), (2, False)]
        )
        self.assertIn("Drops Python 3.10", sent[0]["text"])
        self.assertIn("Faster solves", sent[1]["text"])
        self.assertNotIn("No credit", str(sent))
        self.assertNotIn("Unmerged", str(sent))

    def test_zoo_changelog_is_scoped_to_one_tag(self):
        zoo = news.feature(ZOO)
        log = f"""## [Unreleased]
- Future ({news.PROJECT}/pull/123)
## [0.2.0] - 2026-11-25
### Added
- New model
  ([#5670]({news.PROJECT}/pull/5670))
## [0.1.1] - 2026-10-14
- Older model ({news.PROJECT}/pull/999)
"""
        self.github.return_value = log
        entries, _ = source_prs(news.changelog(zoo), zoo.project)
        self.assertEqual(entries, {5670})
        for bad in (
            log + log,
            log.replace("## [0.1.1]", "# v0.1.1"),
            log.replace("[0.2.0]", "[0.2.1]"),
        ):
            self.github.return_value = bad
            with self.assertRaisesRegex(ValueError, "CHANGELOG"):
                news.changelog(zoo)

    def test_solver_bullets_exclude_uncited_intros_and_duplicate_contributor_lists(
        self,
    ):
        body = (
            "For PyBaMM 26.12.0.0.\r\n## Features\r\n"
            f"* New feature in {news.PROJECT}/pull/123\r\n"
            f"## New Contributors\r\n* First change in {news.PROJECT}/pull/456"
        )
        self.assertEqual(
            news.solver_notes(news.feature(SOLVER), body),
            f"## Features\n- New feature in {news.PROJECT}/pull/123",
        )
        self.github.assert_not_called()

    def test_missing_or_foreign_solver_sources_stop_before_request(self):
        for body in (
            None,
            "",
            "Issue (#77)",
            f"- https://github.com/{news.ARCHIVE}/pull/5670",
        ):
            self.github.side_effect = [release(SOLVER, body=body), {}]
            with self.assertRaisesRegex(ValueError, "No pull requests"):
                news.draft(SOLVER)
        self.copy.assert_not_called()

    def test_package_drafts_use_own_release_sources_paths_and_credits(self):
        for key, label, repo, tag in (
            (SOLVER, "pybammsolvers 0.14.0", news.UPSTREAM, SOLVER),
            ("pybammsolvers-v0.2.0", "pybammsolvers 0.2.0", news.ARCHIVE, "v0.2.0"),
            (ZOO, "PyBaMM Model Zoo 0.2.0", news.UPSTREAM, ZOO),
        ):
            with self.subTest(key=key):
                pr = f"https://github.com/{repo}/pull/5670"
                item = f"The `voltage as a state` option changed. ({pr})"
                calls = [release(tag, body=f"* {item}")]
                if key == ZOO:
                    calls.append(f"## [0.2.0] - 2026-07-22\n### Added\n- {item}")
                calls.append({"user": {"login": "writer"}, "merged_at": "2026-07-22"})
                self.github.reset_mock()
                self.github.side_effect = calls
                self.copy.return_value = json.dumps(
                    COPY | {"summary": f"{label} restores a default."}
                )
                review = self.news.parent / (key + ".md")
                with redirect_stdout(io.StringIO()) as output:
                    news.draft(key, pr_body=review)
                filename = output.getvalue().strip()
                self.assertEqual(
                    filename, f"content/news/2026/07/22/{key.replace('-v', '-')}.md"
                )
                self.assertEqual(news.check_post(key, filename), f"Announce {label}")
                with self.assertRaises(ValueError):
                    news.check_post(TAG, filename)
                text = (news.ROOT / filename).read_text()
                self.assertIn(key, news.announced())
                self.assertEqual(news.release_tags(text), {key})
                self.assertIn(
                    f'title: "{label}: Voltage accuracy during current pulses"', text
                )
                self.assertIn(pr, review.read_text())
                self.assertIn(f"{repo}/releases/tag/{tag}", review.read_text())
                self.assertEqual(
                    self.github.call_args_list[0].args[0], f"{repo}/releases/tags/{tag}"
                )
                self.github.assert_called_with(f"{repo}/pulls/5670")
                if key == ZOO:
                    self.assertIn("packages/pybamm-model-zoo/CHANGELOG.md", text)
                    self.assertIn(
                        f"/contents/packages/pybamm-model-zoo/CHANGELOG.md?ref={tag}",
                        self.github.call_args_list[1].args[0],
                    )
                else:
                    self.assertIn(f"{repo}/releases/tag/", text)
                    self.assertNotIn("CHANGELOG.md", text)

    def test_missing_archive_stops_discovery(self):
        with (
            patch.object(news, "NEWS", self.news / "missing"),
            self.assertRaises(FileNotFoundError),
        ):
            list(news.pending(date(2025, 1, 1)))
        self.github.assert_not_called()

    def test_closed_draft_is_an_opt_out(self):
        self.github.side_effect = [[release()], [{"state": "closed"}], []]
        self.assertEqual(list(news.pending(date(2025, 1, 1))), [])
        self.assertIn("state=all", self.github.call_args_list[1].args[0])

    def test_open_announcement_on_another_branch_prevents_a_duplicate(self):
        self.github.side_effect = [
            [release()],
            [],
            [],
            [{"number": 12}],
            [
                {"filename": "README.md"},
                {"filename": "content/news/old.md", "status": "removed"},
                {"filename": "content/news/manual.md", "status": "added", "sha": "abc"},
            ],
            f'---\r\nreleaseTag: "{TAG}"\r\n---\r\nManual post.\r\n',
        ]
        self.assertEqual(list(news.pending(date(2025, 1, 1))), [])
        self.github.assert_called_with(f"{news.SITE}/git/blobs/abc", raw=True)
        self.copy.assert_not_called()

    def test_unreadable_post_in_an_open_pr_is_ignored_with_a_warning(self):
        other = "pybamm-v26.8.0.0"
        posts = {
            # The PR meant to announce TAG, with the unquoted colon README warns about.
            "colon": f"---\ntitle: PyBaMM 26.7.1.0: Voltage\nreleaseTag: {TAG}\n---\n",
            "list": "---\n- releaseTag\n---\n",
            "tags": "---\nreleaseTag: [a, b]\n---\n",
            "deep": "---\nreleaseTag: " + "[" * 5000 + "\n---\n",
            "flag": f"---\nyes: 1\nreleaseTag: {other}\n---\n",
        }
        bad = "content/news/x\n::error::y.md"

        def api(path, raw=False):
            if path.startswith(f"{news.UPSTREAM}/releases"):
                return [release(), release(other)]
            if path == f"{news.SITE}/pulls?per_page=100&page=1":
                return [{"number": 12}]
            if path.startswith(f"{news.SITE}/pulls/12/files"):
                files = [(f"content/news/{key}.md", key) for key in posts]
                return [
                    {"filename": name, "status": "added", "sha": sha}
                    for name, sha in [*files, (bad, "binary")]
                ]
            if path.endswith("/binary"):
                raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")
            if "/git/blobs/" in path:
                return posts[path.rpartition("/")[2]]
            return []

        self.github.side_effect = api
        with patch("sys.stderr", io.StringIO()) as errors:
            self.assertEqual(list(news.pending(date(2025, 1, 1))), [TAG])
        warnings = errors.getvalue().splitlines()
        # A list is not a release tag, so only four posts are unreadable.
        self.assertEqual(len(warnings), 4)
        for warning in warnings:
            self.assertTrue(warning.startswith("::warning::Ignoring "), warning)
        self.assertIn("#12", warnings[0])

    def test_skipped_releases_are_never_listed(self):
        other = "pybamm-v26.8.0.0"
        archived = sorted(news.ARCHIVED)
        os.environ["RELEASE_NEWS_SKIP"] = f" {TAG},{archived[0]}\n"
        self.github.side_effect = [[release(), release(other)], [], []]
        with (
            patch.object(news, "announced", return_value=set(archived[1:])),
            patch("sys.argv", ["release_news.py"]),
            redirect_stdout(io.StringIO()) as output,
        ):
            news.main()
        self.assertEqual(json.loads(output.getvalue()), [other])
        # Skipped solver releases also complete the archive backfill.
        self.assertNotIn(news.ARCHIVE, str(self.github.call_args_list))

    def test_repository_cutoff_can_be_overridden_on_the_command_line(self):
        os.environ["RELEASE_NEWS_SINCE"] = "2026-07-23"
        for args, expected in (([], []), (["--since", "2026-07-22"], [TAG])):
            self.github.side_effect = [[release()], [], [], []]
            with (
                patch("sys.argv", ["release_news.py", *args]),
                redirect_stdout(io.StringIO()) as output,
            ):
                news.main()
            self.assertEqual(json.loads(output.getvalue()), expected)

    def test_new_post_and_review_links_are_derived_from_github(self):
        self.github.side_effect = [release(), LOG, merged(), merged()]
        body = self.news.parent / "review.md"
        with redirect_stdout(io.StringIO()) as output:
            news.draft(TAG, pr_body=body)
        self.copy.assert_called_once_with(
            news.DEFAULT_MODEL, CORE.label, EXPECTED_NOTES
        )
        self.assertEqual(
            output.getvalue().strip(), "content/news/2026/07/22/pybamm-26.7.1.0.md"
        )
        text = (news.ROOT / output.getvalue().strip()).read_text()
        fields = yaml.safe_load(text.split("---")[1])
        self.assertEqual(fields["date"], date(2026, 7, 22))
        self.assertEqual(fields["releaseTag"], TAG)
        self.assertEqual(
            fields["title"], "PyBaMM 26.7.1.0: Voltage accuracy during current pulses"
        )
        self.assertIn("[example](https://github.com/example)", text)
        self.assertIn('/blob/{{% param "releaseTag" %}}/CHANGELOG.md', text)
        self.assertIn("/pull/5670", body.read_text())
        self.assertNotIn("/pull/123", body.read_text())

    def test_edited_article_is_never_regenerated(self):
        path = self.news / "renamed.md"
        path.write_text(f"---\nreleaseTag: {TAG}\n---\nEdits")
        self.github.return_value = release()
        with self.assertRaisesRegex(ValueError, "already exists"):
            news.draft(TAG)
        self.copy.assert_not_called()
        self.assertTrue(path.read_text().endswith("Edits"))

    def test_legacy_tag_preview_does_not_write(self):
        tag = "v25.12.0"
        self.copy.return_value = json.dumps(COPY).replace("26.7.1.0", "25.12")
        log = f"# [v25.12.0]({news.PROJECT}/tree/{tag})\n{NOTES}"
        self.github.side_effect = [release(tag), log, merged(), merged("contributor")]
        with redirect_stdout(io.StringIO()) as output:
            news.draft(tag, preview=True)
        fields = yaml.safe_load(output.getvalue().split("---")[1])
        self.assertEqual(
            fields["title"], "PyBaMM 25.12: Voltage accuracy during current pulses"
        )
        self.assertFalse(list(self.news.rglob("*.md")))

    def test_title_has_one_plain_topic(self):
        for topic in (
            "",
            "PyBaMM 26.7.1.0: Voltage accuracy",
            "x" * 59,
            "Voltage accuracy!",
            "Changes to `voltage as a state`",
            "A feature\ndraft: true",
            "{{% param version %}}",
        ):
            with self.subTest(topic=topic), self.assertRaisesRegex(ValueError, "title"):
                self.copy.return_value = json.dumps(COPY | {"topic": topic})
                news.write_copy(CORE, CHANGES)

    def test_title_preserves_quoted_text_in_front_matter(self):
        topic = 'The "voltage as a state" option'
        self.copy.return_value = json.dumps(COPY | {"topic": topic})
        article, _ = news.write_copy(CORE, CHANGES)
        text = news.render(CORE, date(2026, 7, 22), article, CHANGES, {5670: "example"})
        fields = yaml.safe_load(text.split("---")[1])
        self.assertEqual(fields["title"], f"{CORE.label}: {topic}")

    def test_bad_source_or_credit_cannot_create_an_article(self):
        self.github.side_effect = [release(), LOG.replace(TAG, "other")]
        with self.assertRaisesRegex(ValueError, "CHANGELOG"):
            news.draft(TAG)
        self.copy.assert_not_called()
        unmerged = {"user": {"login": "example"}, "merged_at": None}
        self.github.side_effect = [release(), LOG, unmerged, unmerged]
        with self.assertRaisesRegex(ValueError, "No pull requests"):
            news.draft(TAG)
        self.copy.assert_not_called()
        self.assertFalse(list(self.news.rglob("*.md")))

    def test_malformed_next_heading_stops_before_the_model_call(self):
        for header in ("## [v26.7.0.0]", "# v26.7.0.0", "[v26.7.0.0]", "# [26.7.0.0]"):
            self.github.side_effect = [release(), LOG.replace("# [v26.7.0.0]", header)]
            with (
                self.subTest(header=header),
                self.assertRaisesRegex(ValueError, "CHANGELOG"),
            ):
                news.draft(TAG)
        self.copy.assert_not_called()

    def test_wrapped_lines_starting_with_a_version_are_not_headings(self):
        wrapped = f"""## Features

- Raise the minimum PyBaMM version to
  26.10.1.0 ([#5999]({news.PROJECT}/pull/5999))
- Pin CasADi to
3.7.2 ([#6000]({news.PROJECT}/pull/6000))
"""
        self.github.return_value = LOG.replace(NOTES, wrapped)
        entries, _ = source_prs(news.changelog(CORE), CORE.project)
        self.assertEqual(entries, {5999, 6000})
        zoo = news.feature(ZOO)
        self.github.return_value = f"## [0.2.0] - 2026-11-25\n{wrapped}"
        entries, _ = source_prs(news.changelog(zoo), zoo.project)
        self.assertEqual(entries, {5999, 6000})

    def test_breaking_changes_are_found_under_any_heading_wording(self):
        pr = f"{news.PROJECT}/pull"
        for notes in (
            f"## Breaking changes\n\nThese affect saved models.\n\n- A ({pr}/1)",
            f"## Breaking change\n- A ({pr}/1)",
            f"### Breaking Changes 🛠\n- A ({pr}/1)",
            f"## Breaking changes\n### Solvers\n- A ({pr}/1)",
            f"## Features\n### ⚠️ Breaking\n- A ({pr}/1)\n### Other\n- B ({pr}/2)",
        ):
            with self.subTest(notes=notes):
                notes += f"\n## Features\n- B ({pr}/2)"
                entries, breaking = source_prs(notes, news.PROJECT)
                self.assertEqual((entries, breaking), ({1, 2}, {1}))
        # PyBaMM 25.12 put a top-level breaking heading after its other sections.
        notes = f"## Features\n- B ({pr}/2)\n# Breaking changes\n- A ({pr}/1)"
        self.assertEqual(source_prs(notes, news.PROJECT)[1], {1})
        for heading in ("## Non-breaking changes", "## Features"):
            notes = f"{heading}\n- A ({pr}/1)"
            self.assertEqual(source_prs(notes, news.PROJECT)[1], set())

    def test_draft_must_cover_a_breaking_change_after_prose(self):
        notes = NOTES.replace(
            "## Breaking changes\n",
            "## Breaking changes\n\nThese affect saved models.\n",
        )
        self.copy.return_value = json.dumps(
            COPY
            | {
                "highlights": [
                    {
                        "heading": "Parameter support",
                        "paragraph": "Parameters are supported.",
                        "change_ids": [2],
                    }
                ]
            }
        )
        with self.assertRaisesRegex(ValueError, "breaking"):
            news.write_copy(CORE, news.change_sources(notes, CORE.project))

    def test_changes_without_a_creditable_author_never_reach_the_model(self):
        pr = f"{news.PROJECT}/pull"
        # An issue linked as a PR, the merged fix, and a superseded PR in prose.
        mixed = f"- Step fix ([#5920]({pr}/5920), [#5923]({pr}/5923)). Supersedes {pr}/5417."
        bot = f"- Bump CasADi by @dependabot[bot] in {pr}/6200"
        missing = f"- Linked issue ([#6300]({pr}/6300))"
        notes = f"{NOTES}{mixed}\n{bot}\n## Breaking changes\n{missing}\n"
        not_found = requests.HTTPError(response=Mock(status_code=404))
        unmerged = {"user": {"login": "example"}, "merged_at": None}
        self.github.side_effect = [
            release(),
            LOG.replace(NOTES, notes),
            unmerged,  # 5417
            merged(),  # 5663
            merged(),  # 5670
            not_found,  # 5920
            merged(),  # 5923
            merged("dependabot[bot]"),  # 6200
            not_found,  # 6300
        ]
        with redirect_stdout(io.StringIO()):
            news.draft(TAG)
        changes = self.copy.call_args.args[2]
        sent = "\n".join(c["text"] for c in changes)
        self.assertIn("Step fix (#5920, [#5923]", sent)
        self.assertIn("Supersedes #5417.", sent)
        self.assertNotIn("6200", sent)
        self.assertNotIn("6300", sent)
        self.assertEqual(changes[:2], EXPECTED_NOTES)
        self.assertEqual(len(changes), 3)
        self.assertFalse(changes[2]["breaking"])
        self.github.side_effect = [
            release(),
            LOG,
            requests.HTTPError(response=Mock(status_code=500)),
        ]
        with self.assertRaises(requests.HTTPError):
            news.draft(TAG, preview=True)

    def test_formatting_errors_identify_the_field_without_logging_the_draft(self):
        article = news.Article.model_validate(COPY)
        highlight = article.highlights[0]
        for obj, field, text in (
            (article, "summary", "PyBaMM 26.7.1.0 restores `voltage as a state`."),
            (highlight, "heading", "`voltage as a state` returns to false"),
            (highlight, "paragraph", "The voltage default changed (#5670)."),
        ):
            with self.subTest(field=field), patch.object(obj, field, text):
                with self.assertRaisesRegex(ValueError, field) as error:
                    news.validate(article, CORE, CHANGES)
                self.assertNotIn(text, str(error.exception))

    def test_feature_and_breaking_change_from_one_pr_are_distinct_sources(self):
        pr = f"{news.PROJECT}/pull/6224"
        notes = f"""## Breaking changes
- Pouch models now use `FiniteVolumeUnstructured` by default ({pr}).
## Features
- Plot meshes with `plot_3d_heatmap` ({pr}).
"""
        self.github.return_value = merged("alice")
        changes, authors = news.credited(CORE, notes)
        self.github.assert_called_once_with(f"{CORE.repo}/pulls/6224")
        article = news.Article.model_validate(COPY)
        highlight = article.highlights[0]
        highlight.change_ids = [2]
        highlight.paragraph = "Use `plot_3d_heatmap` to plot a mesh."
        with self.assertRaisesRegex(ValueError, "breaking"):
            news.validate(article, CORE, changes)
        highlight.change_ids = [1]
        with self.assertRaisesRegex(ValueError, "Inline code"):
            news.validate(article, CORE, changes)
        highlight.change_ids = [1, 2]
        highlight.paragraph = "Pouch models now use `FiniteVolumeUnstructured`. Plot them with `plot_3d_heatmap`."
        news.validate(article, CORE, changes)
        review = news.review_notes(CORE, article, changes, authors, "model")
        self.assertEqual(review.count(pr), 1)
        self.assertIn("check breaking change", review)
        post = news.render(CORE, date(2026, 7, 22), article, changes, authors)
        self.assertEqual(post.count("[alice]"), 1)

    def test_one_change_credits_only_its_verified_pull_requests(self):
        pr = f"{CORE.project}/pull"
        notes = f"- One change ({pr}/12, {pr}/13, {pr}/14)."
        self.github.side_effect = [
            merged("alice"),
            merged("dependabot[bot]"),
            merged("bob"),
        ]
        changes, authors = news.credited(CORE, notes)
        self.assertEqual(changes[1].pull_requests, (12, 14))
        self.assertNotIn(f"{pr}/13", changes[1].text)
        article = news.Article.model_validate(COPY)
        review = news.review_notes(CORE, article, changes, authors, "model")
        self.assertIn("[#12 by alice]", review)
        self.assertIn("[#14 by bob]", review)
        self.assertNotIn("#13", review)
        post = news.render(CORE, date(2026, 7, 22), article, changes, authors)
        self.assertIn("[alice]", post)
        self.assertIn("[bob]", post)
        self.assertNotIn("dependabot", post)

    def test_only_exact_api_names_and_options_can_be_quoted(self):
        news.check_text(
            COPY["highlights"][0]["paragraph"], 100, sources=NOTES.replace("`", '"')
        )
        sources = (
            NOTES + " Use `pybamm.BaseModel` or `pybamm.BaseModel.from_json(old_file)`."
        )
        news.check_text("Use `pybamm.BaseModel`.", 100, sources=sources)
        for span in ("state", "pull/5670", "pybamm.BaseModel.from_json(old_file)"):
            with self.subTest(span=span), self.assertRaises(ValueError):
                news.check_text(f"Use `{span}`.", 100, sources=sources)

    def test_quoted_options_must_match_the_cited_entry(self):
        source = '`"heat of mixing"` now defaults to `"true"`.'
        news.check_text('The `"heat of mixing"` option changed.', 100, sources=source)
        for span in ('"mixing"', '"false"', '"heat of mixing": "true"'):
            with self.subTest(span=span), self.assertRaises(ValueError):
                news.check_text(f"Use `{span}`.", 100, sources=source)

    def test_can_quote_option_and_value_separately_from_a_setting(self):
        source = 'To restore the old default pass `"heat of mixing": "false"`.'
        news.check_text('Set `"heat of mixing"` to `"false"`.', 100, sources=source)
        for span in ('"heat of mixing": "false"', '"true"', '"mixing"'):
            with self.subTest(span=span), self.assertRaises(ValueError):
                news.check_text(f"Use `{span}`.", 100, sources=source)

    def test_keyword_name_comes_from_a_cited_string_assignment(self):
        source = 'Use `on_failure="warn"` or `"ignore"`.'
        news.check_text('Set `on_failure` to `"warn"`.', 100, sources=source)
        for span in ("failure", "on_success", '"stop"', 'on_failure="warn"'):
            with self.subTest(span=span), self.assertRaises(ValueError):
                news.check_text(f"Use `{span}`.", 100, sources=source)

    def test_method_names_keep_their_namespace_and_omit_arguments(self):
        source = "Use `Simulation.build()` or `pybamm.BaseModel.from_json(old_file).to_json(new_file)`."
        news.check_text("Use `Simulation.build`.", 100, sources=source)
        news.check_text("Use `pybamm.BaseModel.from_json`.", 100, sources=source)
        for span in (
            "build",
            "Simulation.build()",
            "Other.build",
            "old_file",
            "from_json",
            "pybamm.BaseModel.from_json(old_file)",
        ):
            with self.subTest(span=span), self.assertRaises(ValueError):
                news.check_text(f"Use `{span}`.", 100, sources=source)

    def test_version_constraints_are_only_allowed_as_exact_inline_code(self):
        source = "Require `pybamm>=26.10.1`. Omit `zoo-<slug>` and `<script>`."
        news.check_text("Requires `pybamm>=26.10.1`.", 100, sources=source)
        for text in (
            "pybamm>=26.10.1",
            "`pybamm>=26.11.0`",
            "`zoo-<slug>`",
            "`<script>`",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                news.check_text(text, 100, sources=source)

    def test_units_must_be_present_in_the_cited_change(self):
        source = "The same change applies to `[W.m-3]`."
        news.check_text("Heat in `[W.m-3]`.", 100, sources=source)
        for text in ("Heat in `[W.m-2]`.", "Heat in [W.m-3]."):
            with self.subTest(text=text), self.assertRaises(ValueError):
                news.check_text(text, 100, sources=source)

    def test_package_extras_must_be_copied_in_full(self):
        source = "Included in `pybamm[all]`."
        news.check_text("Install `pybamm[all]`.", 100, sources=source)
        for span in ("all", "pybamm[fem]"):
            with self.subTest(span=span), self.assertRaises(ValueError):
                news.check_text(f"Install `{span}`.", 100, sources=source)

    def test_boolean_options_must_match_the_cited_entry(self):
        source = "Use `strict=True`. Do not use `strict=check()` or `strict=1`."
        news.check_text("Use `strict=True`.", 100, sources=source)
        for span in ("strict=False", "strict=check()", "strict=1", "other=True"):
            with self.subTest(span=span), self.assertRaises(ValueError):
                news.check_text(f"Use `{span}`.", 100, sources=source)

    def test_rejects_invented_references_unsafe_markup_and_missing_breaking_changes(
        self,
    ):
        for change in (
            {"change_ids": [123]},
            {"change_ids": [5670]},
            {"change_ids": [1, 1]},
            {"change_ids": [0]},
            {"change_ids": []},
            {"change_ids": [2], "paragraph": "Some features."},
            {"paragraph": "Use `invented_option`."},
            {"heading": "Title\n---\ndraft: false"},
            {"paragraph": "[link](https://example.org)"},
            {"paragraph": "<script>"},
            {"paragraph": '{{% include-html "file" %}}'},
            {"paragraph": "```python"},
            {"paragraph": "~~~python"},
            {"author": "made-up"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                article = news.Article.model_validate(
                    COPY | {"highlights": [COPY["highlights"][0] | change]}
                )
                news.validate(article, CORE, CHANGES)


class RecoveryTests(unittest.TestCase):
    def test_only_an_unchanged_draft_is_restored_for_site_checks(self):
        for tag in (TAG, SOLVER, ZOO, "pybammsolvers-v0.8.0"):
            with self.subTest(tag=tag):
                self.check_recovery(tag)

    def check_recovery(self, tag):
        release = news.feature(tag)
        workflow = news.ROOT / ".github/workflows/release-news.yml"
        steps = yaml.safe_load(workflow.read_text())["jobs"]["draft"]["steps"]
        recover = next(step for step in steps if step.get("id") == "branch")
        checks = next(step for step in steps if "check_site.py" in step.get("run", ""))
        self.assertNotIn("if", checks)

        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        branch = f"release-news/{tag}"
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(root),
            "RUNNER_TEMP": str(root),
            "GITHUB_OUTPUT": str(root / "out"),
            "BRANCH": branch,
            "TAG": tag,
        }

        def run(*args):
            return subprocess.run(
                args, cwd=root, env=env, check=True, text=True, capture_output=True
            ).stdout.strip()

        run("git", "init")
        run("git", "config", "user.name", "Test")
        run("git", "config", "user.email", "test@example.org")
        run("git", "commit", "--allow-empty", "-m", "base")
        day = date(2026, 7, 22)
        article = root / release.path(day).relative_to(news.ROOT)
        article.parent.mkdir(parents=True)
        original = news.render(
            release, day, news.Article.model_validate(COPY), CHANGES, {5670: "author"}
        )
        article.write_text(original)
        run("git", "add", str(article))
        subject = f"Draft release announcement for {tag} ({run('git', 'write-tree')})"
        for text in (original + " with edits", original):
            article.write_text(text)
            run("git", "add", str(article))
            commit = run(
                "git",
                "commit-tree",
                run("git", "write-tree"),
                "-p",
                "HEAD",
                "-m",
                subject,
                "-m",
                "Sources",
            )
            run("git", "update-ref", f"refs/remotes/origin/{branch}", commit)
            run("git", "restore", "--staged", str(article))
            article.unlink()
            if text != original:
                with self.assertRaises(subprocess.CalledProcessError):
                    run("bash", "-e", "-c", recover["run"])
                self.assertFalse(article.exists())
            else:
                run("bash", "-e", "-c", recover["run"])
                self.assertEqual(article.read_text(), original)
                with patch.multiple(news, ROOT=root, NEWS=root / "content/news"):
                    self.assertEqual(
                        news.check_post(tag, article.relative_to(root)),
                        f"Announce {release.label}",
                    )
                self.assertEqual((root / "review.md").read_text().strip(), "Sources")
                self.assertEqual(
                    (root / "out").read_text().splitlines(),
                    [f"file={article.relative_to(root)}", f"commit={commit}"],
                )


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        workflow = news.ROOT / ".github/workflows/release-news.yml"
        self.jobs = yaml.safe_load(workflow.read_text())["jobs"]

    def test_identity_and_write_access_are_never_in_one_job(self):
        writers = []
        for name, job in self.jobs.items():
            permissions = dict(job.get("permissions", {}))
            identity = permissions.pop("id-token", None) == "write"
            if "write" in permissions.values():
                writers.append(name)
                self.assertFalse(identity, name)
                code = "\n".join(
                    s.get("uses", "") + s.get("run", "") for s in job["steps"]
                )
                self.assertNotRegex(code, r"\b(?:uv|hugo|python)\b|scripts/", name)
        self.assertEqual(writers, ["publish"])

    def test_release_script_always_runs_from_its_lock(self):
        runs = [
            s["run"] for job in self.jobs.values() for s in job["steps"] if "run" in s
        ]
        runs.append((news.ROOT / "scripts/release_news_oidc.sh").read_text())
        calls = re.findall(r"\buv run\b.*", "\n".join(runs))
        self.assertEqual(len(calls), 3)
        for call in calls:
            self.assertIn("uv run --locked scripts/release_news.py", call)

    def test_publish_pushes_only_a_checked_article_that_the_next_run_recovers(self):
        publish = next(s for s in self.jobs["publish"]["steps"] if "run" in s)
        recover = next(
            s for s in self.jobs["draft"]["steps"] if s.get("id") == "branch"
        )
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        branch = f"release-news/{TAG}"
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(root),
            "GITHUB_REPOSITORY": news.SITE,
            "GITHUB_REPOSITORY_OWNER": "pybamm-team",
            "TAG": TAG,
            "BRANCH": branch,
        }

        def run(cwd, *args, **extra):
            return subprocess.run(
                args,
                cwd=cwd,
                env=env | extra,
                check=False,
                text=True,
                capture_output=True,
            )

        origin = root / "origin.git"
        run(root, "git", "init", "-q", "-b", "main", "base")
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.org"]
        run(
            root / "base",
            "git",
            *identity,
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "base",
        )
        run(root, "git", "clone", "-q", "--bare", "base", str(origin))

        def publish_with(name, prs=0, **files):
            # Stub gh, which reports `prs` existing PRs, but push to the local origin.
            temp = root / name
            (temp / "checked").mkdir(parents=True)
            for key, text in files.items():
                (temp / "checked" / key).write_text(text)
            run(root, "git", "clone", "-q", str(origin), f"{name}-work")
            stub = (
                'gh() { echo "$*" >> "$RUNNER_TEMP/gh"; '
                'if [[ $1 == api ]]; then echo "$PRS"; fi; }\n'
            )
            result = run(
                root / f"{name}-work",
                "bash",
                "-e",
                "-c",
                stub + publish["run"],
                RUNNER_TEMP=str(temp),
                PRS=str(prs),
            )
            log = temp / "gh"
            return result, log.read_text().splitlines() if log.exists() else []

        def tip():
            ref = f"refs/heads/{branch}"
            return run(origin, "git", "rev-parse", "-q", "--verify", ref).stdout

        day = date(2026, 7, 22)
        article = str(CORE.path(day).relative_to(news.ROOT))
        original = news.render(
            CORE, day, news.Article.model_validate(COPY), CHANGES, {5670: "author"}
        )
        checked = {
            "article.md": original,
            "review.md": "Sources\n",
            "path": f"{article}\n",
            "title": f"Announce {CORE.label}\n",
            "commit": "\n",
        }
        lookup = f"api repos/{news.SITE}/pulls?state=all&head=pybamm-team:{branch} --jq length"

        def created(name):
            return (
                f"pr create --draft --base main --head {branch} "
                f"--title Announce {CORE.label} "
                f"--body-file {root}/{name}/checked/review.md"
            )

        result, gh = publish_with("failed")
        self.assertEqual((result.returncode, gh), (0, []))
        result, gh = publish_with("foreign", **checked | {"path": "netlify.toml\n"})
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(gh, [])
        self.assertFalse(tip())

        result, gh = publish_with("new", **checked)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(gh, ["auth setup-git", lookup, created("new")])
        pushed = tip()
        self.assertTrue(pushed)

        # Re-running a publish job reuses its pushed branch and any PR from it.
        result, gh = publish_with("again", **checked)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(gh, ["auth setup-git", lookup, created("again")])
        result, gh = publish_with("opened", prs=1, **checked)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(gh, ["auth setup-git", lookup])
        edited = checked | {"article.md": original + "Edits\n"}
        result, gh = publish_with("edited", **edited)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("other edits", result.stdout)
        self.assertEqual(gh, ["auth setup-git"])
        self.assertEqual(tip(), pushed)

        # If opening the PR fails, the next run restores the pushed article.
        run(root, "git", "clone", "-q", str(origin), "next")
        result = run(
            root / "next",
            "bash",
            "-e",
            "-c",
            recover["run"],
            RUNNER_TEMP=str(root),
            GITHUB_OUTPUT=str(root / "out"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((root / "next" / article).read_text(), original)
        outputs = dict(
            line.split("=", 1) for line in (root / "out").read_text().splitlines()
        )
        self.assertEqual(outputs["commit"], pushed.strip())
        recovered = checked | {"commit": outputs["commit"] + "\n"}
        result, gh = publish_with("resume", **recovered)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(gh, ["auth setup-git", lookup, created("resume")])
        self.assertEqual(tip(), pushed)

        # Another push between the site check and a retry invalidates the review.
        work = root / "new-work"
        (work / article).write_text(original + "Manual edit\n")
        result = run(work, "git", *identity, "commit", "-am", "Manual edit")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = run(work, "git", "push", "origin", f"HEAD:refs/heads/{branch}")
        self.assertEqual(result.returncode, 0, result.stderr)
        edited_tip = tip()
        self.assertNotEqual(edited_tip, pushed)
        result, gh = publish_with("stale", **recovered)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("changed", result.stdout)
        self.assertEqual(gh, ["auth setup-git", lookup])
        self.assertEqual(tip(), edited_tip)


class ActionsIdentityTests(unittest.TestCase):
    def test_identity_is_temporary_and_never_falls_back_to_a_key(self):
        # Stub both network clients but run the actual token handling and cleanup.
        script = """
        curl() {
            [[ "$*" == *'&audience=https://api.anthropic.com'* ]] || return 1
            printf '%s' "$RESPONSE"
        }
        uv() {
            test "$*" = "run --locked scripts/release_news.py --check-auth"
            test -z "${ANTHROPIC_API_KEY:-}${ACTIONS_ID_TOKEN_REQUEST_TOKEN:-}"
            test "$(cat "$ANTHROPIC_IDENTITY_TOKEN_FILE")" = "github.fixture.jwt"
            echo checked
            return "$RESULT"
        }
        source scripts/release_news_oidc.sh --check-auth
        """
        with tempfile.TemporaryDirectory() as root:
            env = {
                "PATH": os.environ["PATH"],
                "RUNNER_TEMP": root,
                "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "request-token",
                "ACTIONS_ID_TOKEN_REQUEST_URL": "https://example.org/?version=1",
                "ANTHROPIC_FEDERATION_RULE_ID": "rule",
                "ANTHROPIC_ORGANIZATION_ID": "org",
                "ANTHROPIC_WORKSPACE_ID": "workspace",
                "ANTHROPIC_API_KEY": "unused",
            }
            for token, result in (
                ("github.fixture.jwt", 0),
                ("github.fixture.jwt", 1),
                (None, 0),
            ):
                with self.subTest(token=token, result=result):
                    run = subprocess.run(
                        ["bash", "-c", script],
                        cwd=news.ROOT,
                        check=False,
                        env=env
                        | {
                            "RESPONSE": json.dumps({"value": token}),
                            "RESULT": str(result),
                        },
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(
                        run.returncode == 0, bool(token) and result == 0, run.stderr
                    )
                    self.assertEqual(run.stdout.strip(), "checked" if token else "")
                    self.assertNotIn("github.fixture.jwt", run.stderr)
                    self.assertEqual(list(Path(root).iterdir()), [])


class AnthropicTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(
            patch.dict(
                os.environ,
                {"ANTHROPIC_API_KEY": "fixture", "HOME": str(self.root)},
                clear=True,
            )
        )
        # Exercise the real SDK, including its separate token exchange client.
        self.send = self.enterContext(
            patch.object(httpx2.HTTPTransport, "handle_request")
        )
        self.message = {
            "id": "msg_fixture",
            "type": "message",
            "role": "assistant",
            "model": news.DEFAULT_MODEL,
            "stop_reason": "end_turn",
            "content": [{"type": "text", "text": json.dumps(COPY)}],
            "usage": {"input_tokens": 200, "output_tokens": 100},
        }
        self.send.side_effect = lambda request: httpx2.Response(200, json=self.message)

    def use_federation(self):
        del os.environ["ANTHROPIC_API_KEY"]
        token = self.root / "identity"
        token.write_text("github.fixture.jwt\n")
        os.environ.update(
            ANTHROPIC_FEDERATION_RULE_ID="fdrl_fixture",
            ANTHROPIC_ORGANIZATION_ID="00000000-0000-0000-0000-000000000001",
            ANTHROPIC_WORKSPACE_ID="wrkspc_fixture",
            ANTHROPIC_IDENTITY_TOKEN_FILE=str(token),
        )
        return httpx2.Response(
            200,
            json={
                "access_token": "short-lived",
                "expires_in": 600,
                "token_type": "Bearer",
            },
        )

    def test_federation_exchanges_github_identity_before_drafting(self):
        self.send.side_effect = [
            self.use_federation(),
            httpx2.Response(200, json=self.message),
        ]
        article, _ = news.write_copy(CORE, CHANGES)
        self.assertEqual(article.model_dump(), COPY)
        exchange, draft = [call.args[0] for call in self.send.call_args_list]
        self.assertEqual(str(exchange.url), "https://api.anthropic.com/v1/oauth/token")
        body = json.loads(exchange.content)
        self.assertEqual(body["assertion"], "github.fixture.jwt")
        self.assertEqual(body["federation_rule_id"], "fdrl_fixture")
        self.assertEqual(
            body["organization_id"], os.environ["ANTHROPIC_ORGANIZATION_ID"]
        )
        self.assertEqual(body["workspace_id"], "wrkspc_fixture")
        self.assertEqual(draft.url.path, "/v1/messages")
        self.assertEqual(draft.headers["authorization"], "Bearer short-lived")
        self.assertNotIn("x-api-key", draft.headers)
        self.assertNotIn(b"github.fixture.jwt", draft.content)

    def test_check_auth_only_exchanges_and_reads_model_metadata(self):
        self.send.side_effect = [
            self.use_federation(),
            httpx2.Response(200, json={"id": news.DEFAULT_MODEL, "type": "model"}),
        ]
        with (
            patch("sys.argv", ["release_news.py", "--check-auth"]),
            redirect_stdout(io.StringIO()) as output,
        ):
            news.main()
        self.assertIn(news.DEFAULT_MODEL, output.getvalue())
        exchange, lookup = [call.args[0] for call in self.send.call_args_list]
        self.assertEqual(exchange.url.path, "/v1/oauth/token")
        self.assertEqual(lookup.method, "GET")
        self.assertEqual(lookup.url.path, f"/v1/models/{news.DEFAULT_MODEL}")
        self.assertEqual(lookup.headers["authorization"], "Bearer short-lived")

    def test_failed_exchange_stops_before_drafting(self):
        self.use_federation()
        self.send.side_effect = lambda request: httpx2.Response(
            401, json={"error": "invalid_grant"}
        )
        with self.assertRaises(anthropic.WorkloadIdentityError):
            news.write_copy(CORE, CHANGES)
        self.assertEqual(
            {call.args[0].url.path for call in self.send.call_args_list},
            {"/v1/oauth/token"},
        )

    def test_default_sends_one_structured_message_to_anthropic(self):
        article, model = news.write_copy(CORE, CHANGES)
        self.assertEqual(article.model_dump(), COPY)
        self.assertEqual(model, "claude-haiku-5-5")
        self.send.assert_called_once()
        request = self.send.call_args.args[0]
        self.assertEqual(str(request.url), "https://api.anthropic.com/v1/messages")
        self.assertEqual(request.headers["authorization"], "Bearer fixture")
        payload = json.loads(request.content)
        self.assertEqual(payload["model"], model)
        self.assertEqual(payload["max_tokens"], 6000)
        prompt = Path(__file__).with_name("release_news_prompt.md").read_text()
        self.assertEqual(payload["system"], prompt)
        (message,) = payload["messages"]
        self.assertEqual(message["role"], "user")
        self.assertEqual(
            json.loads(message["content"]),
            {"release": CORE.label, "notes": EXPECTED_NOTES},
        )
        output = payload["output_config"]["format"]
        self.assertEqual(output["type"], "json_schema")
        schema = output["schema"]
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(schema["properties"]["highlights"]["minItems"], 1)
        self.assertNotIn("maxItems", schema["properties"]["highlights"])
        self.assertNotIn(
            "maxItems", schema["$defs"]["Highlight"]["properties"]["change_ids"]
        )

    def test_array_limits_still_apply_locally(self):
        highlight = COPY["highlights"][0]
        for highlights in (
            [],
            [highlight] * 5,
            [highlight | {"change_ids": [1, 2, 3, 4]}],
        ):
            with self.subTest(highlights=highlights), self.assertRaises(ValueError):
                news.Article.model_validate(COPY | {"highlights": highlights})

    def test_empty_actions_variable_uses_the_default_model(self):
        os.environ["RELEASE_NEWS_MODEL"] = ""
        news.write_copy(CORE, CHANGES)
        self.assertEqual(
            json.loads(self.send.call_args.args[0].content)["model"], news.DEFAULT_MODEL
        )

    def test_configured_claude_model(self):
        os.environ["RELEASE_NEWS_MODEL"] = "claude-sonnet-4-6"
        _, model = news.write_copy(CORE, CHANGES)
        self.assertEqual(model, "claude-sonnet-4-6")
        self.assertEqual(
            json.loads(self.send.call_args.args[0].content)["model"], model
        )

    def test_invalid_model_fails_before_request(self):
        os.environ["RELEASE_NEWS_MODEL"] = "vendor/model"
        with self.assertRaisesRegex(ValueError, "RELEASE_NEWS_MODEL"):
            news.write_copy(CORE, CHANGES)
        self.send.assert_not_called()

    def test_missing_key_fails_before_request(self):
        del os.environ["ANTHROPIC_API_KEY"]
        with self.assertRaisesRegex(ValueError, "ANTHROPIC_API_KEY"):
            news.write_copy(CORE, CHANGES)
        self.send.assert_not_called()

    def test_timeout_stops_after_one_request(self):
        self.send.side_effect = httpx2.ReadTimeout("timeout")
        with self.assertRaises(anthropic.APITimeoutError):
            news.write_copy(CORE, CHANGES)
        self.send.assert_called_once()

    def test_http_error_stops_before_parsing_a_draft(self):
        self.send.side_effect = [httpx2.Response(503, json={"error": "unavailable"})]
        with self.assertRaises(anthropic.APIStatusError):
            news.write_copy(CORE, CHANGES)
        self.send.assert_called_once()

    def test_redirect_is_not_followed(self):
        self.send.side_effect = [
            httpx2.Response(307, headers={"location": "https://example.org/"})
        ]
        with self.assertRaises(anthropic.APIStatusError):
            news.write_copy(CORE, CHANGES)
        self.send.assert_called_once()

    def test_invalid_draft_stops_after_one_request(self):
        wrong = json.dumps(
            COPY | {"summary": "PyBaMM 26.7.0.0 changes voltage handling."}
        )
        with patch.object(news, "completion", return_value=wrong) as call:
            with self.assertRaisesRegex(ValueError, "release version"):
                news.write_copy(CORE, CHANGES)
            call.assert_called_once_with(news.DEFAULT_MODEL, CORE.label, EXPECTED_NOTES)

    def test_thinking_before_the_article_is_ignored(self):
        self.message["content"].insert(0, {"type": "thinking", "thinking": ""})
        article, _ = news.write_copy(CORE, CHANGES)
        self.assertEqual(article.model_dump(), COPY)

    def test_only_completed_turns_are_accepted_even_with_valid_json(self):
        for reason in ("max_tokens", "refusal", "pause_turn", None):
            self.message["stop_reason"] = reason
            with (
                self.subTest(reason=reason),
                self.assertRaisesRegex(ValueError, "Anthropic"),
            ):
                news.write_copy(CORE, CHANGES)

    def test_missing_or_ambiguous_draft_is_rejected(self):
        for content in (
            None,
            [],
            [None],
            [{"type": "thinking"}],
            [{"type": "text", "text": ""}],
            [{"type": "text", "text": COPY}],
            self.message["content"] * 2,
        ):
            self.message["content"] = content
            with (
                self.subTest(content=content),
                self.assertRaisesRegex(ValueError, "Anthropic"),
            ):
                news.write_copy(CORE, CHANGES)


if __name__ == "__main__":
    unittest.main()
