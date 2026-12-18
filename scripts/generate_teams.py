# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "requests",
# ]
# ///

# Description: This script generates the HTML for PyBaMM's maintainers and contributors
# using the GitHub GraphQL and REST APIs.

# Mostly adapted from the scientific-python-hugo-theme teams generation code.

import os
import string
import subprocess
import sys
import tomllib
from html import escape
from pathlib import Path

import requests

DIR = Path(__file__).parent.parent
AVATAR_SIZE = 79


def read_file(file_path):
    """Read a file and return a list of strings, split by lines."""
    with open(file_path) as file:
        return file.read().splitlines()


# Create a list of emeritus maintainers, current maintainers, and maintainer trainees


PYBAMM_MAINTAINERS = read_file(DIR / "teams" / "MAINTAINERS")
PYBAMM_EMERITUS_MAINTAINERS = read_file(DIR / "teams" / "EMERITUS-MAINTAINERS")
PYBAMM_MAINTAINER_TRAINEES = read_file(DIR / "teams" / "MAINTAINER-TRAINEES")
PYBAMM_GSOC_STUDENTS = read_file(DIR / "teams" / "GSOC-STUDENTS")
PYBAMM_PAST_GSOC_STUDENTS = read_file(DIR / "teams" / "PAST-GSOC-STUDENTS")


def check_gh_cli():
    try:
        result = subprocess.run(
            ["gh", "--version"], capture_output=True, text=True, check=True
        )
        print(f"Found gh CLI: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(
            "ERROR: either the GitHub CLI is not found or not working.", file=sys.stderr
        )
        print(
            "Please install the GitHub CLI from https://cli.github.com/",
            file=sys.stderr,
        )
        print("After installation, authenticate with: gh auth login", file=sys.stderr)
        sys.exit(1)


def get_gh_token():
    """Get GitHub token from gh CLI or environment variable"""
    token = os.getenv("GITHUB_TOKEN")
    if token:
        print("Using GITHUB_TOKEN from environment variable")
        return token

    check_gh_cli()

    try:
        result = subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, check=True
        )
        token = result.stdout.strip()
        if token:
            print("Successfully retrieved a token from the GitHub CLI")
            return token
        else:
            print("ERROR: gh auth token returned empty result", file=sys.stderr)
            print("Please authenticate with: gh auth login", file=sys.stderr)
            sys.exit(1)
    except subprocess.CalledProcessError as e:
        print("ERROR: Failed to get token from gh CLI", file=sys.stderr)
        print(f"Error: {e.stderr}", file=sys.stderr)
        print("Please authenticate with: gh auth login", file=sys.stderr)
        sys.exit(1)


def get_graphql_headers():
    """Get headers for GraphQL API requests"""
    token = get_gh_token()
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def get_user_batch_graphql(usernames):
    """Get user details for a batch of usernames"""
    if not usernames:
        return []

    headers = get_graphql_headers()
    users = []

    for i in range(0, len(usernames), 10):
        batch = usernames[i : i + 10]

        user_queries = []
        for j, username in enumerate(batch):
            user_queries.append(f"""
            user{j}: user(login: "{username}") {{
              login
              name
              url
              avatarUrl(size: {2 * AVATAR_SIZE})
            }}
            """)

        query = f"""
        query {{
            {" ".join(user_queries)}
        }}
        """

        response = requests.post(
            "https://api.github.com/graphql",
            headers=headers,
            json={"query": query},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        if data.get("errors"):
            raise RuntimeError(f"GitHub profile lookup failed: {data['errors']}")

        for user_data in data["data"].values():
            users.append(
                {
                    "login": user_data["login"],
                    "name": user_data["name"] or user_data["login"],
                    "html_url": user_data["url"],
                    "avatar_url": user_data["avatarUrl"],
                }
            )

    return users


def query_contributors():
    # Get the list of contributors from the endpoint iteratively until we get
    # an empty response. This still uses the GitHub REST API and paginates
    # the results, because the GraphQL API does not list committers in the
    # same way across nodes.
    contributors_list = []
    page = 1

    token = get_gh_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    while True:
        url = f"https://api.github.com/repos/pybamm-team/pybamm/contributors?per_page=100&page={page}"
        print(f"Fetching contributors page {page}...")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        contributors = response.json()
        if contributors == []:
            break

        contributors_list.extend(contributors)
        page += 1

    print(f"Total contributors found: {len(contributors_list)}")
    return contributors_list


PYBAMM_CONTRIBUTORS = query_contributors()


def get_contributors():
    """
    Get the "login", "html_url", and "avatar_url" fields for each contributor, which
    excludes maintainers, maintainer trainees, and bots.
    """
    contributors = [
        contributor["login"]
        for contributor in PYBAMM_CONTRIBUTORS
        # Exclude other teams
        if contributor["login"] not in PYBAMM_MAINTAINERS
        and contributor["login"] not in PYBAMM_EMERITUS_MAINTAINERS
        and contributor["login"] not in PYBAMM_MAINTAINER_TRAINEES
        and contributor["login"] not in PYBAMM_GSOC_STUDENTS
        and contributor["login"] not in PYBAMM_PAST_GSOC_STUDENTS
        # Exclude all bots (pre-commit-ci, allcontributors, dependabot, et cetera)
        and not contributor["login"].endswith("[bot]")
    ]

    return get_user_batch_graphql(contributors)


def get_maintainer_profiles(logins):
    """Look up the full roster even if GitHub omits someone from contributors."""
    logins = set(logins)
    profiles = get_user_batch_graphql(sorted(logins))
    if {user["login"] for user in profiles} != logins:
        raise RuntimeError("Incomplete maintainer profiles from GitHub")
    return sorted(profiles, key=lambda user: user["name"].casefold())


def get_maintainer_trainees():
    """
    Get "login", "html_url", and "avatar_url" fields for each maintainer trainee.
    """

    # Get the GitHub user info for each maintainer trainee instead because some
    # of them are not in the contributors list yet
    return get_user_batch_graphql(PYBAMM_MAINTAINER_TRAINEES)


def get_gsoc_students():
    """
    Get "login", "html_url", and "avatar_url" fields for each GSoC student.
    """
    gsoc_students = [
        contributor["login"]
        for contributor in PYBAMM_CONTRIBUTORS
        if contributor["login"] in PYBAMM_GSOC_STUDENTS
    ]

    return get_user_batch_graphql(gsoc_students)


def get_past_gsoc_students():
    """
    Get "login", "html_url", and "avatar_url" fields for each past GSoC student.
    """
    past_gsoc_students = [
        contributor["login"]
        for contributor in PYBAMM_CONTRIBUTORS
        if contributor["login"] in PYBAMM_PAST_GSOC_STUDENTS
    ]

    return get_user_batch_graphql(past_gsoc_students)


# The team name can be either of the following:
# emeritus maintainers, maintainers, maintainer trainees, current GSoC students, past GSoC students, and contributors


def create_team_id(team_name: str) -> str:
    """Create a URL-friendly ID from team name (lowercase, replace spaces with hyphens)"""
    return team_name.lower().replace(" ", "-")


team_template = string.Template(
    """
<h2 id="${team_id}">${team_name}<a class="headerlink" href="#${team_id}" aria-label="Link to this heading" data-pagefind-ignore></a></h2>
<ul class="members">${members}</ul>
"""
)

member_template = string.Template(
    """
  <li><a href="${url}">
    <img src="${avatarUrl}" width="${size}" height="${size}" loading="lazy" alt="">
    ${label}
  </a></li>
"""
)


def render_member(
    user: dict[str, str], *, organisations: list[str] | None = None
) -> str:
    """Render a GitHub profile with an optional line of affiliations."""
    label = escape(user["name"])
    if organisations:
        label = (
            f"<span>{label} <small>{escape(' · '.join(organisations))}</small></span>"
        )
    return member_template.substitute(
        url=escape(user["html_url"]),
        avatarUrl=escape(user["avatar_url"]),
        size=AVATAR_SIZE,
        label=label,
    )


def read_affiliations() -> dict[str, list[str]]:
    """Read public affiliations keyed by GitHub login."""
    with (DIR / "teams" / "affiliations.toml").open("rb") as file:
        affiliations = tomllib.load(file)
    for login, organisations in affiliations.items():
        if not isinstance(organisations, list) or not all(
            isinstance(org, str) and org and org == org.strip() for org in organisations
        ):
            raise ValueError(f"Expected a list of organisation names for {login}")
    return affiliations


def render_team(team_name, profiles, *, affiliations=None):
    """Render a section of the Teams page, skipping empty groups."""
    if not profiles:
        return ""

    affiliations = affiliations or {}
    return team_template.substitute(
        team_name=team_name,
        team_id=create_team_id(team_name),
        members="".join(
            render_member(user, organisations=affiliations.get(user["login"]))
            for user in profiles
        ),
    )


active_maintainers = set(PYBAMM_MAINTAINERS) - set(PYBAMM_EMERITUS_MAINTAINERS)
sections = {
    "maintainers.html": render_team(
        "Maintainers",
        get_maintainer_profiles(active_maintainers),
        affiliations=read_affiliations(),
    ),
    "emeritus-maintainers.html": render_team(
        "Emeritus Maintainers", get_maintainer_profiles(PYBAMM_EMERITUS_MAINTAINERS)
    ),
    "maintainer-trainees.html": render_team(
        "Maintainer Trainees", get_maintainer_trainees()
    ),
    "gsoc-students.html": render_team(
        "Current Google Summer of Code students", get_gsoc_students()
    ),
    "past-gsoc-students.html": render_team(
        "Past Google Summer of Code students", get_past_gsoc_students()
    ),
    "contributors.html": render_team("Contributors", get_contributors()),
}

for filename, section in sections.items():
    (DIR / "static" / "teams" / filename).write_text(section, encoding="utf-8")

print("HTML files generated successfully in static/teams/. Please commit the changes.")
