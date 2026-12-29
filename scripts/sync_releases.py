"""Run python3 scripts/sync_releases.py to refresh the GitHub release snapshot."""

import datetime
import json
import os
import sys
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
    path = DATA / "package_versions.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    old_releases = old.get("releases", {})

    # A repo whose lookup fails keeps its old entry, so one unreachable repo
    # doesn't hold back the others. The script still exits non-zero.
    releases, failed = {}, []
    for repo in sorted(repos):
        try:
            releases[repo] = latest(repo)
        except (OSError, KeyError, ValueError) as error:
            failed.append(f"{repo}: {error}")
            if repo in old_releases:
                releases[repo] = old_releases[repo]
    missing = sorted(repos - releases.keys())
    if missing:
        # The build fails without an entry for every repo, so write nothing.
        sys.exit("No snapshot entry, and lookup failed, for: " + ", ".join(missing)
                 + "\n" + "\n".join(failed))

    if releases == old_releases:
        # Leave the file, and its checked date, alone when no release changed.
        print("No new releases.")
    else:
        for repo in sorted(set(releases) | set(old_releases)):
            before = old_releases.get(repo, {}).get("tag", "none")
            after = releases.get(repo, {}).get("tag", "none")
            if before != after:
                print(f"{repo}: {before} -> {after}")
        snapshot = {
            "checked": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
            "releases": releases,
        }
        path.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")

    if failed:
        sys.exit("Lookup failed, kept the old entry:\n" + "\n".join(failed))


if __name__ == "__main__":
    main()
