#!/usr/bin/env python3
"""Stop guard: blocks stop unless verification + handoff + baton are done. Logs session."""
from pathlib import Path
import json
import subprocess
from datetime import datetime, timezone
from common import checklist_state, task_state, read_json

ROOT = Path.cwd()
RUNTIME = ROOT / "mirror" / "runtime"

checklist = checklist_state()
task = task_state()
items = {item.get("id"): item.get("done") for item in checklist.get("items", [])}
handoff = Path(".state/handoff.md")

verify_ok = items.get("verify", False)
handoff_item_ok = items.get("handoff", False)
handoff_content_ok = handoff.exists() and handoff.read_text(encoding="utf-8").strip()

# Check baton was written
baton = read_json(RUNTIME / "baton.json")
baton_ok = bool(baton.get("title"))

# Write session log entry
session_log = RUNTIME / "session_log.jsonl"
entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "task_id": task.get("task_id"),
    "verified": verify_ok,
    "handoff": bool(handoff_content_ok),
    "baton": baton_ok
}
with session_log.open("a", encoding="utf-8") as f:
    f.write(json.dumps(entry) + "\n")

# Generate glyph on exit
glyph_script = ROOT / "tools" / "context_glyph.py"
if glyph_script.exists():
    subprocess.run(["python3", str(glyph_script)], capture_output=True)

all_ok = verify_ok and handoff_item_ok and handoff_content_ok and baton_ok
if all_ok:
    print(json.dumps({"decision": "allow"}))
else:
    missing = []
    if not verify_ok: missing.append("verifier not done")
    if not handoff_item_ok: missing.append("handoff checklist item")
    if not handoff_content_ok: missing.append("handoff.md content")
    if not baton_ok: missing.append("baton for next session")
    print(json.dumps({
        "decision": "block",
        "reason": f"Stop blocked for task_id={task.get('task_id')}: {', '.join(missing)}"
    }))
