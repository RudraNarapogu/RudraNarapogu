#!/usr/bin/env python3
"""
Merge projects.json (user-curated) with live GitHub data.
Produces merged.json for generate_projects.py.
"""
import json
import os
import sys
import urllib.request

TOKEN = os.environ.get("GITHUB_TOKEN", "")


def gh(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "rudra-projects-panel",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def main():
    with open("projects.json", encoding="utf-8") as f:
        projects = json.load(f)
    for p in projects:
        repo = p.get("repo", "").strip()
        repo = repo.replace("https://github.com/", "").replace("http://github.com/", "").rstrip("/")
        p["repo"] = repo
        try:
            info = gh(f"https://api.github.com/repos/{repo}")
            p["stars"] = info.get("stargazers_count", 0)
            p["forks"] = info.get("forks_count", 0)
            p["pushed_at"] = info.get("pushed_at")
            p["homepage"] = info.get("homepage") or ""
            if not p.get("description"):
                p["description"] = info.get("description") or ""
            p["languages"] = gh(f"https://api.github.com/repos/{repo}/languages")
        except Exception as e:
            print(f"warn: could not fetch {repo}: {e}", file=sys.stderr)
            p.setdefault("stars", 0)
            p.setdefault("forks", 0)
            p.setdefault("languages", {})
            p.setdefault("pushed_at", None)
    with open("merged.json", "w", encoding="utf-8") as f:
        json.dump(projects, f, indent=2)
    print(f"merged {len(projects)} projects")


if __name__ == "__main__":
    main()
