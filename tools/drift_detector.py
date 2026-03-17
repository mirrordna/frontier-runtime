#!/usr/bin/env python3
"""Detect agent drift: repeated failures, scope creep, loops, stalls.

Run as a hook or manually to check if the agent is going off the rails."""
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / ".state"
RUNTIME = ROOT / "mirror" / "runtime"

def read_json(path: Path, default=None):
    if not path.exists():
        return default or {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default or {}

def count_log_patterns(log_path: Path) -> dict:
    """Scan a log file for drift signals."""
    if not log_path.exists():
        return {}
    lines = log_path.read_text(encoding="utf-8").strip().split("\n")
    return {"total_entries": len(lines), "lines": lines[-20:]}  # last 20

def main() -> None:
    task = read_json(STATE / "task.json")
    budget = read_json(RUNTIME / "BUDGET.json")
    checklist = read_json(STATE / "checklist.json", {"items": []})
    scars = RUNTIME / "SCARS.jsonl"

    signals = []
    severity = "ok"

    # Signal 1: Budget approaching limits
    counters = budget.get("session_counters", {})
    tool_calls = counters.get("tool_calls", 0)
    tool_max = budget.get("max_tool_calls_per_task", 50)
    if tool_calls > tool_max * 0.8:
        signals.append(f"BUDGET: {tool_calls}/{tool_max} tool calls used ({tool_calls/tool_max*100:.0f}%)")
        severity = "warn"
    if tool_calls >= tool_max:
        signals.append(f"BUDGET EXCEEDED: {tool_calls}/{tool_max}")
        severity = "block"

    # Signal 2: Failed commands accumulating
    fails = counters.get("failed_commands", 0)
    fail_max = budget.get("max_failed_commands", 3)
    if fails >= fail_max:
        signals.append(f"FAIL LIMIT: {fails} failed commands (max {fail_max})")
        severity = "block"

    # Signal 3: No checklist progress
    items = checklist.get("items", [])
    done = sum(1 for i in items if i.get("done"))
    if items and done == 0 and tool_calls > 10:
        signals.append(f"STALL: {tool_calls} tool calls but 0/{len(items)} checklist items done")
        severity = "warn"

    # Signal 4: Scar accumulation in session
    if scars.exists():
        scar_lines = [l for l in scars.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
        if len(scar_lines) >= 3:
            signals.append(f"SCAR ACCUMULATION: {len(scar_lines)} scars this session")
            severity = "warn"

    # Signal 5: Prompt audit log patterns
    prompt_log = STATE / "prompt_audit.log"
    if prompt_log.exists():
        audit = prompt_log.read_text(encoding="utf-8").strip().split("\n")
        weak_count = sum(1 for l in audit if "weak=True" in l)
        if weak_count >= 2:
            signals.append(f"WEAK PROMPTS: {weak_count} weak prompts detected")

    # Report
    print(f"Drift check: {severity.upper()}")
    if signals:
        for s in signals:
            print(f"  {s}")
    else:
        print("  No drift signals detected.")

    # Output for hook consumption
    result = {
        "severity": severity,
        "signals": signals,
        "tool_calls": tool_calls,
        "failed_commands": fails,
        "checklist_progress": f"{done}/{len(items)}"
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()
