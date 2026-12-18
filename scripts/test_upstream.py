"""Render the real shortcodes with local Markdown in place of remote responses."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class UpstreamTests(unittest.TestCase):
    def render(self, shortcode, markdown):
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "hugo.toml").write_text('baseURL = "https://example.org/"')
            (site / "content").mkdir()
            (site / "content/_index.md").write_text(
                "---\ntitle: Test\n---\n{{< " + shortcode + " >}}"
            )
            (site / "layouts/partials").mkdir(parents=True)
            (site / "layouts/index.html").write_text("{{ .Content }}")
            shutil.copytree("layouts/shortcodes", site / "layouts/shortcodes")
            (site / "document.md").write_text(markdown)
            (site / "layouts/partials/upstream-markdown.html").write_text(
                '{{ return (readFile "document.md") }}'
            )
            return subprocess.run(
                ["hugo", "--source", directory],
                check=False,
                capture_output=True,
                text=True,
            )

    def test_new_release_cannot_be_skipped(self):
        older = "".join(
            f"# [v26.{month}](https://example.org/release)\n\nNotes.\n\n"
            for month in (11, 10, 9)
        )
        for heading in (
            "## [v26.12](https://example.org/new)",
            "# v26.12",
            "[v26.12](https://example.org/new)",
        ):
            with self.subTest(heading=heading):
                result = self.render(
                    "external-pybamm-changelog-content 3",
                    f"<!-- releases -->\n\n{heading}\n\nNew notes.\n\n{older}",
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("CHANGELOG.md", result.stderr)

    def test_empty_policy_section_is_rejected(self):
        for heading in ("## Deprecation policy", "## 1. Model tiers"):
            with self.subTest(heading=heading):
                result = self.render(
                    f'external-content-simple "policy.md" "{heading}"',
                    f"# Policy\n\n{heading}\n\n<!-- TODO -->\n\n## Other\n\nUnrelated text.",
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(heading, result.stderr)


if __name__ == "__main__":
    unittest.main()
