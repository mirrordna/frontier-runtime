#!/usr/bin/env python3
"""Self-critique and calibration tool. Computes rolling quality score from critique entries."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
CRITIQUE = ROOT / "mirror" / "runtime" / "self_critique.jsonl"

GRADE_MAP = {"A": 95, "B": 80, "C": 65, "D": 50, "F": 30}

def append_critique(grade: str, notes: str) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "grade": grade.upper(),
        "score": GRADE_MAP.get(grade.upper(), 50),
        "notes": notes,
        "signals": {
            "verified_before_done": None,
            "stayed_in_scope": None,
            "no_fabrication": None,
            "shipped_something": None
        }
    }
    with CRITIQUE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Critique logged: grade={grade} score={entry['score']}")

def report() -> None:
    if not CRITIQUE.exists() or not CRITIQUE.read_text(encoding="utf-8").strip():
        print("No critique entries yet.")
        return

    entries = []
    for line in CRITIQUE.read_text(encoding="utf-8").strip().split("\n"):
        if line.strip():
            entries.append(json.loads(line))

    scores = [e.get("score", 50) for e in entries]
    recent = scores[-5:] if len(scores) >= 5 else scores
    avg_all = sum(scores) / len(scores)
    avg_recent = sum(recent) / len(recent)
    trend = "improving" if avg_recent > avg_all else "declining" if avg_recent < avg_all else "stable"

    print(f"Calibration report ({len(entries)} entries):")
    print(f"  All-time avg: {avg_all:.0f}")
    print(f"  Recent avg (last {len(recent)}): {avg_recent:.0f}")
    print(f"  Trend: {trend}")
    print(f"  Score history: {' -> '.join(str(s) for s in recent)}")

    # flag patterns
    low_streak = sum(1 for s in reversed(scores) if s < 65)
    if low_streak >= 3:
        print(f"  WARNING: {low_streak} consecutive low scores. Rethink approach.")

def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] == "report":
        report()
    elif sys.argv[1] == "log":
        if len(sys.argv) < 4:
            print("Usage: calibrate.py log <A|B|C|D|F> <notes>")
            sys.exit(1)
        append_critique(sys.argv[2], " ".join(sys.argv[3:]))
    else:
        print("Usage: calibrate.py [report|log <grade> <notes>]")

if __name__ == "__main__":
    main()
