# Security policy

Third-party skill instructions are untrusted content until reviewed. A skill can manipulate the agent even if it contains no executable code.

## Install safeguards

- Registry downloads are pinned to a full commit SHA and constrained to one skill directory.
- The installer bounds per-file, per-skill, and file-count downloads, rejects unsafe relative paths and IDs, requires `SKILL.md` and a skill-level license file, and never runs downloaded code.
- Existing untracked folders are skipped. Tracked folders are backed up before explicit update/replacement.
- Uninstall checks tracked file hashes and preserves modified skill folders unless `--force` is explicit; symlink manifests and folders are skipped.
- Dependencies are reported only; they are never installed automatically.
- `--all` selects only `verified` entries. Community-reviewed entries require an explicit flag.

## Review checklist

Review every instruction and file for prompt injection, secret collection, data exfiltration, obfuscated content, destructive operations, credential handling, undeclared network calls, and unsafe dependency setup. Confirm the exact skill license and source commit. Static checks cannot prove safety; manual review status is not a security guarantee.

Report vulnerabilities privately to the repository maintainers once a contact address is configured. Until then, open a GitHub Security Advisory if the repository is hosted with private vulnerability reporting enabled, or disclose only the minimum needed in a public issue.
