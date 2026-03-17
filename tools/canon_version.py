#!/usr/bin/env python3
"""Canon versioning: track canon changes with semantic versions.

When canon changes, bump version. Boot compiler includes canon version.
Agents can check which canon version they're running against."""
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "mirror" / "canon"
RUNTIME = ROOT / "mirror" / "runtime"
VERSION_FILE = RUNTIME / "canon_version.json"
VERSION_LOG = RUNTIME / "canon_version_log.jsonl"

def hash_canon() -> tuple:
    """Hash all canon files. Returns (hash, file_hashes)."""
    file_hashes = {}
    for f in sorted(CANON.glob("*.md")):
        content = f.read_text(encoding="utf-8").strip()
        file_hashes[f.name] = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]

    combined = "|".join(f"{k}:{v}" for k, v in sorted(file_hashes.items()))
    canon_hash = hashlib.sha256(combined.encode("utf-8")).hexdigest()[:16]
    return canon_hash, file_hashes

def load_version() -> dict:
    if VERSION_FILE.exists():
        return json.loads(VERSION_FILE.read_text(encoding="utf-8"))
    return {"major": 1, "minor": 0, "patch": 0, "hash": None, "file_hashes": {}}

def save_version(version: dict) -> None:
    VERSION_FILE.write_text(json.dumps(version, indent=2), encoding="utf-8")

def version_string(v: dict) -> str:
    return f"v{v['major']}.{v['minor']}.{v['patch']}"

def check_and_bump() -> None:
    """Check if canon has changed and bump version accordingly."""
    current = load_version()
    canon_hash, file_hashes = hash_canon()

    if current["hash"] == canon_hash:
        print(f"Canon unchanged at {version_string(current)} (hash={canon_hash})")
        return

    # detect what changed
    old_hashes = current.get("file_hashes", {})
    added = set(file_hashes.keys()) - set(old_hashes.keys())
    removed = set(old_hashes.keys()) - set(file_hashes.keys())
    changed = {k for k in file_hashes if k in old_hashes and file_hashes[k] != old_hashes[k]}

    # determine bump type
    if added or removed:
        # structural change = minor bump
        current["minor"] += 1
        current["patch"] = 0
        bump_type = "minor"
    elif changed:
        # content change = patch bump
        current["patch"] += 1
        bump_type = "patch"
    else:
        bump_type = "none"

    current["hash"] = canon_hash
    current["file_hashes"] = file_hashes
    current["updated_at"] = datetime.now(timezone.utc).isoformat()

    save_version(current)

    # log the change
    log_entry = {
        "timestamp": current["updated_at"],
        "version": version_string(current),
        "bump_type": bump_type,
        "hash": canon_hash,
        "added": list(added),
        "removed": list(removed),
        "changed": list(changed)
    }
    with VERSION_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")

    print(f"Canon bumped to {version_string(current)} ({bump_type})")
    if added: print(f"  Added: {', '.join(added)}")
    if removed: print(f"  Removed: {', '.join(removed)}")
    if changed: print(f"  Changed: {', '.join(changed)}")

def main() -> None:
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "history":
        if not VERSION_LOG.exists():
            print("No version history.")
            return
        for line in VERSION_LOG.read_text(encoding="utf-8").strip().split("\n"):
            if line.strip():
                e = json.loads(line)
                changes = []
                if e.get("added"): changes.append(f"+{','.join(e['added'])}")
                if e.get("removed"): changes.append(f"-{','.join(e['removed'])}")
                if e.get("changed"): changes.append(f"~{','.join(e['changed'])}")
                print(f"  {e['version']} ({e['bump_type']}) {' '.join(changes)}")
    elif len(sys.argv) > 1 and sys.argv[1] == "major":
        current = load_version()
        current["major"] += 1
        current["minor"] = 0
        current["patch"] = 0
        canon_hash, file_hashes = hash_canon()
        current["hash"] = canon_hash
        current["file_hashes"] = file_hashes
        current["updated_at"] = datetime.now(timezone.utc).isoformat()
        save_version(current)
        print(f"Major version bump: {version_string(current)}")
    else:
        check_and_bump()

if __name__ == "__main__":
    main()
