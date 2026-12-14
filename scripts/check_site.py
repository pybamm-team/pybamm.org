"""Check the generated site offline, including sections skipped by external CI."""

import re
import sys
import tomllib
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = set()
        self.links = []
        self.h1_count = 0
        self.headings = []
        self.videos = []
        self.base = ""
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "base":
            self.base = attrs["href"]
        elif tag in ("a", "link") and "href" in attrs:
            self.links.append(attrs["href"])
        elif tag in ("script", "img", "iframe") and "src" in attrs:
            self.links.append(attrs["src"])
            if tag == "iframe" and "youtube" in attrs["src"]:
                self.videos.append(attrs)
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "h2" and "id" in attrs:
            self.headings.append(attrs["id"])


def check_links(root, pages):
    redirects = {
        rule["from"].rstrip("/")
        for rule in tomllib.loads(Path("netlify.toml").read_text())["redirects"]
        if rule["status"] == 301
    }
    errors = []
    for path, page in pages.items():
        if page.h1_count != 1:
            errors.append(f"{path} has {page.h1_count} H1 headings")
        base = urljoin("https://pybamm.org" + path, page.base)
        for link in page.links:
            url = urlsplit(urljoin(base, link))
            if url.hostname not in ("pybamm.org", "www.pybamm.org"):
                continue
            target = unquote(url.path).removesuffix("index.html")
            if target.rstrip("/") in redirects:
                continue
            dest = pages.get(target.rstrip("/") + "/")
            if dest is None:
                if not (root / target.lstrip("/")).is_file():
                    errors.append(f"{path} links to missing file {link}")
            elif url.fragment and unquote(url.fragment) not in dest.ids:
                errors.append(f"{path} links to missing fragment {link}")

    reports = [
        "2023/agriya-khetarpal",
        "2023/arjun-verma",
        "2023/julian-evers",
        "2024/ankit-meda",
        "2024/santhosh-sundaram",
    ]
    for report in reports:
        path = f"/gsoc/{report}"
        if path + "/" not in pages and path not in redirects:
            errors.append(f"Missing permanent project report {path}")
    return errors


def check_documents(pages):
    errors = []
    conduct = pages["/code-of-conduct/"]
    if "how-to-report" not in conduct.ids or not any(
        url.startswith("https://forms.monday.com/forms/") for url in conduct.links
    ):
        errors.append("Code of Conduct reporting instructions or form missing")
    if "deprecation-policy" not in pages["/release-policy/"].ids:
        errors.append("Release policy missing deprecation section")
    if "1-model-tiers" not in pages["/model-zoo-policy/"].ids:
        errors.append("Model zoo policy missing model tiers")
    versions = [h for h in pages["/changelog/"].headings if re.match(r"v\d", h)]
    if len(versions) != 3:
        errors.append(f"Expected three release headings, found {versions}")
    return errors


def check_videos(pages):
    errors = []
    videos = pages["/training/"].videos
    if not videos or len({v["src"] for v in videos}) != len(videos):
        errors.append("Missing or duplicated training recordings")
    for page in pages.values():
        for video in page.videos:
            if (
                video.get("loading") != "lazy"
                or urlsplit(video["src"]).hostname != "www.youtube-nocookie.com"
            ):
                errors.append(f"Check video privacy and loading for {video['src']}")
    return errors


def check_feeds(root, pages):
    errors = []
    for name in ("index.xml", "news/index.xml"):
        items = ET.parse(root / name).findall("channel/item")
        if not items:
            errors.append(f"Empty feed {name}")
        for item in items:
            path = urlsplit(item.findtext("link", "")).path
            date = item.findtext("pubDate")
            if path not in pages or path == "/404/" or not date or "0001" in date:
                errors.append(f"Invalid feed item in {name}: {path} ({date})")
    return errors


def check_site(root):
    pages = {
        "/" + file.relative_to(root).as_posix().removesuffix("index.html"): Page(
            file.read_text(encoding="utf-8")
        )
        for file in root.rglob("index.html")
    }
    errors = check_links(root, pages)
    errors.extend(check_documents(pages))
    errors.extend(check_videos(pages))
    errors.extend(check_feeds(root, pages))
    if errors:
        sys.exit("\n".join(sorted(set(errors))))
    print(
        f"Checked {len(pages)} pages, local links, anchors, policies, releases, videos and feeds."
    )


if __name__ == "__main__":
    check_site(Path(sys.argv[1] if len(sys.argv) > 1 else "public"))
