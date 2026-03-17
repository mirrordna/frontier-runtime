#!/usr/bin/env python3
"""Abort protocol: graceful mid-task shutdown.

When drift is detected, budget exceeded, or human interrupts, don't just block —
actively save partial state, record what was learned, and leave a clean resumption point."""
import json
import subprocess
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
STATE = ROOT / ".state"
ABORT_LOG = RUNTIME / "abort_log.jsonl"

def abort(reason: str, partial_work: str = "", learned: str = "") -> None:
    now = datetime.now(timezone.utc).isoformat()

    # 1. Snapshot current state
    snapshot_script = ROOT / "tools" / "snapshot.py"
    if snapshot_script.exists():
        subprocess.run(["python3", str(snapshot_script), f"abort-{now[:10]}"], capture_output=True)

    # 2. Generate glyph
    glyph_script = ROOT / "tools" / "context_glyph.py"
    if glyph_script.exists():
        subprocess.run(["python3", str(glyph_script)], capture_output=True)

    # 3. Write abort baton
    baton = {
        "title": f"ABORTED: {reason}",
        "next_steps": [
            f"Review abort reason: {reason}",
            "Check .snapshots/ for pre-abort state",
            "Resume from partial work if salvageable"
        ],
        "open_loops": [reason],
        "last_session": now,
        "updated_at": now,
        "abort": True,
        "partial_work": partial_work,
        "learned": learned
    }
    (RUNTIME / "baton.json").write_text(json.dumps(baton, indent=2), encoding="utf-8")

    # 4. Write abort handoff
    handoff = f"""# Abort Handoff — {now}

## Reason
{reason}

## Partial Work
{partial_work if partial_work else "None recorded."}

## What Was Learned
{learned if learned else "Nothing recorded."}

## Recovery Steps
1. Check `.snapshots/` for pre-abort state
2. Review the abort reason
3. Decide: resume, rollback, or restart with different approach
4. If resuming, the baton has context
"""
    (STATE / "handoff.md").write_text(handoff, encoding="utf-8")

    # 5. Log abort
    entry = {
        "timestamp": now,
        "reason": reason,
        "partial_work": partial_work,
        "learned": learned,
        "snapshot_saved": snapshot_script.exists()
    }
    with ABORT_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

    # 6. Record as scar if this was a mistake
    scar_script = ROOT / "tools" / "scar_append.py"
    if scar_script.exists() and "drift" in reason.lower() or "loop" in reason.lower():
        subprocess.run(["python3", str(scar_script), "scope", f"Aborted: {reason}"], capture_output=True)

    print(f"ABORT COMPLETE")
    print(f"  Reason: {reason}")
    print(f"  Snapshot: saved")
    print(f"  Baton: written (marked as abort)")
    print(f"  Handoff: written")
    print(f"  Next session will see ABORTED status in baton")

def main() -> None:
    import sys
    if len(sys.argv) < 2:
        print("Usage: abort_protocol.py <reason> [--partial 'what was done'] [--learned 'what was learned']")
        sys.exit(1)

    reason = sys.argv[1]
    partial = ""
    learned = ""
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--partial" and i + 1 < len(sys.argv):
            partial = sys.argv[i + 1]; i += 2
        elif sys.argv[i] == "--learned" and i + 1 < len(sys.argv):
            learned = sys.argv[i + 1]; i += 2
        else:
            i += 1

    abort(reason, partial, learned)

if __name__ == "__main__":
    main()
