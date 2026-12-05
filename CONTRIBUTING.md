# Contributing

## Add a skill

1. Identify a specific skill directory and full upstream commit SHA.
2. Confirm the license applies to that skill's files. Do not infer the license from a repository badge when the skill is separately licensed.
3. Review the skill instructions and every script or executable file. Look for credential access, network exfiltration, destructive commands, hidden prompt overrides, and dependency-install behavior.
4. Record original owner, author, URL, observed stars and date, license evidence, required tools, compatible agents, and review state.
5. Keep original license and copyright notices. Never mark a skill verified solely because its repository is popular.
6. Run `python scripts/validate.py` and `python -m unittest discover -s tests`.

Discovery records belong in `research/candidates.json` and stay non-installable until individually reviewed. Do not bulk-import repositories. Changes to upstream content require a new review and pin.
