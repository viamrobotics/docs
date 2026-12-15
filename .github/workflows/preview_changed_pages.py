#!/usr/bin/env python3
"""List a PR's changed docs pages as direct links into its Netlify deploy preview.

Two subcommands, run by two workflows (see preview-links.yml and
preview-links-comment.yml for why the work is split):

  collect  Runs on the PR's own code, with no secrets. Diffs the PR, maps each
           changed content file to its URL, and writes the result as JSON.
  render   Runs from main. Validates that JSON (it came from untrusted code)
           and turns it into the comment body.

Page URLs come from `hugo list all`, so slugs, `url:` overrides, and drafts
match what Hugo builds. Glossary term files are resources of the one
/reference/glossary/ page (see CLAUDE.md), so they map there. A changed file
under static/include/ links the pages that pull it in through `readfile`,
`read-code-snippet`, or `snippet`, following includes of includes.

Stdlib only.
"""

import argparse
import csv
import io
import json
import re
import subprocess
import sys
from pathlib import Path

PREVIEW_URL = "https://deploy-preview-{pr}--viam-docs.netlify.app"
GLOSSARY_DIR = "docs/reference/glossary/"
MARKER = "<!-- preview-changed-pages -->"
MAX_PAGES = 25
MAX_PAGES_PER_INCLUDE = 10

# readfile and read-code-snippet take a path from the repo root; snippet takes
# a file name under static/include/snippet/ (see layouts/shortcodes/).
INCLUDE_PATH_RE = re.compile(
    r'(?:readfile\s+|read-code-snippet\s+file=)"/?(static/include/[^"]+)"'
)
SNIPPET_RE = re.compile(r'\bsnippet\s+"([^"/]+)"')
SNIPPET_DIR = "static/include/snippet/"
SAFE_FILE_RE = re.compile(r"^[A-Za-z0-9._/-]+$")
SAFE_URL_RE = re.compile(r"^/[A-Za-z0-9._~/-]*$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def git(*args):
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True
    ).stdout


def hugo_pages():
    """Map content file path -> (permalink path, is_draft)."""
    out = subprocess.run(
        ["hugo", "list", "all"], check=True, capture_output=True, text=True
    ).stdout
    # On a cold module cache, Hugo prints "hugo: downloading modules …" to
    # stdout ahead of the CSV, so start at the header line.
    header = re.search(r"^path,", out, re.M)
    if not header:
        sys.exit(f"collect: no CSV header in `hugo list all` output:\n{out[:500]}")
    pages = {}
    for row in csv.DictReader(io.StringIO(out[header.start():])):
        pages[row["path"]] = (row["permalink"], row["draft"] == "true")
    return pages


def include_users():
    """Map an included file -> the files that include it."""
    users = {}
    for root in ("docs", "static/include"):
        for f in Path(root).rglob("*.md"):
            text = f.read_text(errors="ignore")
            targets = INCLUDE_PATH_RE.findall(text) + [
                SNIPPET_DIR + name for name in SNIPPET_RE.findall(text)
            ]
            for target in targets:
                users.setdefault(target, set()).add(f.as_posix())
    return users


def pages_using(include, users, pages):
    """Content pages that pull in `include`, directly or through other includes."""
    found, seen, queue = set(), {include}, [include]
    while queue:
        for user in users.get(queue.pop(), ()):
            if user in seen:
                continue
            seen.add(user)
            if user.startswith("docs/"):
                found.add(user)
            else:
                queue.append(user)
    return sorted(found, key=lambda f: pages.get(f, (f,))[0])


def collect(args):
    changed = []
    for line in git(
        "diff", "--name-status", "-M", f"{args.base}...{args.head}"
    ).splitlines():
        status, *paths = line.split("\t")
        changed.append((status[0], paths[-1]))

    pages = hugo_pages()
    glossary_url = pages.get(GLOSSARY_DIR + "index.md", ("/reference/glossary/",))[0]
    users = None
    result = {
        "pr": args.pr,
        "head_sha": args.head,
        "pages": [],
        "includes": [],
        "drafts": [],
        "removed": [],
    }

    for status, path in changed:
        if path.startswith("docs/") and path.endswith(".md"):
            if status == "D":
                result["removed"].append(path)
            elif path.startswith(GLOSSARY_DIR):
                result["pages"].append({"file": path, "url": glossary_url})
            elif path in pages:
                url, draft = pages[path]
                if draft:
                    result["drafts"].append(path)
                else:
                    result["pages"].append({"file": path, "url": url})
        elif path.startswith("static/include/") and status != "D":
            if users is None:
                users = include_users()
            urls = []
            for page in pages_using(path, users, pages):
                if page.startswith(GLOSSARY_DIR):
                    urls.append(glossary_url)
                elif page in pages and not pages[page][1]:
                    urls.append(pages[page][0])
            # Skip includes no page reads, such as the SDK generator's
            # override files: the generated file they feed changes too.
            if urls:
                result["includes"].append(
                    {"file": path, "urls": list(dict.fromkeys(urls))}
                )

    Path(args.out).write_text(json.dumps(result, indent=2) + "\n")


def checked(value, pattern, what):
    if not isinstance(value, str) or not pattern.match(value):
        sys.exit(f"render: rejecting {what} {value!r}")
    return value


def render(args):
    data = json.loads(Path(args.data).read_text())
    if data.get("pr") != args.pr:
        sys.exit("render: PR number in the data doesn't match the PR being commented on")
    sha = checked(data.get("head_sha"), SHA_RE, "head SHA")
    base = PREVIEW_URL.format(pr=args.pr)

    def link(url):
        url = checked(url, SAFE_URL_RE, "URL")
        return f"[{url}]({base}{url})"

    def file_(name):
        return f"`{checked(name, SAFE_FILE_RE, 'file path')}`"

    pages = data.get("pages", [])
    includes = data.get("includes", [])
    drafts = data.get("drafts", [])
    removed = data.get("removed", [])

    lines = [MARKER, "### Changed pages in the deploy preview", ""]
    if not (pages or includes or drafts or removed):
        lines.append("This PR no longer changes any docs pages.")
    if pages:
        lines += ["| File | Preview |", "| --- | --- |"]
        for p in pages[:MAX_PAGES]:
            lines.append(f"| {file_(p['file'])} | {link(p['url'])} |")
        if len(pages) > MAX_PAGES:
            lines.append(f"\n…and {len(pages) - MAX_PAGES} more.")
        lines.append("")
    if includes:
        lines += ["**Pages that use a changed include:**", ""]
        for inc in includes:
            urls = inc.get("urls", [])
            shown = ", ".join(link(u) for u in urls[:MAX_PAGES_PER_INCLUDE])
            if len(urls) > MAX_PAGES_PER_INCLUDE:
                shown += f", and {len(urls) - MAX_PAGES_PER_INCLUDE} more"
            lines.append(f"- {file_(inc['file'])}: {shown}")
        lines.append("")
    if drafts:
        lines.append(
            "**Drafts, not in the preview:** "
            + ", ".join(file_(d) for d in drafts)
        )
        lines.append("")
    if removed:
        lines.append("**Removed:** " + ", ".join(file_(r) for r in removed))
        lines.append("")
    lines.append(
        f"<sub>Links work once the Netlify preview above finishes deploying. "
        f"Updated for {sha[:7]}.</sub>"
    )
    Path(args.out).write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--base", required=True, help="base commit SHA")
    c.add_argument("--head", required=True, help="PR head commit SHA")
    c.add_argument("--pr", required=True, type=int)
    c.add_argument("--out", required=True)
    r = sub.add_parser("render")
    r.add_argument("--data", required=True)
    r.add_argument("--pr", required=True, type=int)
    r.add_argument("--out", required=True)
    args = parser.parse_args()
    collect(args) if args.cmd == "collect" else render(args)


if __name__ == "__main__":
    main()
