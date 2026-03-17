#!/usr/bin/env python3
"""Rollback runtime state from a snapshot created by snapshot.py."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOTS = ROOT / ".snapshots"

def list_snapshots() -> None:
    if not SNAPSHOTS.exists():
        print("No snapshots found.")
        return
    for d in sorted(SNAPSHOTS.iterdir()):
        if d.is_dir():
            manifest = d / "manifest.json"
            if manifest.exists():
                m = json.loads(manifest.read_text(encoding="utf-8"))
                print(f"  {d.name}  ({len(m.get('contents', []))} files, {m.get('timestamp', '?')})")
            else:
                print(f"  {d.name}  (no manifest)")

def rollback(name: str, dry_run: bool = False) -> None:
    snap_dir = SNAPSHOTS / name
    if not snap_dir.exists():
        print(f"Snapshot not found: {name}")
        list_snapshots()
        sys.exit(1)

    restore_map = {
        "runtime": ROOT / "mirror" / "runtime",
        "state": ROOT / ".state",
        "scripts": ROOT / ".claude" / "scripts",
        "agents": ROOT / ".claude" / "agents",
    }

    for folder, target in restore_map.items():
        src = snap_dir / folder
        if src.exists():
            if dry_run:
                print(f"  Would restore: {src} -> {target}")
            else:
                if target.exists():
                    shutil.rmtree(target)
                shutil.copytree(src, target)
                print(f"  Restored: {target}")

    settings_snap = snap_dir / "settings.json"
    settings_target = ROOT / ".claude" / "settings.json"
    if settings_snap.exists():
        if dry_run:
            print(f"  Would restore: settings.json")
        else:
            shutil.copy2(settings_snap, settings_target)
            print(f"  Restored: settings.json")

    if dry_run:
        print("Dry run complete. Use without --dry-run to apply.")
    else:
        print(f"Rollback complete from snapshot: {name}")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: rollback.py <snapshot-name> [--dry-run]")
        print("       rollback.py list")
        sys.exit(1)

    if sys.argv[1] == "list":
        list_snapshots()
    else:
        dry_run = "--dry-run" in sys.argv
        rollback(sys.argv[1], dry_run=dry_run)

if __name__ == "__main__":
    main()
