#!/usr/bin/env python3
"""Prompt ingress gate: reject weak prompts, inject runtime + scars + budget, track usage."""
from pathlib import Path
import json
from common import hook_input, task_state, append_log, read_json, write_json

ROOT = Path.cwd()
RUNTIME = ROOT / "mirror" / "runtime"

inp = hook_input()
task = task_state()
text = json.dumps(inp)

mode = task.get("mode", "PLAN")
task_id = task.get("task_id", "unset")

# Weak prompt detection
weak_patterns = ["do everything", "just fix all of it", "whatever is needed", "make it work", "fix all the things"]
weak = any(pat in text.lower() for pat in weak_patterns)

# Budget tracking
budget_path = RUNTIME / "BUDGET.json"
budget = read_json(budget_path, {})
counters = budget.get("session_counters", {"tool_calls": 0, "file_edits": 0, "failed_commands": 0})
counters["tool_calls"] = counters.get("tool_calls", 0) + 1
budget["session_counters"] = counters
write_json(budget_path, budget)

tool_calls = counters.get("tool_calls", 0)
tool_max = budget.get("max_tool_calls_per_task", 50)
budget_warn = ""
if tool_calls >= tool_max:
    budget_warn = f" BUDGET EXCEEDED ({tool_calls}/{tool_max}). Wrap up."
elif tool_calls > tool_max * 0.8:
    budget_warn = f" Budget: {tool_calls}/{tool_max}."

# Log
append_log(Path(".state/prompt_audit.log"), f"mode={mode} task_id={task_id} weak={weak} tools={tool_calls}")

if weak:
    print(json.dumps({
        "decision": "block",
        "reason": "Prompt is too broad. Set task scope and acceptance criteria first."
    }))
else:
    additional = f"Runtime: mode={mode} task={task_id}.{budget_warn} Stay in scope."

    # Inject last scar
    scars_path = RUNTIME / "SCARS.jsonl"
    if scars_path.exists() and scars_path.read_text(encoding="utf-8").strip():
        lines = [l for l in scars_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
        if lines:
            s = json.loads(lines[-1])
            additional += f" Last scar: [{s.get('category')}] {s.get('description', '')[:60]}"

    print(json.dumps({
        "decision": "allow",
        "additionalContext": additional
    }))
