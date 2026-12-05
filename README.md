# Universal Agent Skills

An open, review-first registry and installer for reusable Agent Skills. It keeps a small metadata index in context and fetches a selected skill only when asked. Skills are pinned to upstream commits and retain upstream license files and attribution.

> **Early release:** the current catalog contains five manually reviewed skills from one upstream project. A 200-result GitHub discovery list is included as research leads; those leads are not individually vetted or installable. Do not treat a high star count as a safety review.

## Install

Requires Python 3.10+ and network access for fetching source files. The installer uses only the Python standard library. It downloads files from GitHub and never executes scripts bundled with a skill.

```bash
python install.py --list
python install.py --agent codex --skill frontend-design
python install.py --agent claude-code --category ui-ux
python install.py --agent auto --all
```

The first command that writes files prints a plan and asks before proceeding. Use `--yes` to accept the plan in automation. Existing untracked skill folders are skipped. Replacing a folder requires `--update` (only installer-tracked folders) or `--replace`; either makes a timestamped backup. Uninstallation removes only skill folders recorded in this installer's manifest, and modified folders are kept unless `--force` is supplied.

Project scope is the default. Add `--global` for the user's agent directory. To remove this installer’s tracked skills, run `python install.py --agent codex --uninstall` (add `--global` if installed globally).

### Windows PowerShell

```powershell
py -3 .\install.py --agent codex --skill frontend-design
py -3 .\install.py --agent claude-code --all --global
```

### macOS / Linux

```sh
python3 install.py --agent codex --skill frontend-design
python3 install.py --agent auto --all --global
```

Review a skill's source and license before installing it. Some skills describe workflows that expect tools or software beyond this installer. Skill dependencies are informational and are never installed automatically.

## Agents and adapters

The registry currently maps these nine agent IDs to documented skill directories: Claude Code, Codex, Antigravity, Cursor, GitHub Copilot, Windsurf, Gemini CLI, Cline, and Roo Code. The mappings are explicit in [`registry/registry.json`](registry/registry.json). Agent releases change; re-check the upstream documentation before relying on a global path. `--agent auto` detects existing configuration directories and can detect more than one agent.

The installer adapts paths only. It does not translate proprietary command, tool, or plugin formats. Catalog skills use the open `SKILL.md` directory format; a skill whose instructions assume agent-specific tools may still need adaptation.

## Low-token design

`registry/registry.json` is the compact canonical discovery index. `registry/categories.json`, `registry/agents.json`, and `registry/compatibility.json` are generated indexes. Keep descriptions short; agents should search the index and read only the selected skill's `SKILL.md` and referenced files. Never preload every skill into a global rules file. See [`docs/low-token-mode.md`](docs/low-token-mode.md).

## Catalog

| Skill | Category | License | Source | Review |
| --- | --- | --- | --- | --- |
| algorithmic-art | image-design | Apache-2.0 | [anthropics/skills](https://github.com/anthropics/skills) | verified, manual review |
| frontend-design | ui-ux | Apache-2.0 | [anthropics/skills](https://github.com/anthropics/skills) | verified, manual review |
| mcp-builder | automation | Apache-2.0 | [anthropics/skills](https://github.com/anthropics/skills) | verified, manual review |
| webapp-testing | software-development | Apache-2.0 | [anthropics/skills](https://github.com/anthropics/skills) | verified, manual review |
| skill-creator | agent-development | Apache-2.0 | [anthropics/skills](https://github.com/anthropics/skills) | verified, manual review |

## Source directory

| Project | Owner | Link | Stars (checked 2026-12-05) | License evidence | Imported skills | Maintained |
| --- | --- | --- | ---: | --- | --- | --- |
<!-- SOURCE-REPOSITORY-TABLE:START -->
| skills | Anthropic | [anthropics/skills](https://github.com/anthropics/skills) | 204,442 | Apache-2.0 skill-level license files | algorithmic-art, frontend-design, mcp-builder, skill-creator, webapp-testing | Active; last checked, not archived |
<!-- SOURCE-REPOSITORY-TABLE:END -->

Star count and maintenance state are snapshots, not endorsements. The upstream project is not affiliated with or endorsing this repository. See [`SOURCES.md`](SOURCES.md) for provenance and [`research/REPORT.md`](research/REPORT.md) for scope and methodology.

## Security and licensing

Only catalog entries marked `verified` are selected by `--all`. `community-reviewed` requires `--include-community`; pending or blocked entries are never installed. Verification means the pinned files, metadata, skill-level license, and visible instructions received a basic manual review. It is not a guarantee that natural-language instructions are harmless. See [`SECURITY.md`](SECURITY.md).

Do not install skills from the discovery backlog directly through this tool. Each inclusion needs a pinned source, license check, content review, and attribution entry. No paid or proprietary skill is included.

## Contributing

Submit the exact repository, commit SHA, skill subdirectory, applicable license evidence, required software/accounts, agent compatibility evidence, and security review notes. Keep third-party copyright and license files intact. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

This repository's original code and documentation are MIT licensed. Imported skills retain their own licenses. See [`LICENSE`](LICENSE) and each skill's included license file.

## Roadmap

- Expand the manually reviewed catalog, keeping source pins and license checks current.
- Add source update detection and review reports without auto-importing changes.
- Add agent-specific smoke checks against real supported releases.
- Add optional lockfile verification and stronger static prompt-injection scanning.
- Improve candidate discovery to reduce search false positives.
