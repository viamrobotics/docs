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
    path = DATA / "package_versions.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    old_releases = old.get("releases", {})
    if releases == old_releases:
        # Leave the file, and its checked date, alone when no release changed.
        print("No new releases.")
        return
    for repo in sorted(set(releases) | set(old_releases)):
        before = old_releases.get(repo, {}).get("tag", "none")
        after = releases.get(repo, {}).get("tag", "none")
        if before != after:
            print(f"{repo}: {before} -> {after}")
    snapshot = {
        "checked": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "releases": releases,
    }
    path.write_text(
        json.dumps(snapshot, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
