# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "requests",
# ]
# ///

# Description: This script generates the HTML for PyBaMM's maintainers and contributors
# using the GitHub GraphQL and REST APIs.

# The Teams page includes every list. The homepage also shows the maintainers.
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
MAINTAINER_AVATAR_SIZE = 52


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


def get_user_batch_graphql(usernames, *, avatar_size=None):
    """Get user details for a batch of usernames"""
    if not usernames:
        return []

    headers = get_graphql_headers()
    users = []
    avatar = f"avatarUrl(size: {avatar_size})" if avatar_size else "avatarUrl"

    for i in range(0, len(usernames), 10):
        batch = usernames[i : i + 10]

        user_queries = []
        for j, username in enumerate(batch):
            user_queries.append(f"""
            user{j}: user(login: "{username}") {{
              login
              name
              url
              {avatar}
            }}
            """)

        query = f"""
        query {{
            {" ".join(user_queries)}
        }}
        """

        response = requests.post(
            "https://api.github.com/graphql", headers=headers, json={"query": query}
        )

        if response.status_code != 200:
            print(f"GraphQL query failed: {response.status_code}")
            print(response.text)
            continue

        data = response.json()

        if "errors" in data:
            print(f"GraphQL errors: {data['errors']}")
            continue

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
        try:
            print(f"Fetching contributors page {page}...")
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code != 200:
                print(f"HTTP Error {response.status_code}: {response.text}")
                break
            if not response.text.strip():
                print("Empty response, no more pages")
                break

            try:
                contributors = response.json()
            except requests.exceptions.JSONDecodeError as e:
                print(f"JSON decode error: {e}")
                print(f"Response text: {response.text}...")
                break

            if not contributors or contributors == []:
                print(f"Reached end of contributors at page {page}")
                break

            contributors_list.extend(contributors)
            print(
                f"Found {len(contributors)} contributors on page {page} (total: {len(contributors_list)})"
            )
            page += 1

        except Exception as e:  # noqa: BLE001
            print(f"Unexpected error: {e}")
            break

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


def get_maintainers():
    """Include the full active roster, even if GitHub omits a contributor."""
    logins = set(PYBAMM_MAINTAINERS) - set(PYBAMM_EMERITUS_MAINTAINERS)
    # Request double-resolution thumbnails for the homepage.
    profiles = get_user_batch_graphql(
        sorted(logins), avatar_size=2 * MAINTAINER_AVATAR_SIZE
    )
    if {user["login"] for user in profiles} != logins:
        raise RuntimeError("Incomplete maintainer profiles from GitHub")
    return sorted(profiles, key=lambda user: user["name"].casefold())


def get_emeritus_maintainers():
    """
    Get the "login", "html_url", and "avatar_url" fields for each emeritus maintainer
    from the list of emeritus maintainers.
    """
    emeritus_maintainers = [
        emeritus_maintainer["login"]
        for emeritus_maintainer in PYBAMM_CONTRIBUTORS
        if emeritus_maintainer["login"] in PYBAMM_EMERITUS_MAINTAINERS
    ]

    return get_user_batch_graphql(emeritus_maintainers)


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
    user: dict[str, str], *, size: int = 80, organisations: list[str] | None = None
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
        size=size,
        label=label,
    )


def render_maintainers(profiles):
    """Build the shared homepage and Teams list and count each person once."""
    with (DIR / "teams" / "affiliations.toml").open("rb") as file:
        affiliations = tomllib.load(file)
    for login, organisations in affiliations.items():
        if not isinstance(organisations, list) or not all(
            isinstance(org, str) and org and org == org.strip() for org in organisations
        ):
            raise ValueError(f"Expected a list of organisation names for {login}")

    members = []
    ionworks = 0
    for user in profiles:
        organisations = affiliations.get(user["login"], [])
        if "Ionworks" in organisations:
            ionworks += 1
        members.append(
            render_member(
                user, size=MAINTAINER_AVATAR_SIZE, organisations=organisations
            )
        )

    summary = ""
    if ionworks:
        verb = "is" if ionworks == 1 else "are"
        summary = (
            f"<p>{ionworks} of PyBaMM’s {len(members)} maintainers "
            f"({ionworks / len(members):.0%}) {verb} affiliated with "
            '<a href="https://ionworks.com/about">Ionworks</a>.</p>\n'
        )
    return summary + '<ul class="maintainer-list">' + "".join(members) + "</ul>\n"


print("Generating maintainers...")
print("Current maintainers are:", PYBAMM_MAINTAINERS)
maintainers = render_maintainers(get_maintainers())
(DIR / "static/teams/maintainers.html").write_text(maintainers, encoding="utf-8")

# Generate the HTML in static/teams/emeritus-maintainers.html, overwriting as necessary
print("Generating emeritus maintainers...")
print("Emeritus maintainers are:", PYBAMM_EMERITUS_MAINTAINERS)
with open("static/teams/emeritus-maintainers.html", "w") as file:
    team_name = "Emeritus Maintainers"
    file.write(
        team_template.substitute(
            team_name=team_name,
            team_id=create_team_id(team_name),
            members="".join(map(render_member, get_emeritus_maintainers())),
        )
    )

# Generate the HTML in static/teams/maintainer-trainees.html, overwriting as necessary
print("Generating maintainer trainees...")
print("Maintainer trainees are:", PYBAMM_MAINTAINER_TRAINEES)
with open("static/teams/maintainer-trainees.html", "w") as file:
    team_name = "Maintainer Trainees"
    file.write(
        team_template.substitute(
            team_name=team_name,
            team_id=create_team_id(team_name),
            members="".join(map(render_member, get_maintainer_trainees())),
        )
    )

# Generate the HTML in static/teams/gsoc-students.html, overwriting as necessary
print("Generating GSoC students...")
print("Current GSoC students are:", PYBAMM_GSOC_STUDENTS) if PYBAMM_GSOC_STUDENTS else print("There are no current GSoC students")
with open("static/teams/gsoc-students.html", "w") as file:
    gsoc_students = get_gsoc_students()
    if gsoc_students:
        team_name = "Current Google Summer of Code students"
        file.write(
            team_template.substitute(
                team_name=team_name,
                team_id=create_team_id(team_name),
                members="".join(map(render_member, gsoc_students)),
            )
        )

# Generate the HTML in static/teams/past-gsoc-students.html, overwriting as necessary
print("Generating past GSoC students...")
print("Past GSoC students are:", PYBAMM_PAST_GSOC_STUDENTS)
with open("static/teams/past-gsoc-students.html", "w") as file:
    team_name = "Past Google Summer of Code students"
    file.write(
        team_template.substitute(
            team_name=team_name,
            team_id=create_team_id(team_name),
            members="".join(map(render_member, get_past_gsoc_students())),
        )
    )

# Generate the HTML in static/teams/contributors.html, overwriting as necessary
print("Generating contributors...")
with open("static/teams/contributors.html", "w") as file:
    team_name = "Contributors"
    file.write(
        team_template.substitute(
            team_name=team_name,
            team_id=create_team_id(team_name),
            members="".join(map(render_member, get_contributors())),
        )
    )

print(f"Generated {len(PYBAMM_CONTRIBUTORS)} contributors.")

print("HTML files generated successfully in static/teams/. Please commit the changes.")
