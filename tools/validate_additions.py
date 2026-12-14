"""Checks additions.json before it is published. Exit code 0 = safe to publish.

Usage: python3 tools/validate_additions.py [additions.json] [library.json]

The same limits are enforced again inside PeaSee itself, so an entry that slips
past this check is still cleaned up (or dropped) on every PC.
"""
import json
import re
import sys

ADD = sys.argv[1] if len(sys.argv) > 1 else "additions.json"
LIB = sys.argv[2] if len(sys.argv) > 2 else "library.json"

KINDS = {"app", "service", "driver", "sync", "updater", "telemetry", "security", "helper"}
VERDICTS = {"keep", "optional", "review"}          # never "remove" for automatic entries
FIELDS = {"id", "name", "vendor", "kind", "verdict", "confidence", "match", "what", "advice", "researched", "sources"}
ID_RE = re.compile(r"^auto-[a-z0-9][a-z0-9-]{1,73}$")
PROC_RE = re.compile(r"^[A-Za-z0-9 ._+()-]{1,64}$")
GENERIC = {"setup", "update", "updater", "install", "installer", "uninstall", "helper", "service", "agent", "launcher",
           "host", "app", "main", "client", "server", "tray", "svc", "daemon", "node", "python", "java", "javaw", "cmd",
           "powershell", "pwsh", "conhost", "svchost", "rundll32", "explorer", "msiexec", "dllhost"}

errors = []


def err(where, msg):
    errors.append(f"{where}: {msg}")


try:
    add = json.load(open(ADD, encoding="utf-8"))
    lib = json.load(open(LIB, encoding="utf-8"))
except Exception as e:  # noqa: BLE001
    print(f"Can't read the files: {e}")
    sys.exit(2)

if not isinstance(add.get("version"), int) or add["version"] < 1:
    err("additions", "version must be a whole number of 1 or more")
entries = add.get("entries")
if not isinstance(entries, list):
    err("additions", "entries must be a list")
    entries = []

core_ids = {e["id"].lower() for e in lib.get("entries", [])}
core_procs = {p.lower() for e in lib.get("entries", []) for p in e.get("match", {}).get("process", [])}
seen_ids, seen_procs = set(), set()

for i, e in enumerate(entries):
    w = f"entry {i} ({e.get('id', '?')})"
    if not isinstance(e, dict):
        err(w, "not an object")
        continue
    extra = set(e) - FIELDS
    if extra:
        err(w, f"fields not allowed in automatic entries: {sorted(extra)}")
    eid = str(e.get("id", ""))
    if not ID_RE.match(eid):
        err(w, "id must look like auto-some-name (lowercase letters, numbers, dashes)")
    if eid.lower() in core_ids or eid.lower() in seen_ids:
        err(w, "id already used")
    seen_ids.add(eid.lower())
    for k, lim in (("name", 100), ("what", 700), ("advice", 700), ("vendor", 80)):
        v = e.get(k, "")
        if not isinstance(v, str) or (k in ("name", "what") and not v.strip()):
            err(w, f"{k} missing or not text")
        elif len(v) > lim:
            err(w, f"{k} longer than {lim} characters")
        elif re.search(r"https?://|<[a-z/]|\{\{|ignore (all|previous)|instruction", v, re.I):
            err(w, f"{k} contains a link, markup or instruction-like text")
    if e.get("kind") not in KINDS:
        err(w, f"kind must be one of {sorted(KINDS)}")
    if e.get("verdict") not in VERDICTS:
        err(w, f"verdict must be one of {sorted(VERDICTS)} (automatic entries can never say 'can go')")
    if e.get("confidence", "medium") not in ("medium", "low"):
        err(w, "confidence must be medium or low")
    m = e.get("match", {})
    if not isinstance(m, dict) or set(m) - {"process", "path"}:
        err(w, "match may only contain process and path")
        continue
    procs = m.get("process", [])
    paths = m.get("path", [])
    if not procs and not paths:
        err(w, "needs at least one process name or folder")
    for p in procs:
        if not isinstance(p, str) or not PROC_RE.match(p):
            err(w, f"bad process name {p!r}")
        elif p.lower().removesuffix(".exe") != p.lower():
            err(w, f"process names are written without .exe: {p!r}")
        elif p.lower() in GENERIC:
            err(w, f"process name {p!r} is too generic to identify one program")
        elif p.lower() in core_procs or p.lower() in seen_procs:
            err(w, f"process {p!r} is already in the library")
        else:
            seen_procs.add(p.lower())
    for p in paths:
        if not isinstance(p, str) or "\\" not in p or not 6 <= len(p) <= 120:
            err(w, f"bad folder fragment {p!r}")
        elif re.search(r"(?i)\\users\\|%userprofile%|\\appdata\\$", p):
            err(w, f"folder fragment {p!r} names a personal folder")

if errors:
    print("NOT SAFE TO PUBLISH:")
    for x in errors:
        print(" -", x)
    sys.exit(1)
print(f"OK: additions version {add.get('version')}, {len(entries)} entries")
