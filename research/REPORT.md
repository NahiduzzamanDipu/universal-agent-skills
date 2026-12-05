# Research report — 2026-12-05

## Summary

- **200 candidate records** collected from GitHub repository search API (`agent skills in:readme`, top two pages sorted by stars).
- **5 individual skills included**, all from `anthropics/skills`, pinned to commit `c82f95bc9d46711013adb11f692bcd915f559ce0`.
- **1 source repository included**; its observed GitHub star count was **204,442** on 2026-12-05 (the only included source above 50,000 stars).
- **5/5 included skills have Apache-2.0 license text** in their own directory and were checked against their source files.
- **9 path adapters** are represented in the registry. Unit tests check each adapter's project path; this does not assert successful discovery in every agent version.
- **5 skills** received a limited manual/static visible-text check for shell deletion/download-pipe patterns and common prompt-override phrases. This is not a malware audit.

## Method

GitHub's public API supplied candidate repository names, URLs, descriptions, star counts, license metadata, archive flags, and push times. The exact query and per-result status are retained in `candidates.json`. The search is a discovery stage: README keyword matching produces false positives and results are not all repositories dedicated to skills. The candidate list records `discovered; individual file/license/security review pending`, and none of these entries are installable by default.

For the included source, the GitHub repository metadata and recursive tree were checked at the recorded date. The five skill directories were read at a pinned commit. Each has a `SKILL.md` and Apache-2.0 `LICENSE.txt`. The skill text was checked for obvious destructive shell commands, download-and-execute patterns, and common prompt-injection phrases. `mcp-builder` references optional npm tooling in examples; the installer does not install or execute it. These checks do not prove that natural-language instructions are safe or compatible with every host.

The current starter set is not a claim to have evaluated the entire 200-result list. The shortlist prioritizes provenance, a skill-level license, and useful workflows that fit the open directory format. No project is represented as endorsing this repository.

## Included skills by category

| Category | Count | Skills |
| --- | ---: | --- |
| image-design | 1 | algorithmic-art |
| ui-ux | 1 | frontend-design |
| automation | 1 | mcp-builder |
| software-development | 1 | webapp-testing |
| agent-development | 1 | skill-creator |

## Research limits and next steps

Search results can contain unrelated repositories; star counts are snapshots and can change. Licenses in the backlog are repository metadata, not evidence that individual skills are licensed for redistribution. Before import, inspect exact skill files, history, scripts, per-directory license terms, dependencies, and supported-agent behavior. Expand the catalog only after those checks; the scheduled workflow records upstream movement and never imports it automatically.
