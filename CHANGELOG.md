# Changelog

## 0.3.1

- A tempting skill that is rejected now comes with a short exact quote from its `SKILL.md`, so you can check the reason yourself. The best GitHub skill in a comparison gets one too.
- The test for slow patterns measures processor time, so a busy computer no longer fails it.

## 0.3.0

- Compares your installed skill with skills on GitHub in a table, with a match percentage and the reason for each. Ask for example "is there anything better on GitHub for invoices?".
- New `github_skills.py` finds the candidates and reads them without installing them. It needs no account or key.
- Stronger privacy. The search refuses anything that looks private before it is sent, can only reach three addresses, and hides secrets in all output. Text that tries to steer the assistant is not shown.
- The risk check knows more kinds of keys and secret files, no longer runs `git`, and does not follow a `SKILL.md` that links outside its folder.
- README says how often the skill starts by itself, including the weak result on Haiku.

## 0.2.1

- Starts by itself more often when you ask which skill to use or whether a skill is safe: 22 of 24 test questions, with no false starts in 12. The old description managed 10 of 16.
- Added `evals/trigger.py` to measure this.

## 0.2.0

- Reads the finalists' `SKILL.md` before choosing, because a description can promise more than the skill does.
- New `find_skills.py`: searches the full descriptions of installed skills and marks scripts, hooks, duplicates and skills only the user can start.
- Combines skills when one is not enough, with an order and a handoff for each step.
- Looks at the project's stack, or at a given web page, when the task is about it.
- New project audit: shows which technologies have no skill.
- Risk check covers 15 patterns instead of 8, reports hooks, separates tests and readmes, and can print JSON.
- Accuracy evaluation with 20 tasks and 25 made-up skills.
- Can be installed as a Claude Code plugin.
- Moved the skill to `skills/skill-picker/`.

## 0.1.0

- First release: picks a skill, shows its spec and plan, checks for risks and updates.
