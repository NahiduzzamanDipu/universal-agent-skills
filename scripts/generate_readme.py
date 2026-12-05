#!/usr/bin/env python3
"""Generate the source-attribution directory from the canonical registry."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
registry = json.loads((ROOT / "registry/registry.json").read_text(encoding="utf-8"))
groups = {}
for skill in registry["skills"]:
    source = skill["source"]
    groups.setdefault(source["repository"], {"source": source, "skills": []})["skills"].append(skill["id"])
rows = []
source_rows = []
for _, group in sorted(groups.items()):
    source = group["source"]
    repo = source["repository"]
    owner, name = repo.split("/", 1)
    skills = sorted(group["skills"])
    license_text = f"{source['license']} skill-level license files"
    rows.append(f"| {name} | {source['author']} | [{repo}]({source['url']}) | {source['stars']:,} | {license_text} | {', '.join(skills)} | Active; last checked, not archived |")
    source_rows.append(f"| {name} | {source['author']} | {source['url']} | {source['stars']:,} | {source['license']} (verified in each imported skill folder) | {'; '.join(skills)} | {source['stars_checked']} | Active; not archived |")
readme = ROOT / "README.md"
text = readme.read_text(encoding="utf-8")
start, end = "<!-- SOURCE-REPOSITORY-TABLE:START -->", "<!-- SOURCE-REPOSITORY-TABLE:END -->"
if start not in text or end not in text:
    raise SystemExit("README source table markers are missing")
before, remainder = text.split(start, 1)
_, after = remainder.split(end, 1)
readme.write_text(before + start + "\n" + "\n".join(rows) + "\n" + end + after, encoding="utf-8")
body = "# Imported source attribution\n\nThis directory is generated from reviewed entries in `registry/registry.json`.\n\n"
body += "| Project | Owner / author | URL | Stars | License evidence | Imported skills | Last checked | Maintenance |\n| --- | --- | --- | ---: | --- | --- | --- | --- |\n"
body += "\n".join(source_rows) + "\n\n"
for _, group in sorted(groups.items()):
    source = group["source"]
    body += f"The registry pins `{source['repository']}` at commit `{source['commit']}`. Each downloaded skill retains its upstream license and copyright notices. The source project is independent and does not imply endorsement. Repository-level license metadata may be absent; per-skill license files are the evidence used for inclusion.\n\n"
body += "Other projects in `research/candidates.json` are discovery leads only. They are not imported, do not appear in the installable registry, and have not received a license or security review.\n"
(ROOT / "SOURCES.md").write_text(body, encoding="utf-8")
print(f"Generated README and SOURCES.md attribution for {len(groups)} upstream source(s).")
