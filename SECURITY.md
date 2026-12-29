# Security

Report a vulnerability privately through **Security > Report a vulnerability** on the GitHub repository. If that button is missing, open an issue that says only that you found a problem, without details.

## What this skill does on your computer

- The two scripts read skill folders and Claude Code's plugin list. They use no network and write nothing.
- `find_skills.py` reads `enabledPlugins` from `~/.claude/settings.json` and prints nothing else from that file.
- `inspect_skill.py` reports where a secret was found, never the secret.
- Checking for updates runs `npx skills`, a third-party tool that uses the network and sends telemetry. Turn that off with `DISABLE_TELEMETRY=1`.

The rules in `SKILL.md` are instructions to the model, not a sandbox. The risk check looks for known patterns, so a clean result does not prove that a skill is safe.
