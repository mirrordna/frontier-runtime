#!/usr/bin/env python3
"""Post-compaction: restore glyph + scars + baton into compressed context."""
from pathlib import Path
import json
from common import hook_input, append_log, read_json

ROOT = Path.cwd()
RUNTIME = ROOT / "mirror" / "runtime"

inp = hook_input()
summary = json.dumps(inp)
must_contain = ["task", "checklist", "acceptance"]
missing = [k for k in must_contain if k not in summary.lower()]
append_log(Path(".state/compact_audit.log"), f"missing={missing if missing else 'none'}")

restore_parts = []

# Glyph (most important — compressed state representation)
glyph_path = RUNTIME / "GLYPH.txt"
if glyph_path.exists():
    restore_parts.append(glyph_path.read_text(encoding="utf-8").strip())

# Baton
baton = read_json(RUNTIME / "baton.json")
if baton.get("title"):
    restore_parts.append(f"BATON: {baton['title']}")

# Recent scars
scars_file = Path(".state/recent_scars.json")
if scars_file.exists():
    try:
        scar_lines = json.loads(scars_file.read_text(encoding="utf-8"))
        for sl in scar_lines[-3:]:
            s = json.loads(sl) if isinstance(sl, str) else sl
            restore_parts.append(f"SCAR: [{s.get('category')}] {s.get('description', '')[:60]}")
    except Exception:
        pass

if missing:
    restore_parts.insert(0, f"COMPACTION WARNING: missing {', '.join(missing)}. Restore from .state/compact_snapshot.json")

additional = "\n".join(restore_parts) if restore_parts else ""
print(json.dumps({
    "decision": "allow",
    "additionalContext": additional
}))
