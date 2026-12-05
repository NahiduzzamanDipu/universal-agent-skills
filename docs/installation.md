# Installer reference

Use Python 3.10+. Run from the repository root. The CLI supports `--list`, `--search TEXT`, `--all`, `--category ID`, `--skill ID`, `--agent ID|auto`, `--global`, `--project`, `--update`, `--replace`, `--include-community`, and `--uninstall`.

Installation fetches the skill directory at its recorded commit via GitHub's tree and raw file endpoints. It requires a full SHA pin, `SKILL.md`, and a skill-level license file, with limits on file count and bytes. It does not clone repositories, invoke package managers, or execute skill scripts. A manifest tracks source commit and per-file digests. Existing untracked destinations are skipped. An update backs up the tracked folder first. Uninstall preserves modified folders unless `--force` is explicitly set.

`--agent auto` detects existing config roots and may select multiple agents; pass an explicit ID to avoid ambiguity. Directory mappings are in the registry. Agents can change discovery behavior; consult their current docs before global installs.
