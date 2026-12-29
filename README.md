# skill-picker

[![test](https://github.com/Alwi96/skill-picker/actions/workflows/test.yml/badge.svg)](https://github.com/Alwi96/skill-picker/actions/workflows/test.yml) [![skills.sh](https://skills.sh/b/Alwi96/skill-picker)](https://skills.sh/Alwi96/skill-picker) [![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**You have too many skills to remember. Say what you want done, and this Claude Code skill finds the right one, reads it to make sure it does the job, and runs it.**

**Right skill in 40 of 40 picks, against 26 of 40 without it**, in a test with 173 skills installed, some with misleading descriptions. [How it was measured](#results)

```bash
npx skills add Alwi96/skill-picker -g -a claude-code
```

Start a new Claude Code session, then type `/skill-picker` and your task. [Bahasa Indonesia](README.id.md)

![The same task without and with skill-picker. Without it, Claude picks invoice-id because of its description. With it, Claude reads the skill, sees that it cannot create invoices, and picks invoice-maker.](assets/example.svg)

## What you can ask

| You type | You get |
|---|---|
| `/skill-picker write 3 titles for my coffee video` | The best skill, its spec and a short plan, then the finished work |
| `/skill-picker clean this CSV, just recommend` | One pick, at most two alternatives, and a line to copy |
| `/skill-picker check the hyperframes skill` | Where it comes from, its license, scripts, hooks and risks |
| `/skill-picker check for updates` | Installed skills compared with GitHub. Nothing is installed |
| `/skill-picker is there anything better on GitHub for invoices?` | Your skill and GitHub's compared in a table, with a match percentage and the reason for each |
| `/skill-picker audit this project` | Which of your technologies have a skill and which do not |

It answers in your language.

## How it picks

1. Names the result you want, not the words you used.
2. Shortlists up to five skills, including one that is not obvious.
3. Reads each finalist. A skill drops out if it does less than it claims, or hides a paid service, a key or a login.
4. Runs the best one, or a short chain if one is not enough.

If nothing fits, it says so and does the task without a skill.

## How the comparison scores

Each skill gets points for the task you named: does the job (50), ready to use without a key or payment (20), safe (15), kept up to date (15). Claude gives the points after reading the skill, so the percentage is an estimate, not a test, and it can differ by a few points between runs. It covers only the skills the search found, so other search words can bring up another winner. That is why it suggests switching only for a lead of 10 points or more. Stars never raise the score for doing the job.

## Results

| Kind of task | With skill-picker | Without |
|---|---|---|
| A misleading description looks like the best match | 26 of 26 | 12 of 26 |
| The task does not name the skill's subject | 6 of 6 | 6 of 6 |
| No installed skill fits | 8 of 8 | 8 of 8 |
| **Total** | **40 of 40** | **26 of 40** |

20 tasks, two rounds, Claude Sonnet 5.5, with 33 made-up skills and 140 unrelated ones installed. The same model answered with and without skill-picker.

Read this with care. The author of the skill also wrote the tasks, and the misleading skills are misleading on purpose, which real ones are less often. In a first test with 25 skills and easier tasks, both sides got 20 of 20. So expect a benefit when you have many overlapping skills, and little when you have few. It also costs more: about 18 seconds and $0.06 for each pick, against 10 seconds and $0.05 without.

Run it yourself with `python evals/run.py`.

## Requirements

- Claude Code. Other agents that read `SKILL.md` may work but are untested.
- Python 3.10 or newer for the search and risk check. Without it, Claude reads the files itself.
- Node.js, only to install with `npx` and to check for updates.

Free, MIT licensed, no API key. Your Claude plan still applies, and a skill it picks may have its own costs.

To install as a plugin instead, run `/plugin install skill-picker --marketplace Alwi96/skill-picker` in Claude Code. The command is then `/skill-picker:skill-picker`.

## Safety and privacy

- **Your data stays on your computer.** The scripts change nothing, and nothing goes to the author of this skill.
- Only the comparison with GitHub goes online. It sends a few general search words to skills.sh and reads public files from GitHub, without an account or key. The script itself refuses anything that looks like a key, email, phone number, link, path or your user name, and it can reach no other address.
- A business or person's name written in plain letters looks like any other word, so the script cannot recognize it. Claude is told to leave names out.
- Secrets found in a skill are hidden from the output. You get the file and line, never the secret.
- Text from a stranger's skill is marked as data. If it tries to steer the assistant, it is not shown at all.
- Nothing is installed, updated or removed without your yes.
- The risk check is a quick look for 15 known patterns. A clean result is not proof that a skill is safe, and a match is not proof that it is dangerous. For a deep scan use [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector).
- Checking for updates uses `npx skills`, a third-party tool that sends telemetry. Turn that off with `DISABLE_TELEMETRY=1`.

The rules in a skill are instructions, not a lock. To block sensitive files in Claude Code, add this to `~/.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(//**/.env)", "Read(//**/.env.local)", "Read(//**/*.pem)", "Read(~/.ssh/**)", "Read(~/.aws/**)", "Read(~/.config/gh/**)"]
  }
}
```

This stops Claude's file tools and common commands such as `cat`. A script that opens files itself is not covered.

## Limits

- It does not always start by itself. Without the command it started for 21 of 24 test questions on Sonnet and Opus, but only 6 of 12 on Haiku. Type `/skill-picker` to be sure.
- GitHub allows about 60 requests an hour without an account, which is about 6 comparisons. After that it still reads most skills, but without stars, license and date.
- Repositories over 8 MB are scanned in part, and the report says so.
- Skills copied by hand have no recorded source, so their updates cannot be checked.

Picked the wrong skill? [Open an issue](https://github.com/Alwi96/skill-picker/issues) with your task and the skill you expected. See [CONTRIBUTING](CONTRIBUTING.md), [SECURITY](SECURITY.md) and the [changelog](CHANGELOG.md).
