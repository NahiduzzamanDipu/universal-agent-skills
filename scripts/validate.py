#!/usr/bin/env python3
"""Validate registry integrity and required documentation."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "registry/registry.json").read_text(encoding="utf-8"))
errors = []
skills = data.get("skills", [])
ids = [s.get("id") for s in skills]
if len(ids) != len(set(ids)): errors.append("duplicate skill IDs")
agents = data.get("agents", {})
categories_path = ROOT / "registry/categories.json"
categories = json.loads(categories_path.read_text(encoding="utf-8")).get("categories", [])
category_ids = {category.get("id") for category in categories}
for item in skills:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", item.get("id", "")): errors.append(f"invalid skill id: {item.get('id')}")
    if not re.fullmatch(r"[0-9a-f]{40}", item.get("source", {}).get("commit", "")): errors.append(f"unpinned source: {item.get('id')}")
    if not item.get("source", {}).get("license"): errors.append(f"missing license: {item.get('id')}")
    if item.get("review_status") not in {"verified", "community-reviewed", "pending-review", "deprecated", "blocked"}: errors.append(f"invalid review status: {item.get('id')}")
    if item.get("category") not in category_ids: errors.append(f"unknown category: {item.get('id')}")
    for agent in item.get("agents", []):
        if agent not in agents: errors.append(f"unknown agent {agent}: {item.get('id')}")
for agent_id, agent in agents.items():
    if agent.get("id") != agent_id: errors.append(f"agent key/id mismatch: {agent_id}")
    if not set(agent.get("skills", [])).issubset(ids): errors.append(f"unknown skill mapped for {agent_id}")
for file in ("README.md", "SOURCES.md", "AGENTS.md", "CLAUDE.md", "CODEX.md", "GEMINI.md", "ANTIGRAVITY.md", "SECURITY.md", "registry/agents.json", "registry/compatibility.json"):
    if not (ROOT / file).is_file(): errors.append(f"missing required file: {file}")
if errors:
    print("Validation failed:\n- " + "\n- ".join(errors), file=sys.stderr)
    raise SystemExit(1)
print(f"Registry valid: {len(skills)} skills, {len(agents)} agent path adapters.")
