#!/usr/bin/env python3
"""Refresh a non-installable GitHub discovery backlog (public API only)."""
import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Fetch top 200 GitHub search results")
    args = parser.parse_args()
    if not args.refresh:
        parser.error("use --refresh")
    rows = []
    for page in (1, 2):
        query = urllib.parse.urlencode({"q": "agent skills in:readme", "sort": "stars", "order": "desc", "per_page": 100, "page": page})
        req = urllib.request.Request("https://api.github.com/search/repositories?" + query, headers={"User-Agent": "universal-agent-skills/0.1", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=30) as res:
            payload = json.load(res)
        for repo in payload.get("items", []):
            rows.append({"repository": repo["full_name"], "url": repo["html_url"], "description": repo.get("description"), "stars": repo["stargazers_count"], "license": (repo.get("license") or {}).get("spdx_id", "UNKNOWN"), "archived": repo.get("archived", False), "last_pushed": repo.get("pushed_at"), "discovery_query": "agent skills in:readme", "research_status": "discovered; individual file/license/security review pending"})
    unique = {r["repository"].lower(): r for r in rows}
    path = ROOT / "research/candidates.json"
    path.write_text(json.dumps(sorted(unique.values(), key=lambda r: r["repository"].lower()), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(unique)} discovery leads to {path}")


if __name__ == "__main__": main()
