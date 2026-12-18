"""Check the generated site and Netlify redirects offline."""

import json
import re
import sys
import tomllib
import xml.etree.ElementTree as ET
from html import unescape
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
        self.sections_with_text = set()
        self.section = None
        self.in_paragraph = False
        self.videos = []
        self.in_json_ld = False
        self.schema = {}
        self.in_breadcrumb = False
        self.breadcrumbs = []
        self.og_type = None
        self.faq = []
        self.faq_tag = None
        self.base = ""
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "base":
            self.base = attrs["href"]
        elif tag == "meta" and attrs.get("property") == "og:type":
            self.og_type = attrs.get("content")
        elif tag == "nav":
            self.in_breadcrumb = attrs.get("aria-label") == "Breadcrumb"
        elif tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_json_ld = True
        elif tag in ("a", "link") and "href" in attrs:
            self.links.append(attrs["href"])
            if self.in_breadcrumb:
                self.breadcrumbs.append(attrs["href"])
        elif tag in ("script", "img", "iframe") and "src" in attrs:
            self.links.append(attrs["src"])
            if tag == "iframe" and "youtube" in attrs["src"]:
                self.videos.append(attrs)
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "h2":
            self.section = attrs.get("id")
            self.in_paragraph = False
            if self.section:
                self.headings.append(self.section)
        elif tag in ("p", "li"):
            self.in_paragraph = True
        elif tag == "aside":
            self.section = None
        if self.section == "quick-answers" and tag in ("h3", "p"):
            self.faq_tag = tag
            self.faq.append([])

    def handle_endtag(self, tag):
        if tag == self.faq_tag:
            self.faq_tag = None
        if tag == "main":
            self.section = None
        elif tag == "nav":
            self.in_breadcrumb = False
        elif tag == "script":
            self.in_json_ld = False
        elif tag in ("p", "li"):
            self.in_paragraph = False

    def handle_data(self, data):
        if self.in_json_ld:
            for node in json.loads(data)["@graph"]:
                self.schema[node["@type"]] = node
        elif self.faq_tag:
            self.faq[-1].append(data)
        if self.section and self.in_paragraph and data.strip():
            self.sections_with_text.add(self.section)


def check_target(url, root, pages, redirects):
    visited = set()
    fragment = ""
    while url.hostname in ("pybamm.org", "www.pybamm.org"):
        path = unquote(url.path).removesuffix("index.html").rstrip("/")
        fragment = unquote(url.fragment) or fragment
        if path in visited:
            return f"redirect loop at {path}"
        if path in redirects:
            visited.add(path)
            url = urlsplit(urljoin(url.geturl(), redirects[path]))
            continue
        page = pages.get(path + "/")
        if page is None:
            if not (root / path.lstrip("/")).is_file():
                return f"missing destination {path}"
        elif fragment and fragment not in page.ids:
            return f"missing fragment {path}/#{fragment}"
        break


def check_links(root, pages):
    redirects = {
        rule["from"].rstrip("/"): rule["to"]
        for rule in tomllib.loads(Path("netlify.toml").read_text())["redirects"]
        if rule["status"] == 301
    }
    errors = []
    for path, page in pages.items():
        if page.h1_count != 1:
            errors.append(f"{path} has {page.h1_count} H1 headings")
        base = urljoin("https://pybamm.org" + path, page.base)
        for link in page.links:
            if not link or link == "#ZgotmplZ":
                errors.append(f"{path} has an empty or invalid link")
                continue
            url = urlsplit(urljoin(base, link))
            if error := check_target(url, root, pages, redirects):
                errors.append(f"{path} links to {link} ({error})")

    reports = [
        "/gsoc/2023/agriya-khetarpal",
        "/gsoc/2023/arjun-verma",
        "/gsoc/2023/julian-evers",
        "/gsoc/2024/ankit-meda",
        "/gsoc/2024/santhosh-sundaram",
    ]
    for path in [*redirects, *reports]:
        url = urlsplit("https://pybamm.org" + path)
        if error := check_target(url, root, pages, redirects):
            errors.append(f"Broken permanent URL {path} ({error})")
    return errors


def check_structured_data(pages):
    errors = []
    project_types = {"Organization", "WebSite", "SoftwareSourceCode"}
    if not project_types.issubset(pages["/"].schema):
        errors.append("Missing PyBaMM project metadata on the homepage")
    for path, page in pages.items():
        url = "https://pybamm.org" + path
        if page.breadcrumbs or "BreadcrumbList" in page.schema:
            expected = [urljoin(url, link) for link in page.breadcrumbs] + [url]
            items = page.schema.get("BreadcrumbList", {}).get("itemListElement", [])
            actual = [(item["position"], item["item"]) for item in items]
            if actual != list(enumerate(expected, 1)):
                errors.append(f"Structured breadcrumbs differ from the page at {path}")
        if path.startswith("/battery-modelling/"):
            kind = "TechArticle"
        elif path.startswith("/news/") and path != "/news/":
            kind = "NewsArticle"
        else:
            continue
        article = page.schema.get(kind, {})
        if page.og_type != "article":
            errors.append(f"Missing Open Graph article type at {path}")
        if article.get("url") != url or not article.get("headline"):
            errors.append(f"Missing or incorrect {kind} at {path}")
        for field in ("datePublished", "dateModified"):
            if not article.get(field) or article[field].startswith("0001"):
                errors.append(f"Missing {kind} {field} at {path}")

    guide = pages["/battery-modelling/"]
    questions = guide.schema.get("FAQPage", {}).get("mainEntity", [])
    visible = [" ".join("".join(parts).split()) for parts in guide.faq]
    expected = [
        " ".join(text.split())
        for q in questions
        for text in (q["name"], q["acceptedAnswer"]["text"])
    ]
    if not questions or visible != expected:
        errors.append("Missing FAQ markup or answers differ from the visible guide")
    return errors


def check_documents(pages):
    errors = []
    conduct = pages["/code-of-conduct/"]
    if "how-to-report" not in conduct.ids or not any(
        url.startswith("https://forms.monday.com/forms/") for url in conduct.links
    ):
        errors.append("Code of Conduct reporting instructions or form missing")
    if "deprecation-policy" not in pages["/release-policy/"].sections_with_text:
        errors.append("Missing or empty deprecation policy")
    if "1-model-tiers" not in pages["/model-zoo-policy/"].sections_with_text:
        errors.append("Missing or empty model tiers section")
    versions = [h for h in pages["/changelog/"].headings if re.match(r"v\d", h)]
    if len(versions) != 3:
        errors.append(f"Expected three release headings, found {versions}")
    return errors


def check_videos(pages):
    errors = []
    videos = pages["/training/"].videos
    if len(videos) < 6 or len({v["src"] for v in videos}) != len(videos):
        errors.append("Missing or duplicated training recordings")
    for video in videos:
        video_id = urlsplit(video["src"]).path.removeprefix("/embed/")
        watch_url = f"https://www.youtube.com/watch?v={video_id}"
        if not video.get("title") or watch_url not in pages["/training/"].links:
            errors.append(f"Missing title or direct link for {video_id}")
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
    summaries = {}
    for name in ("index.xml", "news/index.xml"):
        items = ET.parse(root / name).findall("channel/item")
        if not items:
            errors.append(f"Empty feed {name}")
        for item in items:
            path = urlsplit(item.findtext("link", "")).path
            date = item.findtext("pubDate")
            if path not in pages or path == "/404/" or not date or "0001" in date:
                errors.append(f"Invalid feed item in {name}: {path} ({date})")
            summary = unescape(item.findtext("description", ""))
            if path in summaries and summaries[path] != summary:
                errors.append(f"RSS summaries differ for {path}")
            summaries[path] = summary
        if name == "index.xml" and "/battery-modelling/" not in summaries:
            errors.append("Battery modelling guide missing from the root feed")
    return errors


def check_site(root):
    pages = {
        "/" + file.relative_to(root).as_posix().removesuffix("index.html"): Page(
            file.read_text(encoding="utf-8")
        )
        for file in root.rglob("index.html")
    }
    errors = check_links(root, pages)
    errors.extend(check_structured_data(pages))
    errors.extend(check_documents(pages))
    errors.extend(check_videos(pages))
    errors.extend(check_feeds(root, pages))
    if errors:
        sys.exit("\n".join(sorted(set(errors))))
    print(
        f"Checked {len(pages)} pages, local links, anchors, structured data, policies, releases, videos and feeds."
    )


if __name__ == "__main__":
    check_site(Path(sys.argv[1] if len(sys.argv) > 1 else "public"))
