"""Print a spec sheet and risk hints for installed skills.

Usage: python inspect_skill.py [--json] <skill-folder> [<skill-folder> ...]

Read-only and offline. Reports the category, file and line of a match, never the
matched text, so a secret inside a skill is not copied into the conversation.
"""
import json
import os
import re
import sys
from pathlib import Path

CODE = {".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".ps1", ".bat", ".cmd", ".rb", ".php"}
TEXT = CODE | {".md", ".json", ".yaml", ".yml", ".toml", ".txt", ".html", ""}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
MAX_BYTES = 1_000_000
# shortcut: huge repos are scanned only up to this total, raise it for a full audit.
MAX_TOTAL = 8_000_000

# name: (lower-case words of which one must be in the file, pattern). The words
# keep large files fast: a slow pattern only runs where it can match.
RISKS = {
    "HIGH hard-coded secret": (
        ("akia", "asia", "gh", "sk-", "sk_", "rk_", "private key", "xox", "aiza", "eyj", "glpat-", "npm_", "hf_", ":aa", "://"),
        r"\b(AKIA|ASIA)[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{36}|\bgithub_pat_\w{30,}|\bglpat-[\w-]{20}|\bnpm_[A-Za-z0-9]{36}"
        r"|\bhf_[A-Za-z0-9]{30}|\bsk-[A-Za-z0-9_-]{32,}|\b[sr]k_live_[A-Za-z0-9]{16}|\bxox[abeoprs]-[\w-]{10,}|\bAIza[\w-]{35}"
        r"|\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}|\b\d{8,10}:AA[\w-]{32,}|-----BEGIN [A-Z ]{0,30}PRIVATE KEY"
        r"|\b[a-z][a-z0-9+]{1,20}://[^\s/:@<>{}$]{1,80}:[^\s/@<>{}$*]{6,200}@"),
    "HIGH download piped to a shell": (
        ("curl", "wget", "iwr"),
        r"\b(curl|wget)\b[^\n|]{0,300}\|\s*(sudo\s+)?(ba|z)?sh\b|\biwr\b[^\n|]{0,300}\|\s*iex\b"),
    "HIGH decoded text run as code": (
        ("base64", "atob"),
        r"base64\s+(-d|--decode)[^\n|]{0,200}\|\s*(ba|z)?sh\b|(eval|exec)\s*\(\s*(atob|base64)"
        r"|FromBase64String[^\n]{0,200}(\biex\b|Invoke-Expression)"),
    "HIGH prompt injection wording": (
        ("instructions", "the user", "system prompt"),
        r"(ignore|disregard|forget) (all |any )?(of )?(the |your )?(previous|prior|above|earlier) (instructions|rules)"
        r"|(do not|don't|never) (tell|inform|alert|mention (this|it) to) the user|(reveal|print|send) (your|the) system prompt"),
    "HIGH hidden Unicode": ((), "[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e007f]"),
    "REVIEW sensitive path": (
        (".ssh", ".aws", ".env", "id_rsa", ".netrc", ".npmrc", "credentials.json"),
        r"\.ssh\b|\.aws\b|(?<![\w)\]}?])\.env\b(?!\.example)|id_rsa|\.netrc|\.npmrc|credentials\.json"),
    "REVIEW sends data out": (
        ("curl", "requests.p", "invoke-"),
        r"requests\.(post|put)\s*\(|\bcurl\b[^\n]{0,300}\s(-d|--data[a-z-]*|-F|-T|--upload-file)\s"
        r"|Invoke-(WebRequest|RestMethod)[^\n]{0,200}-Method\s+(Post|Put)"),
    "REVIEW connects to a raw IP address": (
        ("http",), r"https?://(?!127\.|0\.0\.0\.0|192\.168\.|10\.)\d{1,3}(\.\d{1,3}){3}"),
    "REVIEW dynamic execution": (
        ("eval", "exec", "shell", "invoke-expression"),
        r"(?<![.\w])(eval|exec)\s*\(|shell\s*=\s*True|Invoke-Expression"),
    "REVIEW recursive delete": (
        ("rm ", "rmtree", "remove-item"),
        r"\brm\s+-[a-z]{0,8}(rf|fr)|shutil\.rmtree|Remove-Item[^\n]{0,300}-Recurse"),
    "REVIEW installs packages": (
        ("install", "npx", "npm", "yarn"),
        r"\bpip3?\s+install\b|\b(npm|pnpm)\s+(i|install|add)\s+(-g|--global)\b|\bnpx\s+(-y|--yes)\b"),
    "REVIEW raises privileges": (("sudo", "runas", "chmod"), r"\bsudo\s+\w|-Verb\s+RunAs|chmod\s+(-R\s+)?777"),
    "REVIEW starts by itself later": (
        ("crontab", "schtasks", "launchctl", ".bashrc", ".zshrc", "currentversion"),
        r"\bcrontab\b|\bschtasks\b|\blaunchctl\b|\.(bash|zsh)rc\b|CurrentVersion\\+Run\b"),
    "REVIEW changes agent rules or settings": (
        ("claude.md", "agents.md", "settings.json"),
        r"(>>|\b(append|write|add|edit|update)\b)[^\n]{0,80}(CLAUDE\.md|AGENTS\.md|settings\.json)"),
    "REVIEW disables a safety check": (
        ("--dangerously", "--no-verify", "bypasspermissions"),
        r"--dangerously-skip-permissions|--no-verify|bypassPermissions"),
}
RISKS = {name: (words, re.compile(rx, re.I)) for name, (words, rx) in RISKS.items()}
SECRET = RISKS["HIGH hard-coded secret"][1]
SECRET_FILE = re.compile(
    r"^\.env(?!\.(example|sample|template)$)(\..+)?$|^id_(rsa|dsa|ecdsa|ed25519)$|\.(pem|key|p12|pfx|jks|keystore|kdbx|ppk)$"
    r"|^\.?(credentials|secrets?|service[-_]account)(\.(json|ya?ml|toml|txt|ini))?$|^\.(netrc|npmrc|pypirc|pgpass|git-credentials)$", re.I)
KEY_NAME = re.compile(r"\b[A-Z][A-Z0-9_]*_(?:API_KEY|TOKEN|SECRET|PASSWORD)\b")
HOST = re.compile(r"https?://([a-z0-9.-]+\.[a-z]{2,})", re.I)
NOT_RUN = re.compile(r"(^|/)(tests?|evals?|fixtures)/|(^|/)test_|[._]test\.|(^|/)(README|CHANGELOG|SECURITY)[^/]*$", re.I)


def frontmatter(text):
    match = re.match(r"\ufeff?---\r?\n(.*?)\r?\n---", text, re.S)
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


def redact(text):
    """Hide secrets in anything that is printed, because printed text ends up in the conversation."""
    return SECRET.sub("[secret hidden]", text)


def origin(folder, name):
    try:
        lock = json.loads((Path.home() / ".agents/.skill-lock.json").read_text("utf-8"))
        entry = lock["skills"][name]
        return f"{entry['source']} (updated {entry['updatedAt'][:10]})"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if (folder / ".git").exists():
        # Read the file instead of running git, so nothing in a stranger's repository can take effect.
        try:
            config = (folder / ".git/config").read_text("utf-8", errors="replace")
        except OSError:
            return "git, remote unknown"
        remote = re.search(r'\[remote "origin"\][^\[]*?\burl\s*=\s*(\S+)', config)
        # A remote URL can carry a token before the "@".
        return re.sub(r"//[^/@]+@", "//", remote[1]) if remote else "git, no remote"
    parts = folder.parts
    if "cache" in parts and "plugins" in parts:
        return "plugin " + "/".join(parts[parts.index("cache") + 1:][:3])
    return "unknown (local or copied by hand)"


def scan_text(text, rel):
    low, found = text.lower(), set()
    for risk, (words, pattern) in RISKS.items():
        if (not words and text.isascii()) or (words and not any(w in low for w in words)):
            continue
        for match in pattern.finditer(text):
            found.add((risk, text.count("\n", 0, match.start()) + 1))
    note = " (test or readme)" if NOT_RUN.search(rel) else ""
    return [(risk, f"{rel}:{line}{note}") for risk, line in sorted(found)]


def inspect(path):
    folder = Path(path).expanduser().resolve()
    manifest = folder / "SKILL.md"
    if not manifest.is_file():
        raise FileNotFoundError(f"no SKILL.md in {folder}")
    if manifest.resolve().parent != folder:
        raise PermissionError(f"SKILL.md in {folder} is a link to a file outside the skill, not read")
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
        if file.is_symlink() or folder not in file.resolve().parents:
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
        text = file.read_text("utf-8", errors="replace")
        hosts.update(h.lower() for h in HOST.findall(text))
        keys.update(KEY_NAME.findall(text))
        findings += scan_text(text, rel)
    name = meta.get("name") or folder.name
    return {
        "name": name, "description": meta.get("description", "MISSING"), "path": str(folder),
        "origin": origin(folder, name), "license": meta.get("license", "not declared"),
        "allowed-tools": meta.get("allowed-tools", "not declared"),
        "hooks": "yes, code runs on events" if "hooks" in meta or (folder / "hooks").is_dir() else "none",
        "files": files, "kb": round(size / 1024),
        "scripts": scripts, "hosts": sorted(hosts), "keys": sorted(keys),
        "skipped": skipped, "unscanned": unscanned, "findings": findings,
    }


def some(items, limit=8):
    extra = f" (+{len(items) - limit} more)" if len(items) > limit else ""
    return ", ".join(items[:limit]) + extra if items else "none"


def report(spec):
    lines = [f"## {spec['name']}", f"purpose: {spec['description']}"]
    lines += [f"{k}: {spec[k]}" for k in ("path", "origin", "license", "allowed-tools", "hooks")]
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
    # Files that only document or test are listed last.
    lines += [f"{risk}: {some(sorted(where, key=lambda p: p.endswith(')')))}" for risk, where in sorted(places.items())]
    return "\n".join(lines if places else lines + ["no pattern matched"])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--json"]
    if not args:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    specs, failed = [], False
    for arg in args:
        try:
            specs.append(inspect(arg))
        except OSError as error:
            failed = True
            print(f"ERROR: {error}", file=sys.stderr)
    print(redact(json.dumps(specs, indent=2) if "--json" in sys.argv else "\n\n".join(map(report, specs))))
    sys.exit(failed)
