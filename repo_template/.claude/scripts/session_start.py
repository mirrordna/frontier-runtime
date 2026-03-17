#!/usr/bin/env python3
"""Session start hook: inject compiled state, load baton, reset budget, inject scars + glyph."""
from pathlib import Path
import json
from common import task_state, acceptance_state, blockers_state, compiled_context, read_json, write_json

ROOT = Path.cwd()
RUNTIME = ROOT / "mirror" / "runtime"

task = task_state()
acceptance = acceptance_state()
blockers = blockers_state()
compiled = compiled_context()

# Reset budget counters for new session
budget_path = RUNTIME / "BUDGET.json"
budget = read_json(budget_path, {})
if "session_counters" in budget:
    budget["session_counters"] = {"tool_calls": 0, "file_edits": 0, "failed_commands": 0}
    write_json(budget_path, budget)

# Build context injection
parts = [f"Task: {task.get('task_id', 'none')} | Mode: {task.get('mode', 'PLAN')}"]

# Baton from previous session
baton = read_json(RUNTIME / "baton.json")
if baton.get("title"):
    parts.append(f"BATON: {baton['title']}")
    if baton.get("next_steps") and isinstance(baton["next_steps"], list):
        parts.append("  Next: " + "; ".join(baton["next_steps"][:3]))

# Recent scars
scars_path = RUNTIME / "SCARS.jsonl"
if scars_path.exists() and scars_path.read_text(encoding="utf-8").strip():
    lines = [l for l in scars_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    if lines:
        parts.append("SCARS (do not repeat):")
        for l in lines[-3:]:
            s = json.loads(l)
            parts.append(f"  - [{s.get('category')}] {s.get('description', '')[:80]}")

# Glyph
glyph_path = RUNTIME / "GLYPH.txt"
if glyph_path.exists():
    parts.append(glyph_path.read_text(encoding="utf-8").strip())

# Calibration trend
critique_path = RUNTIME / "self_critique.jsonl"
if critique_path.exists() and critique_path.read_text(encoding="utf-8").strip():
    clines = [l for l in critique_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    scores = [json.loads(l).get("score", 50) for l in clines[-5:]]
    parts.append(f"Calibration trend: {' -> '.join(str(s) for s in scores)}")

ctx = {
    "task": task,
    "acceptance": acceptance,
    "blockers": blockers,
    "compiled_context_present": bool(compiled)
}
print(json.dumps({
    "decision": "allow",
    "additionalContext": "\n".join(parts) + "\nState:\n" + json.dumps(ctx, indent=2)
}))
