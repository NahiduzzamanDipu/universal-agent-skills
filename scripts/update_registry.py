#!/usr/bin/env python3
"""Generate small registry side indexes from the canonical registry.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
registry = json.loads((ROOT / "registry/registry.json").read_text(encoding="utf-8"))
categories = json.loads((ROOT / "registry/categories.json").read_text(encoding="utf-8"))
counts = {}
for skill in registry["skills"]: counts[skill["category"]] = counts.get(skill["category"], 0) + 1
for category in categories["categories"]: category["skill_count"] = counts.get(category["id"], 0)
(ROOT / "registry/categories.json").write_text(json.dumps(categories, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
(ROOT / "registry/agents.json").write_text(json.dumps({"schema_version":1,"agents":list(registry["agents"].values())}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
(ROOT / "registry/compatibility.json").write_text(json.dumps({"schema_version":1,"agents":{k:{"project_path":v["project_path"],"global_path":v["global_path"],"skills":v["skills"]} for k,v in registry["agents"].items()}}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Generated category, agent, and compatibility indexes for {len(registry['skills'])} skills.")
