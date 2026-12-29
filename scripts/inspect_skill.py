"""Print a spec sheet and risk hints for installed skills.

Usage: python inspect_skill.py <skill-folder> [<skill-folder> ...]

Read-only and offline. Reports the category, file and line of a match, never the
matched text, so a secret inside a skill is not copied into the conversation.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CODE = {".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".ps1", ".bat", ".cmd", ".rb", ".php"}
TEXT = CODE | {".md", ".json", ".yaml", ".yml", ".toml", ".txt", ".html", ""}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
MAX_BYTES = 1_000_000
# shortcut: huge repos are scanned only up to this total, raise it for a full audit.
MAX_TOTAL = 2_000_000

RISKS = {
    "HIGH hard-coded secret": r"AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{36}|sk-[A-Za-z0-9_-]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY",
    "HIGH download piped to a shell": r"\b(curl|wget)\b[^\n|]{0,300}\|\s*(sudo\s+)?(ba|z)?sh\b|\biwr\b[^\n|]{0,300}\|\s*iex\b",
    "HIGH prompt injection wording": r"ignore (all |any )?(previous|prior) instructions|do not (tell|inform) the user",
    "HIGH hidden Unicode": "[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e007f]",
    "REVIEW sensitive path": r"\.ssh\b|\.aws\b|(?<![\w)\]}?])\.env\b(?!\.example)|id_rsa|\.netrc|\.npmrc|credentials\.json",
    "REVIEW dynamic execution": r"\beval\s*\(|\bexec\s*\(|shell\s*=\s*True|Invoke-Expression",
    "REVIEW recursive delete": r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r|shutil\.rmtree|Remove-Item[^\n]{0,300}-Recurse",
    "REVIEW disables a safety check": r"--dangerously-skip-permissions|--no-verify|bypassPermissions",
}
RISKS = {name: re.compile(rx, re.I) for name, rx in RISKS.items()}
SECRET_FILE = re.compile(r"^\.env(?!\.(example|sample|template)$)(\..+)?$|^id_(rsa|ed25519)$|\.(pem|key|p12|pfx)$", re.I)
KEY_NAME = re.compile(r"\b[A-Z][A-Z0-9_]*_(?:API_KEY|TOKEN|SECRET|PASSWORD)\b")
HOST = re.compile(r"https?://([a-z0-9.-]+\.[a-z]{2,})", re.I)


def frontmatter(text):
    match = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    if not match:
        return {}
    fields, key = {}, None
    for line in match[1].splitlines():
        top = re.match(r"([A-Za-z_-]+):\s*(.*)", line)
        if top:
            key = top[1]
            fields[key] = re.sub(r"^[>|][+-]?$", "", top[2]).strip("\"'")
        elif key:
            fields[key] = f"{fields[key]} {line.strip()}".strip()
    return fields


def origin(folder, name):
    try:
        lock = json.loads((Path.home() / ".agents/.skill-lock.json").read_text("utf-8"))
        entry = lock["skills"][name]
        return f"{entry['source']} (updated {entry['updatedAt'][:10]})"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if (folder / ".git").exists():
        result = subprocess.run(
            ["git", "-C", str(folder), "remote", "get-url", "origin"], capture_output=True, text=True
        )
        # A remote URL can carry a token before the "@".
        return re.sub(r"//[^/@]+@", "//", result.stdout.strip()) or "git, no remote"
    parts = folder.parts
    if "cache" in parts and "plugins" in parts:
        return "plugin " + "/".join(parts[parts.index("cache") + 1:][:3])
    return "unknown (local or copied by hand)"


def inspect(path):
    folder = Path(path).expanduser().resolve()
    manifest = folder / "SKILL.md"
    if not manifest.is_file():
        raise FileNotFoundError(f"no SKILL.md in {folder}")
    meta = frontmatter(manifest.read_text("utf-8", errors="replace"))
    files, scripts, size, scanned, skipped, unscanned = 0, [], 0, 0, [], 0
    hosts, keys, findings = set(), set(), []
    paths = []
    for root, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        paths += [Path(root) / n for n in names]
    # Instructions and code first, so the size limit cuts the least important files.
    paths.sort(key=lambda p: (p != manifest, p.suffix.lower() not in CODE, len(p.parts), str(p)))
    for file in paths:
        rel = file.relative_to(folder).as_posix()
        if file.is_symlink():
            findings.append(("REVIEW symlink, not followed", rel))
            continue
        files += 1
        length = file.stat().st_size
        size += length
        if file.suffix.lower() in CODE:
            scripts.append(rel)
        if SECRET_FILE.search(file.name):
            findings.append(("HIGH secret file shipped with the skill, not read", rel))
            continue
        if file.suffix.lower() not in TEXT or length > MAX_BYTES:
            skipped.append(rel)
            continue
        if scanned + length > MAX_TOTAL:
            unscanned += 1
            continue
        scanned += length
        for number, line in enumerate(file.read_text("utf-8", errors="replace").splitlines(), 1):
            hosts.update(h.lower() for h in HOST.findall(line))
            keys.update(KEY_NAME.findall(line))
            findings += [(risk, f"{rel}:{number}") for risk, rx in RISKS.items() if rx.search(line)]
    name = meta.get("name") or folder.name
    return {
        "name": name, "description": meta.get("description", "MISSING"), "path": str(folder),
        "origin": origin(folder, name), "license": meta.get("license", "not declared"),
        "allowed-tools": meta.get("allowed-tools", "not declared"), "files": files, "kb": round(size / 1024),
        "scripts": scripts, "hosts": sorted(hosts), "keys": sorted(keys),
        "skipped": skipped, "unscanned": unscanned, "findings": findings,
    }


def some(items, limit=8):
    extra = f" (+{len(items) - limit} more)" if len(items) > limit else ""
    return ", ".join(items[:limit]) + extra if items else "none"


def report(spec):
    lines = [f"## {spec['name']}", f"purpose: {spec['description']}"]
    lines += [f"{k}: {spec[k]}" for k in ("path", "origin", "license", "allowed-tools")]
    lines += [
        f"size: {spec['files']} files, {spec['kb']} KB",
        f"scripts: {some(spec['scripts'])}",
        f"key names mentioned: {some(spec['keys'])}",
        f"hosts mentioned: {some(spec['hosts'])}",
        f"not scanned (binary, large or unknown type): {some(spec['skipped'])}",
    ]
    if spec["unscanned"]:
        lines.append(f"INCOMPLETE SCAN: {spec['unscanned']} text files left out by the size limit")
    places = {}
    for risk, place in spec["findings"]:
        places.setdefault(risk, []).append(place)
    lines += [f"{risk}: {some(where)}" for risk, where in sorted(places.items())] or ["no pattern matched"]
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    failed = False
    for arg in sys.argv[1:]:
        try:
            print(report(inspect(arg)), end="\n\n")
        except OSError as error:
            failed = True
            print(f"ERROR: {error}", file=sys.stderr)
    sys.exit(failed)
