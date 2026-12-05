#!/usr/bin/env python3
"""Report upstream movement; never changes pins or imports source files."""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
registry = json.loads((ROOT / "registry/registry.json").read_text(encoding="utf-8"))
sources = {skill["source"]["repository"]: skill["source"] for skill in registry["skills"]}
report = {"checked_at": datetime.now(timezone.utc).isoformat(), "sources": []}
skills_by_source = {}
for skill in registry["skills"]:
    skills_by_source.setdefault(skill["source"]["repository"], []).append(skill)
for name, src in sorted(sources.items()):
    headers = {"User-Agent": "universal-agent-skills/0.1", "Accept": "application/vnd.github+json"}
    req = urllib.request.Request(f"https://api.github.com/repos/{name}", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res: repo = json.load(res)
    req = urllib.request.Request(f"https://api.github.com/repos/{name}/commits/{repo['default_branch']}", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res: head = json.load(res)
    trees = {}
    for ref in (src["commit"], head["sha"]):
        req = urllib.request.Request(f"https://api.github.com/repos/{name}/git/trees/{ref}?recursive=1", headers=headers)
        with urllib.request.urlopen(req, timeout=30) as res: trees[ref] = json.load(res).get("tree", [])
    skill_checks = []
    for skill in skills_by_source[name]:
        prefix = skill["source"]["path"].strip("/") + "/"
        def license_files(tree):
            return {entry["path"][len(prefix):]: entry["sha"] for entry in tree if entry.get("type") == "blob" and entry.get("path", "").startswith(prefix) and Path(entry["path"]).name.lower().startswith("license")}
        pinned = license_files(trees[src["commit"]])
        current = license_files(trees[head["sha"]])
        present = any(entry.get("path") == skill["source"]["path"] + "/SKILL.md" for entry in trees[head["sha"]])
        skill_checks.append({"skill": skill["id"], "present_upstream": present, "license_files_changed": pinned != current, "license_file_count_pinned": len(pinned), "license_file_count_current": len(current)})
    report["sources"].append({"repository": name, "pinned_commit": src["commit"], "current_default_branch_commit": head["sha"], "new_upstream_commit_available": head["sha"] != src["commit"], "stars": repo["stargazers_count"], "stars_checked": datetime.now(timezone.utc).date().isoformat(), "license_metadata": (repo.get("license") or {}).get("spdx_id", "UNKNOWN"), "archived": repo["archived"], "pushed_at": repo["pushed_at"], "skills": skill_checks, "review_required_before_update": True})
out = ROOT / "research/source-status.json"
out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(f"Wrote source status for {len(report['sources'])} source(s); pins were not changed.")
