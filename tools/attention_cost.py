#!/usr/bin/env python3
"""Human attention cost tracker.

Tool calls are cheap. Paul's attention is expensive.
Track every time the human had to intervene, correct, re-prompt, or override.
This is the real budget."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
ATTENTION_FILE = RUNTIME / "attention_cost.jsonl"
ATTENTION_SUMMARY = RUNTIME / "attention_summary.json"

COST_WEIGHTS = {
    "correction": 3,       # human corrected agent output
    "re_prompt": 2,        # human had to re-explain
    "override": 2,         # human overrode a gate/block
    "clarification": 1,    # human answered a question
    "approval": 0.5,       # routine approval (expected)
    "interruption": 4,     # human had to stop agent mid-task
    "frustration": 5,      # human expressed frustration
}

def log_event(event_type: str, context: str = "") -> None:
    weight = COST_WEIGHTS.get(event_type, 1)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "type": event_type,
        "weight": weight,
        "context": context
    }
    with ATTENTION_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Attention cost logged: {event_type} (weight={weight})")

def report() -> None:
    if not ATTENTION_FILE.exists() or not ATTENTION_FILE.read_text(encoding="utf-8").strip():
        print("No attention cost data.")
        return

    entries = [json.loads(l) for l in ATTENTION_FILE.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    total_cost = sum(e.get("weight", 1) for e in entries)
    total_events = len(entries)

    # by type
    by_type = {}
    for e in entries:
        t = e.get("type", "unknown")
        by_type[t] = by_type.get(t, 0) + 1

    # efficiency ratio: tool calls per attention event
    budget = {}
    budget_path = RUNTIME / "BUDGET.json"
    if budget_path.exists():
        budget = json.loads(budget_path.read_text(encoding="utf-8"))
    tool_calls = budget.get("session_counters", {}).get("tool_calls", 0)
    efficiency = tool_calls / total_events if total_events else float("inf")

    summary = {
        "total_events": total_events,
        "total_weighted_cost": total_cost,
        "by_type": by_type,
        "tool_calls": tool_calls,
        "efficiency_ratio": round(efficiency, 1),
        "grade": "A" if total_cost < 5 else "B" if total_cost < 15 else "C" if total_cost < 30 else "F"
    }
    ATTENTION_SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Attention cost report:")
    print(f"  Events: {total_events} | Weighted cost: {total_cost}")
    print(f"  Tool calls per attention event: {efficiency:.1f}")
    print(f"  Grade: {summary['grade']}")
    print(f"  Breakdown:")
    for t, count in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"    {t}: {count} (weight={COST_WEIGHTS.get(t, 1)} each)")

    if total_cost > 20:
        print(f"  WARNING: High attention cost. Agent is consuming too much human bandwidth.")
    if by_type.get("frustration", 0) > 0:
        print(f"  ALERT: {by_type['frustration']} frustration event(s). Review and fix root cause.")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: attention_cost.py [log|report]")
        print(f"  Event types: {', '.join(COST_WEIGHTS.keys())}")
        sys.exit(1)

    if sys.argv[1] == "report":
        report()
    elif sys.argv[1] == "log":
        if len(sys.argv) < 3:
            print(f"Usage: attention_cost.py log <type> [context]")
            print(f"  Types: {', '.join(COST_WEIGHTS.keys())}")
            sys.exit(1)
        context = " ".join(sys.argv[3:]) if len(sys.argv) > 3 else ""
        log_event(sys.argv[2], context)

if __name__ == "__main__":
    main()
