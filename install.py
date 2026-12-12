#!/usr/bin/env python3
"""Small, review-first installer for the Universal Agent Skills registry."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parent
REGISTRY = ROOT / "registry" / "registry.json"
MANIFEST = ".universal-agent-skills.json"
USER_AGENT = "universal-agent-skills/0.1"
MAX_FILE = 2 * 1024 * 1024
MAX_FILES = 500
MAX_SKILL_BYTES = 20 * 1024 * 1024


def load_registry() -> dict:
    with REGISTRY.open(encoding="utf-8") as f:
        data = json.load(f)
    if data.get("schema_version") != 1:
        raise ValueError("Unsupported registry schema")
    return data


def agent_target(agent: dict, global_scope: bool, cwd: Path) -> Path:
    raw = agent["global_path"] if global_scope else agent["project_path"]
    raw = raw.replace("{home}", str(Path.home())).replace("{project}", str(cwd))
    return Path(raw).expanduser()


def request_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read(MAX_FILE + 1)
    except urllib.error.HTTPError as exc:
        parsed = urlsplit(url)
        gh = shutil.which("gh")
        if parsed.hostname != "api.github.com" or exc.code not in (401, 403) or not gh:
            raise
        # Let GitHub CLI apply its own credential handling; never read or print its token.
        endpoint = parsed.path.lstrip("/") + ("?" + parsed.query if parsed.query else "")
        result = subprocess.run([gh, "api", endpoint], capture_output=True, timeout=30, check=True)
        data = result.stdout[:MAX_FILE + 1]
    if len(data) > MAX_FILE:
        raise ValueError(f"Remote file exceeds {MAX_FILE} bytes: {url}")
    return data


def safe_relative_path(rel: str) -> PurePosixPath:
    """Validate a skill-relative POSIX path against traversal and Windows escapes."""
    if not rel or "\x00" in rel or "\\" in rel:
        raise ValueError(f"Unsafe relative path: {rel!r}")
    segments = rel.split("/")
    if any(seg in ("", ".", "..") or ":" in seg for seg in segments):
        raise ValueError(f"Unsafe relative path: {rel!r}")
    parsed = PurePosixPath(*segments)
    win = PureWindowsPath(rel)
    if parsed.is_absolute() or win.is_absolute() or win.drive or win.root or ".." in parsed.parts or ".." in win.parts:
        raise ValueError(f"Unsafe relative path: {rel!r}")
    return parsed


def resolve_dest_path(dest: Path, rel: str) -> Path:
    """Resolve a validated relative path inside dest and verify confinement."""
    parsed = safe_relative_path(rel)
    root = dest.resolve()
    out = root.joinpath(*parsed.parts).resolve()
    if out == root or not out.is_relative_to(root):
        raise ValueError(f"Path escapes destination directory: {rel!r}")
    return out


def fetch_skill(item: dict) -> dict[str, bytes]:
    src = item["source"]
    if not re.fullmatch(r"[0-9a-f]{40}", src["commit"]):
        raise ValueError(f"{item['id']}: source is not pinned to a full commit SHA")
    api = f"https://api.github.com/repos/{src['repository']}/git/trees/{src['commit']}?recursive=1"
    tree = json.loads(request_bytes(api))
    prefix = src["path"].strip("/") + "/"
    files: dict[str, bytes] = {}
    for entry in tree.get("tree", []):
        path = entry.get("path", "")
        if not path.startswith(prefix) or entry.get("type") != "blob":
            continue
        rel = path[len(prefix):]
        try:
            safe_relative_path(rel)
        except ValueError as exc:
            raise ValueError(f"Unsafe source path in {src['repository']}: {path}") from exc
        if entry.get("size", 0) > MAX_FILE:
            raise ValueError(f"Remote file too large: {path}")
        if len(files) >= MAX_FILES:
            raise ValueError(f"Skill contains more than {MAX_FILES} files")
        raw = f"https://raw.githubusercontent.com/{src['repository']}/{src['commit']}/{path}"
        files[rel] = request_bytes(raw)
        if sum(map(len, files.values())) > MAX_SKILL_BYTES:
            raise ValueError(f"Skill exceeds {MAX_SKILL_BYTES} total downloaded bytes")
    if not any(PurePosixPath(p).name.lower() == "skill.md" for p in files):
        raise ValueError(f"{item['id']}: source directory has no SKILL.md")
    if not any(PurePosixPath(p).name.lower().startswith("license") for p in files):
        raise ValueError(f"{item['id']}: no skill-level license file; refusing install")
    return files


def sha256(files: dict[str, bytes]) -> str:
    h = hashlib.sha256()
    for name, data in sorted(files.items()):
        h.update(name.encode()); h.update(b"\0"); h.update(data)
    return h.hexdigest()


def list_items(items: list[dict]) -> None:
    for item in items:
        print(f"{item['id']:<25} {item['category']:<18} {item['review_status']:<17} {item['description']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install reviewed Agent Skills without executing bundled scripts.")
    parser.add_argument("--agent", default="auto", help="Agent id, or auto")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="global_scope", action="store_true", help="Install to the user's agent directory")
    scope.add_argument("--project", dest="global_scope", action="store_false", help="Install to the current project (default)")
    parser.set_defaults(global_scope=False)
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--all", action="store_true", help="Select every installable reviewed skill")
    select.add_argument("--category")
    select.add_argument("--skill")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--search")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--force", action="store_true", help="Allow uninstall to remove modified tracked skill folders")
    parser.add_argument("--update", action="store_true", help="Update only skills tracked by this installer's manifest")
    parser.add_argument("--replace", action="store_true", help="Back up and replace existing skill folders")
    parser.add_argument("--include-community", action="store_true", help="Include community-reviewed skills (still previewed)")
    parser.add_argument("--yes", action="store_true", help="Confirm the install preview")
    args = parser.parse_args()
    try:
        data = load_registry()
        items = data["skills"]
        agents = data["agents"]
        if args.agent == "auto":
            selected_agents = [a for a in agents.values() if a.get("detect_paths") and any(Path(p.format(home=str(Path.home()), project=str(Path.cwd()))).exists() for p in a["detect_paths"])]
            if not selected_agents:
                print("No known agent detected. Choose --agent explicitly.", file=sys.stderr); return 2
        else:
            key = args.agent.lower()
            aliases = {a["cli_alias"].lower(): k for k, a in agents.items() if a.get("cli_alias")}
            key = aliases.get(key, key)
            if key not in agents:
                print(f"Unknown agent '{args.agent}'. Use --list to inspect skills; agent ids: {', '.join(agents)}", file=sys.stderr); return 2
            selected_agents = [agents[key]]

        if args.list or args.search:
            query = (args.search or "").lower()
            list_items([x for x in items if not query or query in (x["id"] + " " + x["category"] + " " + x["description"]).lower()])
            return 0

        if args.uninstall:
            candidates = []
            for agent in selected_agents:
                target = agent_target(agent, args.global_scope, Path.cwd())
                manifest_path = target / MANIFEST
                if not manifest_path.exists():
                    continue
                if manifest_path.is_symlink():
                    print(f"SKIP unsafe symlink manifest: {manifest_path}"); continue
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                for name, record in manifest.get("skills", {}).items():
                    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
                        print(f"SKIP invalid manifest skill id: {name}"); continue
                    folder = target / name
                    if folder.is_symlink():
                        print(f"SKIP symlink skill folder: {folder}"); continue
                    if folder.is_dir():
                        expected = record.get("files", {})
                        actual = {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob("*") if p.is_file()}
                        modified = actual != expected
                        if modified and not args.force:
                            print(f"SKIP modified skill folder (use --force to remove): {folder}"); continue
                        candidates.append((folder, manifest_path))
            if candidates and not args.yes:
                print("Uninstall preview:")
                for folder, _ in candidates: print(f"  remove {folder}")
                if input("Proceed with uninstall? [y/N] ").strip().lower() not in ("y", "yes"):
                    print("Cancelled."); return 0
            removed = 0
            manifests = set()
            for folder, manifest_path in candidates:
                shutil.rmtree(folder); removed += 1; manifests.add(manifest_path)
            for manifest_path in manifests:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest["skills"] = {name: rec for name, rec in manifest.get("skills", {}).items() if (manifest_path.parent / name).exists()}
                if manifest["skills"]: manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                else: manifest_path.unlink(missing_ok=True)
            print(f"Removed {removed} skill folder(s) tracked by this installer.")
            return 0

        allowed = {"verified"}
        if args.include_community: allowed.add("community-reviewed")
        chosen = [x for x in items if x.get("installable") and x.get("review_status") in allowed]
        if args.skill: chosen = [x for x in chosen if x["id"] == args.skill]
        elif args.category: chosen = [x for x in chosen if x["category"] == args.category]
        elif not args.all: parser.error("Choose --all, --category, --skill, --list, or --search")
        if args.skill and not chosen:
            print(f"Skill '{args.skill}' is unavailable, unreviewed, or not installable.", file=sys.stderr); return 2
        if not chosen:
            print("No reviewed installable skills matched."); return 0

        plan = [(a, i, agent_target(a, args.global_scope, Path.cwd())) for a in selected_agents for i in chosen if i["id"] in a["skills"]]
        print("Install preview (network downloads; no bundled scripts are executed):")
        for a, item, target in plan:
            print(f"  {a['id']}: {item['id']} -> {target / item['id']} [{item['source']['license']}]")
        if not args.yes:
            answer = input("Proceed with this install? [y/N] ").strip().lower()
            if answer not in ("y", "yes"): print("Cancelled."); return 0

        count = 0
        cache: dict[str, dict[str, bytes]] = {}
        for agent, item, target in plan:
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", item["id"]):
                raise ValueError(f"Unsafe skill id: {item['id']}")
            if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", item["source"]["repository"]):
                raise ValueError(f"Invalid GitHub repository identifier for {item['id']}")
            if item["id"] not in cache: cache[item["id"]] = fetch_skill(item)
            files = cache[item["id"]]
            digest = sha256(files)
            target.mkdir(parents=True, exist_ok=True)
            dest = target / item["id"]
            manifest_path = target / MANIFEST
            if manifest_path.is_symlink():
                raise ValueError(f"Refusing to write through symlink manifest: {manifest_path}")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"schema_version": 1, "skills": {}}
            tracked = item["id"] in manifest["skills"]
            if dest.is_symlink():
                print(f"SKIP symlink destination: {dest}"); continue
            if dest.exists() and not tracked and not args.replace:
                print(f"SKIP existing untracked folder: {dest}"); continue
            if dest.exists() and tracked and not args.update and not args.replace:
                print(f"SKIP already installed: {dest} (use --update to refresh)"); continue
            if dest.exists():
                if not (args.update or args.replace):
                    print(f"SKIP existing folder: {dest}"); continue
                backup = dest.with_name(dest.name + ".backup-" + datetime.now().strftime("%Y%m%d%H%M%S"))
                shutil.copytree(dest, backup, symlinks=True)
                shutil.rmtree(dest)
                print(f"Backup: {backup}")
            dest.mkdir()
            file_hashes = {}
            for rel, content in files.items():
                out = resolve_dest_path(dest, rel)
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(content)
                file_hashes[rel] = hashlib.sha256(content).hexdigest()
            manifest["skills"][item["id"]] = {"source": item["source"]["repository"], "commit": item["source"]["commit"], "sha256": digest, "files": file_hashes, "installed_at": datetime.now(timezone.utc).isoformat()}
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            count += 1
            missing = [dep for dep in item.get("dependencies", []) if shutil.which(dep) is None]
            if missing: print(f"Installed {item['id']}; optional dependencies not found on PATH: {', '.join(missing)}")
            else: print(f"Installed {item['id']} -> {dest}")
        print(f"Install complete: {count} skill(s).")
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, urllib.error.URLError) as exc:
        print(f"Error: {exc}", file=sys.stderr); return 1


if __name__ == "__main__":
    raise SystemExit(main())
