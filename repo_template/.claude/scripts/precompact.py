#!/usr/bin/env python3
"""Pre-compaction: snapshot state + glyph + scars before context compression."""
from pathlib import Path
import json
import subprocess
from common import task_state, checklist_state, acceptance_state, blockers_state, read_json

ROOT = Path.cwd()
RUNTIME = ROOT / "mirror" / "runtime"

snapshot = {
    "task": task_state(),
    "checklist": checklist_state(),
    "acceptance": acceptance_state(),
    "blockers": blockers_state(),
    "baton": read_json(RUNTIME / "baton.json"),
    "budget": read_json(RUNTIME / "BUDGET.json")
}
Path(".state/compact_snapshot.json").write_text(json.dumps(snapshot, indent=2), encoding="utf-8")

# Generate glyph for post-compact injection
glyph_script = ROOT / "tools" / "context_glyph.py"
if glyph_script.exists():
    subprocess.run(["python3", str(glyph_script)], capture_output=True)

# Save recent scars for re-injection
scars_path = RUNTIME / "SCARS.jsonl"
if scars_path.exists() and scars_path.read_text(encoding="utf-8").strip():
    lines = [l for l in scars_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    Path(".state/recent_scars.json").write_text(json.dumps(lines[-5:]), encoding="utf-8")

print(json.dumps({"decision": "allow"}))
