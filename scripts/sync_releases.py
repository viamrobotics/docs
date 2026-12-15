"""Run python3 scripts/sync_releases.py to refresh the GitHub release snapshot."""

import datetime
import json
import os
from pathlib import Path
import urllib.request

import yaml


DATA = Path(__file__).resolve().parents[1] / "data"


def latest(repo):
    request = urllib.request.Request(
        f"https://api.github.com/repos/viamrobotics/{repo}/releases/latest",
        headers={"Accept": "application/vnd.github+json"},
    )
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=20) as response:
        release = json.load(response)
    return {
        "tag": release["tag_name"],
        "date": release["published_at"][:10],
        "url": release["html_url"],
    }


def main():
    groups = yaml.safe_load((DATA / "packages.yaml").read_text(encoding="utf-8"))
    repos = {item["repo"] for group in groups for item in group["items"]}
    # Fetch every repo before writing. A failed lookup leaves the old snapshot intact.
    releases = {repo: latest(repo) for repo in sorted(repos)}
    snapshot = {
        "checked": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "releases": releases,
    }
    (DATA / "package_versions.json").write_text(
        json.dumps(snapshot, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
