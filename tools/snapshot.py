#!/usr/bin/env python3
"""Snapshot entire runtime state for rollback.

Run before any structural change (hook edits, prompt changes, agent card updates).
Pairs with rollback.py to restore."""
import json
import shutil
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOTS = ROOT / ".snapshots"

def main() -> None:
    label = sys.argv[1] if len(sys.argv) > 1 else "manual"
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%d-%H%M%S")
    snap_dir = SNAPSHOTS / f"{stamp}-{label}"
    snap_dir.mkdir(parents=True, exist_ok=True)

    # snapshot runtime state
    runtime_src = ROOT / "mirror" / "runtime"
    runtime_dst = snap_dir / "runtime"
    if runtime_src.exists():
        shutil.copytree(runtime_src, runtime_dst)

    # snapshot .state
    state_src = ROOT / ".state"
    state_dst = snap_dir / "state"
    if state_src.exists():
        shutil.copytree(state_src, state_dst)

    # snapshot hook scripts
    hooks_src = ROOT / ".claude" / "scripts"
    hooks_dst = snap_dir / "scripts"
    if hooks_src.exists():
        shutil.copytree(hooks_src, hooks_dst)

    # snapshot agent cards
    agents_src = ROOT / ".claude" / "agents"
    agents_dst = snap_dir / "agents"
    if agents_src.exists():
        shutil.copytree(agents_src, agents_dst)

    # snapshot settings
    settings_src = ROOT / ".claude" / "settings.json"
    if settings_src.exists():
        shutil.copy2(settings_src, snap_dir / "settings.json")

    # write manifest
    manifest = {
        "label": label,
        "timestamp": now.isoformat(),
        "contents": [str(p.relative_to(snap_dir)) for p in snap_dir.rglob("*") if p.is_file()]
    }
    (snap_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Snapshot saved: {snap_dir}")
    print(f"  Files: {len(manifest['contents'])}")
    print(f"  Restore with: python3 tools/rollback.py {stamp}-{label}")

if __name__ == "__main__":
    main()
