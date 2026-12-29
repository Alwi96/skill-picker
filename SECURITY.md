# Security

Report a vulnerability privately through **Security > Report a vulnerability** on the GitHub repository. If that button is missing, open an issue that says only that you found a problem, without details.

## What this skill does on your computer

- The scripts read skill folders and Claude Code's plugin list, and write nothing.
- Only `github_skills.py` uses the network. It sends the search words to skills.sh and reads public files from GitHub, without an account or key. It downloads text to show, and installs or runs none of it.
- Before sending, that script refuses keys, emails, phone numbers, links, paths, long numbers and your user or computer name. It can only reach `skills.sh`, `api.github.com` and `raw.githubusercontent.com`, also after a redirect. A name in plain letters cannot be recognized, so `SKILL.md` tells Claude to leave names out.
- Text from the internet is marked on every line. A file with wording that tries to steer an assistant is not shown.
- A `SKILL.md` that links to a file outside its folder is not read, and no script starts another program.
- Everything printed passes through a filter that hides known kinds of secrets.
- `find_skills.py` reads `enabledPlugins` from `~/.claude/settings.json` and prints nothing else from that file.
- Checking for updates runs `npx skills`, a third-party tool that uses the network and sends telemetry. Turn that off with `DISABLE_TELEMETRY=1`.

The rules in `SKILL.md` are instructions to the model, not a sandbox. The risk check looks for known patterns, so a clean result does not prove that a skill is safe.
