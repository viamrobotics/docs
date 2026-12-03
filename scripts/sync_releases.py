#!/usr/bin/env python3
"""Sync latest release versions from public Viam GitHub repos into data/releases_versions.yaml.

Designed to run on a daily GitHub Actions schedule (or manually) so the Release
Notes Hub (/releases/) always reflects the latest published tags and release
URLs without manual updates.

Usage:
    python3 scripts/sync_releases.py --dry-run
    python3 scripts/sync_releases.py --write
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

import yaml

DOCS_ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSIONS_FILE = DOCS_ROOT / "data" / "releases_versions.yaml"


def fetch_latest_github_release(repo: str, token: str | None) -> dict | None:
    """Return latest non-draft, non-prerelease GitHub release metadata for owner/repo."""
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "viam-docs-release-sync",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        print(f"WARN: {repo}: HTTP {err.code} from GitHub Releases API", file=sys.stderr)
        return None
    except urllib.error.URLError as err:
        print(f"WARN: {repo}: network error: {err.reason}", file=sys.stderr)
        return None

    published = payload.get("published_at") or payload.get("created_at") or ""
    date_only = published[:10] if len(published) >= 10 else ""
    return {
        "version": payload.get("tag_name", ""),
        "released": date_only,
        "release_url": payload.get("html_url", f"https://github.com/{repo}/releases"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Print updates without writing YAML")
    mode.add_argument("--write", action="store_true", help="Write refreshed versions back to YAML")
    args = parser.parse_args()

    data = yaml.safe_load(VERSIONS_FILE.read_text(encoding="utf-8"))
    token = os.environ.get("GITHUB_TOKEN")

    cache: dict[str, dict | None] = {}
    changes = 0

    for group in data.get("groups", []):
        for item in group.get("items", []):
            repo = item.get("repo")
            if not repo:
                continue
            if repo not in cache:
                cache[repo] = fetch_latest_github_release(repo, token)
            latest = cache[repo]
            if not latest or not latest["version"]:
                continue

            if (
                item.get("version") != latest["version"]
                or item.get("released") != latest["released"]
                or item.get("release_url") != latest["release_url"]
            ):
                print(
                    f"UPDATE {item['name']} ({repo}): "
                    f"{item.get('version')} -> {latest['version']} ({latest['released']})"
                )
                item["version"] = latest["version"]
                if latest["released"]:
                    item["released"] = latest["released"]
                item["release_url"] = latest["release_url"]
                changes += 1

    today = dt.date.today().isoformat()
    data["last_synced"] = today
    data["sync_source"] = "Automated via GitHub Releases API"

    if args.dry_run:
        print(f"Dry run complete: {changes} item(s) would be updated.")
        return 0

    header = (
        "# Latest versions across Viam's public repositories, runtimes, CLIs, and SDKs.\n"
        "# Generated and refreshed by scripts/sync_releases.py.\n\n"
    )
    rendered = yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
    VERSIONS_FILE.write_text(header + rendered, encoding="utf-8")
    print(f"Wrote {VERSIONS_FILE} ({changes} item(s) updated).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
