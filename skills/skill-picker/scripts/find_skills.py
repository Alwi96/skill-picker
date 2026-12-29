"""List installed skills with their full descriptions, best match first.

Usage: python find_skills.py [--project <folder>] [keyword ...]

Without keywords it prints names only. Keywords match the start of a word.
Read-only and offline.
"""
import json
import re
import sys
from pathlib import Path

from inspect_skill import CODE, frontmatter, redact

LIMIT = 25


def load(path):
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def folders(home, project):
    """Yield (where, skill folder) for each place where agents keep skills."""
    for where, base in (("project", project), ("personal", home)):
        for tool in (".claude", ".agents", ".codex"):
            for manifest in sorted((base / tool / "skills").glob("*/SKILL.md")):
                yield where, manifest.parent
    for manifest in sorted((home / ".claude/skills/synced").glob("[!.]*/*/SKILL.md")):
        yield "synced", manifest.parent
    enabled = load(home / ".claude/settings.json").get("enabledPlugins", {})
    for plugin, installs in load(home / ".claude/plugins/installed_plugins.json").get("plugins", {}).items():
        if enabled.get(plugin):
            for install in installs:
                for manifest in sorted(Path(install["installPath"]).glob("skills/*/SKILL.md")):
                    yield "plugin " + plugin.split("@")[0], manifest.parent


def inventory(home, project):
    skills, seen = [], set()
    for where, folder in folders(home, project):
        real = folder.resolve()
        if real in seen:
            continue
        seen.add(real)
        # A SKILL.md that links elsewhere could make this print a private file.
        if (folder / "SKILL.md").resolve().parent != real:
            continue
        meta = frontmatter((folder / "SKILL.md").read_text("utf-8", errors="replace"))
        tags = []
        if any(f.suffix.lower() in CODE for f in [*folder.glob("*"), *folder.glob("scripts/*")]):
            tags.append("scripts")
        if "hooks" in meta:
            tags.append("HOOKS")
        if meta.get("disable-model-invocation", "").lower() == "true":
            tags.append("only the user can start it")
        skills.append({"name": meta.get("name") or folder.name, "description": redact(meta.get("description", "")),
                       "where": where, "path": str(folder), "tags": tags})
    names = [s["name"] for s in skills]
    for skill in skills:
        if names.count(skill["name"]) > 1:
            skill["tags"].append("installed more than once")
    return skills


def score(skill, keywords):
    total = 0
    for word in keywords:
        start = re.compile(r"(?<![a-z0-9])" + re.escape(word.lower()))
        total += 3 * bool(start.search(skill["name"].lower())) + bool(start.search(skill["description"].lower()))
    return total


if __name__ == "__main__":
    args, project = sys.argv[1:], Path.cwd()
    if "--project" in args:
        at = args.index("--project")
        if at + 1 == len(args):
            sys.exit(__doc__)
        project = Path(args[at + 1])
        del args[at:at + 2]
    sys.stdout.reconfigure(encoding="utf-8")
    found = inventory(Path.home(), project)
    if not args:
        print(f"{len(found)} skills on disk: " + ", ".join(sorted({s["name"] for s in found})))
        sys.exit()
    ranked = sorted(((score(s, args), s) for s in found), key=lambda pair: -pair[0])
    ranked = [s for points, s in ranked if points]
    for s in ranked[:LIMIT]:
        print(f"## {s['name']} [{', '.join([s['where'], *s['tags']])}]\n{s['description']}\n{s['path']}\n")
    print(f"{min(len(ranked), LIMIT)} of {len(ranked)} matches, {len(found)} skills on disk")
