# /// script
# requires-python = ">=3.11"
# dependencies = ["pydantic>=2.11,<3", "PyYAML>=6,<7", "requests>=2.32,<3"]
# ///
"""Offline tests for discovery, model boundaries and release announcement files."""

import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

import release_news as news
import requests
import yaml

TAG = "pybamm-v26.7.1.0"
NOTES = f"""## Breaking changes

- The default for `voltage as a state` changed. ([#5670]({news.PROJECT}/pull/5670))

## Features

- Parameter support. ([#5663]({news.PROJECT}/pull/5663))
"""
LOG = f"""<!-- towncrier release notes start -->
# [v26.7.1.0]({news.PROJECT}/tree/{TAG}) - 2026-07-21
{NOTES}
# [v26.7.0.0]({news.PROJECT}/tree/pybamm-v26.7.0.0)
- Earlier version. ([#123]({news.PROJECT}/pull/123))
"""
COPY = {
    "title": "PyBaMM 26.7.1.0 restores the previous voltage default",
    "summary": "PyBaMM 26.7.1.0 restores a voltage default.",
    "introduction": "We have changed the default treatment of voltage.",
    "highlights": [
        {
            "heading": "Voltage during a pulse",
            "paragraph": "The `voltage as a state` option has a new default.",
            "pull_requests": [5670],
        }
    ],
}


def release(tag=TAG, **kwargs):
    return {
        "tag_name": tag,
        "draft": False,
        "prerelease": False,
        "published_at": "2026-07-22T07:30:00Z",
    } | kwargs


def response(data):
    result = Mock()
    result.json.return_value = data
    return result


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
        self.enterContext(
            patch.dict(os.environ, {"OPENROUTER_API_KEY": "fixture"}, clear=True)
        )

    def test_discovery_checks_all_pages_and_excludes_other_packages(self):
        (self.news / "old.md").write_text('---\nreleaseTag: "v25.12.0"\n---\n')
        first = [release("pybammsolvers-v0.14.0")] * 100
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
        self.github.side_effect = [first, second, [{"state": "open"}], [], []]
        self.assertEqual(list(news.pending(date(2025, 1, 1))), [TAG])
        self.assertIn("page=2", self.github.call_args_list[1].args[0])
        self.assertIn(
            "head=pybamm-team:release-news/v26.6.1.0",
            self.github.call_args_list[2].args[0],
        )
        self.copy.assert_not_called()

    def test_missing_archive_stops_discovery(self):
        with (
            patch.object(news, "NEWS", self.news / "missing"),
            self.assertRaises(FileNotFoundError),
        ):
            list(news.pending(date(2025, 1, 1)))
        self.github.assert_not_called()

    def test_closed_draft_is_an_opt_out(self):
        self.github.side_effect = [[release()], [{"state": "closed"}]]
        self.assertEqual(list(news.pending(date(2025, 1, 1))), [])
        self.assertIn("state=all", self.github.call_args.args[0])

    def test_open_announcement_on_another_branch_prevents_a_duplicate(self):
        self.github.side_effect = [
            [release()],
            [],
            [{"number": 12}],
            [
                {"filename": "README.md"},
                {"filename": "content/news/old.md", "status": "removed"},
                {"filename": "content/news/manual.md", "status": "added", "sha": "abc"},
            ],
            f'---\nreleaseTag: "{TAG}"\n---\n',
        ]
        self.assertEqual(list(news.pending(date(2025, 1, 1))), [])
        self.github.assert_called_with(f"{news.SITE}/git/blobs/abc", raw=True)
        self.copy.assert_not_called()

    def test_repository_cutoff_can_be_overridden_on_the_command_line(self):
        os.environ["RELEASE_NEWS_SINCE"] = "2026-07-23"
        for args, expected in (([], []), (["--since", "2026-07-22"], [TAG])):
            self.github.side_effect = [[release()], [], []]
            with (
                patch("sys.argv", ["release_news.py", *args]),
                redirect_stdout(io.StringIO()) as output,
            ):
                news.main()
            self.assertEqual(json.loads(output.getvalue()), expected)

    def test_new_post_and_review_links_are_derived_from_github(self):
        self.github.side_effect = [
            release(),
            LOG,
            {"user": {"login": "example"}, "merged_at": "2026-07-20"},
        ]
        body = self.news.parent / "review.md"
        with redirect_stdout(io.StringIO()) as output:
            news.draft(TAG, pr_body=body)
        self.copy.assert_called_once_with(news.DEFAULT_MODEL, "26.7.1.0", NOTES.strip())
        self.assertEqual(
            output.getvalue().strip(), "content/news/2026/07/22/pybamm-26.7.1.0.md"
        )
        text = (news.ROOT / output.getvalue().strip()).read_text()
        fields = yaml.safe_load(text.split("---")[1])
        self.assertEqual(fields["date"], date(2026, 7, 22))
        self.assertEqual(fields["releaseTag"], TAG)
        self.assertEqual(
            fields["title"], "PyBaMM 26.7.1.0 restores the previous voltage default"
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
        self.github.side_effect = [
            release(tag),
            log,
            {"user": {"login": "contributor"}, "merged_at": "2026-01-01"},
        ]
        with redirect_stdout(io.StringIO()) as output:
            news.draft(tag, preview=True)
        fields = yaml.safe_load(output.getvalue().split("---")[1])
        self.assertEqual(
            fields["title"], "PyBaMM 25.12 restores the previous voltage default"
        )
        self.assertFalse(list(self.news.rglob("*.md")))

    def test_title_is_plain_and_starts_with_the_right_version(self):
        for title in (
            "",
            "PyBaMM 26.7.1.0",
            "PyBaMM 26.7.1.1 changes voltage handling",
            "PyBaMM 26.7.1.0 adds " + "x" * 55,
            "PyBaMM 26.7.1.0 has been released!",
            "PyBaMM 26.7.1.0 updates `voltage as a state`",
            "PyBaMM 26.7.1.0 adds a feature\ndraft: true",
            "PyBaMM 26.7.1.0 adds {{% param version %}}",
        ):
            with (
                self.subTest(title=title),
                self.assertRaisesRegex(ValueError, "[Tt]itle"),
            ):
                self.copy.return_value = json.dumps(COPY | {"title": title})
                news.write_copy("26.7.1.0", NOTES)

    def test_title_preserves_quoted_text_in_front_matter(self):
        title = 'PyBaMM 26.7.1.0 changes the "voltage as a state" option'
        self.copy.return_value = json.dumps(COPY | {"title": title})
        article, _ = news.write_copy("26.7.1.0", NOTES)
        text = news.render(TAG, date(2026, 7, 22), article, {5670: "example"})
        fields = yaml.safe_load(text.split("---")[1])
        self.assertEqual(fields["title"], title)

    def test_bad_source_or_credit_cannot_create_an_article(self):
        self.github.side_effect = [release(), LOG.replace(TAG, "other")]
        with self.assertRaisesRegex(ValueError, "CHANGELOG"):
            news.draft(TAG)
        self.copy.assert_not_called()
        self.github.side_effect = [
            release(),
            LOG,
            {"user": {"login": "example"}, "merged_at": None},
        ]
        with self.assertRaisesRegex(ValueError, "contributor"):
            news.draft(TAG)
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
                    news.validate(article, NOTES)
                self.assertNotIn(text, str(error.exception))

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
            {"pull_requests": [123]},
            {"pull_requests": []},
            {"pull_requests": [5663], "paragraph": "Some features."},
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
                news.validate(article, NOTES)


class RecoveryTests(unittest.TestCase):
    def test_only_an_unchanged_draft_is_restored_for_site_checks(self):
        workflow = news.ROOT / ".github/workflows/release-news.yml"
        steps = yaml.safe_load(workflow.read_text())["jobs"]["draft"]["steps"]
        recover = next(step for step in steps if step.get("id") == "branch")
        checks = next(step for step in steps if "check_site.py" in step.get("run", ""))
        self.assertNotIn("if", checks)

        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        branch = f"release-news/{TAG}"
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(root),
            "RUNNER_TEMP": str(root),
            "GITHUB_OUTPUT": str(root / "out"),
            "BRANCH": branch,
            "TAG": TAG,
        }

        def run(*args):
            return subprocess.run(
                args, cwd=root, env=env, check=True, text=True, capture_output=True
            ).stdout.strip()

        run("git", "init")
        run("git", "config", "user.name", "Test")
        run("git", "config", "user.email", "test@example.org")
        run("git", "commit", "--allow-empty", "-m", "base")
        article = root / "content/news/2026/07/22/pybamm-26.7.1.0.md"
        article.parent.mkdir(parents=True)
        original = f"---\nreleaseTag: {TAG}\n---\nDraft"
        article.write_text(original)
        run("git", "add", str(article))
        subject = f"Draft release announcement for {TAG} ({run('git', 'write-tree')})"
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
                self.assertEqual((root / "review.md").read_text().strip(), "Sources")
                self.assertEqual((root / "out").read_text().strip(), "resume=true")


class OpenRouterTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(
            patch.dict(os.environ, {"OPENROUTER_API_KEY": "fixture"}, clear=True)
        )
        self.post = self.enterContext(patch.object(requests, "post"))
        self.post.return_value = response(
            {
                "choices": [
                    {"finish_reason": "stop", "message": {"content": json.dumps(COPY)}}
                ]
            }
        )

    def test_default_uses_deepseek_with_capped_rates_and_structured_outputs(self):
        _, model = news.write_copy("26.7.1.0", NOTES)
        self.assertEqual(model, "deepseek/deepseek-v4.1-flash-1214")
        self.post.assert_called_once()
        call = self.post.call_args
        self.assertEqual(call.args[0], "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(call.kwargs["headers"]["Authorization"], "Bearer fixture")
        payload = call.kwargs["json"]
        self.assertEqual(payload["model"], model)
        self.assertEqual(payload["max_tokens"], 6000)
        self.assertEqual(payload["reasoning"], {"effort": "low"})
        self.assertEqual(
            payload["provider"]["max_price"],
            {"prompt": 0.034, "completion": 0.55, "request": 0},
        )
        self.assertTrue(payload["provider"]["require_parameters"])
        self.assertTrue(payload["response_format"]["json_schema"]["strict"])

    def test_schema_limits_highlights_and_sourced_prs(self):
        schema = news.Article.model_json_schema()
        highlights = schema["properties"]["highlights"]
        citations = schema["$defs"]["Highlight"]["properties"]["pull_requests"]
        self.assertEqual((highlights["minItems"], highlights["maxItems"]), (1, 4))
        self.assertEqual((citations["minItems"], citations["maxItems"]), (1, 3))

    def test_empty_actions_variable_uses_the_default_model(self):
        os.environ["RELEASE_NEWS_MODEL"] = ""
        news.write_copy("26.7.1.0", NOTES)
        self.assertEqual(
            self.post.call_args.kwargs["json"]["model"], news.DEFAULT_MODEL
        )

    def test_configured_free_model_or_router(self):
        for model in ("example/writer:free", "openrouter/free"):
            with self.subTest(model=model):
                os.environ["RELEASE_NEWS_MODEL"] = model
                _, chosen = news.write_copy("26.7.1.0", NOTES)
                self.assertEqual(chosen, model)
                payload = self.post.call_args.kwargs["json"]
                self.assertEqual(payload["model"], model)
                self.assertNotIn("reasoning", payload)
                self.assertEqual(
                    payload["provider"]["max_price"],
                    {"prompt": 0, "completion": 0, "request": 0},
                )

    def test_missing_key_and_other_paid_models_fail_before_request(self):
        os.environ["RELEASE_NEWS_MODEL"] = "deepseek/deepseek-v4.1-flash"
        with self.assertRaisesRegex(ValueError, "OpenRouter"):
            news.write_copy("26.7.1.0", NOTES)
        del os.environ["RELEASE_NEWS_MODEL"]
        del os.environ["OPENROUTER_API_KEY"]
        with self.assertRaisesRegex(ValueError, "OPENROUTER_API_KEY"):
            news.write_copy("26.7.1.0", NOTES)
        self.post.assert_not_called()

    def test_timeout_stops_after_one_request(self):
        self.post.side_effect = requests.Timeout()
        with self.assertRaises(requests.Timeout):
            news.write_copy("26.7.1.0", NOTES)
        self.post.assert_called_once()

    def test_invalid_draft_stops_after_one_request(self):
        wrong = json.dumps(
            COPY | {"summary": "PyBaMM 26.7.0.0 changes voltage handling."}
        )
        with patch.object(news, "completion", return_value=wrong) as call:
            with self.assertRaisesRegex(ValueError, "release version"):
                news.write_copy("26.7.1.0", NOTES)
            call.assert_called_once_with(news.DEFAULT_MODEL, "26.7.1.0", NOTES)

    def test_truncated_response_is_rejected(self):
        self.post.return_value = response({"choices": [{"finish_reason": "length"}]})
        with self.assertRaisesRegex(ValueError, "incomplete draft"):
            news.write_copy("26.7.1.0", NOTES)
        self.post.assert_called_once()


if __name__ == "__main__":
    unittest.main()
