#!/usr/bin/env python3
"""Generate a compressed state glyph that survives context compaction.

The glyph is a 3-5 line string encoding current runtime state in a format
dense enough to persist through LLM context compression."""
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
STATE = ROOT / ".state"
SCARS = RUNTIME / "SCARS.jsonl"
SHIPLOG = RUNTIME / "SHIPLOG.jsonl"

def read_json(path: Path, default=None):
    if not path.exists():
        return default or {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default or {}

def count_lines(path: Path) -> int:
    if not path.exists():
        return 0
    return len([l for l in path.read_text(encoding="utf-8").strip().split("\n") if l.strip()])

def main() -> None:
    task = read_json(RUNTIME / "ACTIVE_TASK.json")
    mode = read_json(RUNTIME / "ACTIVE_MODE.json")
    budget = read_json(RUNTIME / "BUDGET.json")
    baton = read_json(RUNTIME / "baton.json")
    checklist = read_json(STATE / "checklist.json", {"items": []})

    task_id = task.get("task_id", "?")
    current_mode = mode.get("mode", "?")
    write_ok = mode.get("write_enabled", False)
    deploy_ok = mode.get("deploy_enabled", False)

    scar_count = count_lines(SCARS)
    ship_count = count_lines(SHIPLOG)

    items = checklist.get("items", [])
    done = sum(1 for i in items if i.get("done"))
    total = len(items)
    progress = f"{done}/{total}" if total else "0/0"

    counters = budget.get("session_counters", {})
    tools_used = counters.get("tool_calls", 0)
    tool_max = budget.get("max_tool_calls_per_task", "?")
    fails = counters.get("failed_commands", 0)

    next_step = ""
    if baton.get("next_steps"):
        next_step = baton["next_steps"][0] if isinstance(baton["next_steps"], list) else str(baton["next_steps"])

    now = datetime.now(timezone.utc).strftime("%H:%M")

    # Build glyph
    flags = []
    if write_ok: flags.append("W")
    if deploy_ok: flags.append("D")
    flag_str = "+".join(flags) if flags else "RO"

    glyph = (
        f"⟡ GLYPH {now}Z | {task_id} | {current_mode}:{flag_str}\n"
        f"  progress={progress} | tools={tools_used}/{tool_max} | fails={fails}\n"
        f"  ships={ship_count} | scars={scar_count}\n"
    )
    if next_step:
        glyph += f"  next: {next_step[:80]}\n"

    print(glyph)

    # Also write to file for hook injection
    (RUNTIME / "GLYPH.txt").write_text(glyph, encoding="utf-8")

if __name__ == "__main__":
    main()
