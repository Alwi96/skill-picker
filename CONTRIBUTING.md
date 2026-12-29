# Contributing

The most useful contribution is a wrong pick. Open an issue with the task you typed, the skill that was chosen, and the one you expected. Remove private details first.

To change the skill:

1. Edit `skills/skill-picker/`. Keep `SKILL.md` short: every line is read on each use.
2. Run `python tests/test_scripts.py`. It needs no packages.
3. If you changed how a skill is chosen, run `python evals/run.py` before and after, and put both results in the pull request. It uses your Claude plan. If you changed the `description`, do the same with `python evals/trigger.py`.
4. Add a wrong pick you fixed to `evals/cases.json`.
