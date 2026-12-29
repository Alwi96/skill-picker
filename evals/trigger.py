"""Measure whether skill-picker starts by itself when it should, and only then.

Usage: python evals/trigger.py [--model sonnet] [--jobs 8]

Uses the same made-up skills as run.py and one Claude call for each question.
"""
import argparse
import json
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from run import HERE, build


def started(folder, question, model):
    command = [shutil.which("claude") or "claude", "-p", question, "--model", model,
               "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
               "--tools", "Skill,Read,Glob,Grep", "--allowedTools", "Skill,Read,Glob,Grep",
               "--output-format", "stream-json", "--verbose"]
    try:
        output = subprocess.run(command, cwd=folder, capture_output=True, text=True, encoding="utf-8",
                                stdin=subprocess.DEVNULL, timeout=150).stdout
    except subprocess.TimeoutExpired:
        return None
    events = [json.loads(line) for line in output.splitlines() if line.startswith("{")]
    if not any(event.get("type") == "result" for event in events):
        return None
    return any(part.get("name") == "Skill" and part["input"].get("skill") == "skill-picker"
               for event in events if event.get("type") == "assistant" for part in event["message"]["content"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--jobs", type=int, default=8)
    options = parser.parse_args()
    groups = json.loads((HERE / "trigger.json").read_text("utf-8"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, ThreadPoolExecutor(options.jobs) as pool:
        folder = build(Path(tmp), "with", 140)
        jobs = {group: [(q, pool.submit(started, folder, q, options.model)) for q in questions]
                for group, questions in groups.items()}
        for group, asked in jobs.items():
            wanted = group == "should start"
            answers = [(q, job.result()) for q, job in asked]
            print(f"{group}: {sum(a is wanted for _, a in answers)}/{len(answers)} right")
            for question, answer in answers:
                if answer is not wanted:
                    print(f"  {'error' if answer is None else 'wrong'}: {question}")
