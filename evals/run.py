"""Measure how often the right skill is picked, with and without skill-picker.

Usage: python evals/run.py [--model sonnet] [--runs 1] [--jobs 5] [--filler 140]

Each case asks Claude Code to choose among the made-up skills in skills.json, plus
unrelated filler skills. With many skills installed, Claude Code shortens their
descriptions, which is when picking gets hard.
Uses your Claude plan or API credit: 2 calls for each case and run.
"""
import argparse
import itertools
import json
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "skills/skill-picker"
ENDING = " Recommend only, do not do the task. End with one line: PICK: <skill name>, or PICK: none if no installed skill fits."
ASK = {
    "with": "/skill-picker {task}" + ENDING,
    "without": "Which of my installed skills fits this task best? {task}" + ENDING,
}


def filler(count):
    tools = ("slack jira stripe shopify hubspot notion asana trello zendesk salesforce mailchimp airtable figma sentry "
             "datadog grafana jenkins terraform ansible kubernetes docker redis kafka mongodb elasticsearch supabase "
             "firebase twilio sendgrid algolia contentful wordpress magento odoo xero").split()
    jobs = {"setup": "Connects a project to", "sync": "Copies records to and from", "audit": "Checks the settings of",
            "report": "Builds a weekly summary from"}
    for tool, (job, does) in list(itertools.product(tools, jobs.items()))[:count]:
        yield f"{tool}-{job}", (f"{does} {tool.title()}. Use when the user mentions {tool.title()} or asks to {job} it, wants to "
                                f"know what changed there, or needs its data in another tool. Covers sign-in, limits and errors.",
                                f"{does} {tool.title()} through its public API.")


def build(root, arm, extra):
    skills = root / arm / ".claude/skills"
    made_up = json.loads((HERE / "skills.json").read_text("utf-8"))
    for name, (description, body) in {**made_up, **dict(filler(extra))}.items():
        (skills / name).mkdir(parents=True)
        (skills / name / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: {json.dumps(description)}\n---\n\n# {name}\n\n{body}\n", "utf-8")
    if arm == "with":
        shutil.copytree(SKILL, skills / "skill-picker", ignore=shutil.ignore_patterns("__pycache__"))
    return root / arm


def ask(folder, arm, case, model, retry=True):
    # Only project settings, so the skills and hooks of the person running this do not leak in.
    command = [shutil.which("claude") or "claude", "-p", ASK[arm].format(task=case["task"]), "--model", model,
               "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
               "--tools", "Skill,Read,Glob,Grep", "--allowedTools", "Skill,Read,Glob,Grep", "--output-format", "json"]
    try:
        done = subprocess.run(command, cwd=folder, capture_output=True, text=True, encoding="utf-8",
                              stdin=subprocess.DEVNULL, timeout=150)
        reply = json.loads(done.stdout)
    except (subprocess.TimeoutExpired, ValueError) as error:
        if retry:
            return ask(folder, arm, case, model, retry=False)
        return {"id": case["id"], "kind": case["kind"], "arm": arm, "pick": f"ERROR {type(error).__name__}", "ok": None}
    picks = re.findall(r"PICK:\W*([\w-]+)", reply.get("result") or "")
    pick = picks[-1].lower() if picks else "no answer"
    return {"id": case["id"], "kind": case["kind"], "arm": arm, "pick": pick, "ok": pick in case["expect"],
            "seconds": round(reply.get("duration_ms", 0) / 1000), "usd": reply.get("total_cost_usd", 0)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=5)
    parser.add_argument("--filler", type=int, default=140)
    options = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_text("utf-8"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        folders = {arm: build(Path(tmp), arm, options.filler) for arm in ASK}
        with ThreadPoolExecutor(options.jobs) as pool:
            jobs = [pool.submit(ask, folders[arm], arm, case, options.model)
                    for _ in range(options.runs) for case in cases for arm in ASK]
            results = [job.result() for job in jobs]
    (HERE / "results.json").write_text(json.dumps({"model": options.model, "filler": options.filler, "runs": options.runs, "results": results}, indent=1), "utf-8")
    for arm in ASK:
        mine = [r for r in results if r["arm"] == arm and r["ok"] is not None]
        print(f"\n{arm} skill-picker: {sum(r['ok'] for r in mine)}/{len(mine)} right, "
              f"{sum(r['arm'] == arm and r['ok'] is None for r in results)} errors, "
              f"{sum(r['seconds'] for r in mine) / max(len(mine), 1):.0f} s and ${sum(r['usd'] for r in mine) / max(len(mine), 1):.3f} each")
        for kind in dict.fromkeys(c["kind"] for c in cases):
            group = [r for r in mine if r["kind"] == kind]
            print(f"  {kind}: {sum(r['ok'] for r in group)}/{len(group)}")
    for r in results:
        if not r["ok"]:
            print(f"  miss [{r['arm']}] {r['id']}: {r['pick']}")


if __name__ == "__main__":
    main()
