#!/usr/bin/env python3
"""Task completion gate: blocks unless checklist done, handoff exists, no drift, ship logged."""
from pathlib import Path
import json
import subprocess
from common import checklist_state, acceptance_state, read_json

ROOT = Path.cwd()
RUNTIME = ROOT / "mirror" / "runtime"

checklist = checklist_state()
acceptance = acceptance_state()

all_done = all(item.get("done") for item in checklist.get("items", []))
handoff_required = "handoff" in acceptance.get("required_notes", [])
handoff_exists = Path(".state/handoff.md").exists() and Path(".state/handoff.md").read_text(encoding="utf-8").strip() != ""

# Check drift
drift_ok = True
drift_script = ROOT / "tools" / "drift_detector.py"
if drift_script.exists():
    result = subprocess.run(["python3", str(drift_script)], capture_output=True, text=True)
    if '"severity": "block"' in result.stdout:
        drift_ok = False

# Check ship was logged
shiplog = RUNTIME / "SHIPLOG.jsonl"
ship_logged = shiplog.exists() and shiplog.read_text(encoding="utf-8").strip() != ""

blocks = []
if not all_done:
    blocks.append("checklist incomplete")
if handoff_required and not handoff_exists:
    blocks.append("handoff missing")
if not drift_ok:
    blocks.append("drift detected — re-plan")
if not ship_logged:
    blocks.append("no ship registered — log what was delivered")

if not blocks:
    print(json.dumps({"decision": "allow"}))
else:
    print(json.dumps({
        "decision": "block",
        "reason": f"TaskCompleted blocked: {'; '.join(blocks)}"
    }))
