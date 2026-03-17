#!/usr/bin/env python3
"""Reasoning trace: log WHY decisions were made, not just what was done.

Each trace entry records: decision, alternatives considered, reason for choice,
evidence used, and confidence. Enables post-session analysis and regression detection."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
TRACE_FILE = RUNTIME / "reasoning_trace.jsonl"

def log_decision(decision: str, reason: str, alternatives: str = "", evidence: str = "", confidence: float = 0.7) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "decision": decision,
        "reason": reason,
        "alternatives": [a.strip() for a in alternatives.split("|") if a.strip()] if alternatives else [],
        "evidence": evidence,
        "confidence": confidence,
        "session_tool_count": None  # filled by hook if available
    }
    with TRACE_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Trace logged: {decision}")

def report() -> None:
    if not TRACE_FILE.exists() or not TRACE_FILE.read_text(encoding="utf-8").strip():
        print("No reasoning traces logged.")
        return

    lines = [l for l in TRACE_FILE.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    entries = [json.loads(l) for l in lines]

    print(f"Reasoning trace: {len(entries)} decisions")

    # confidence distribution
    confs = [e.get("confidence", 0.5) for e in entries]
    avg_conf = sum(confs) / len(confs) if confs else 0
    low_conf = [e for e in entries if e.get("confidence", 1) < 0.5]

    print(f"  Avg confidence: {avg_conf:.2f}")
    if low_conf:
        print(f"  Low-confidence decisions ({len(low_conf)}):")
        for e in low_conf[-3:]:
            print(f"    - {e['decision']} (conf={e['confidence']}): {e['reason'][:60]}")

    # decisions with alternatives
    with_alts = [e for e in entries if e.get("alternatives")]
    print(f"  Decisions with alternatives considered: {len(with_alts)}/{len(entries)}")

    # recent trace
    print(f"  Last 5 decisions:")
    for e in entries[-5:]:
        alts = f" (vs: {', '.join(e['alternatives'][:2])})" if e.get("alternatives") else ""
        print(f"    [{e['confidence']:.1f}] {e['decision']}{alts}")
        print(f"         Why: {e['reason'][:80]}")

def diff(trace_a: str, trace_b: str) -> None:
    """Compare two trace files to find behavioral differences."""
    path_a, path_b = Path(trace_a), Path(trace_b)
    if not path_a.exists() or not path_b.exists():
        print("Both trace files must exist for diff.")
        return

    entries_a = [json.loads(l) for l in path_a.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    entries_b = [json.loads(l) for l in path_b.read_text(encoding="utf-8").strip().split("\n") if l.strip()]

    decisions_a = set(e["decision"] for e in entries_a)
    decisions_b = set(e["decision"] for e in entries_b)

    only_a = decisions_a - decisions_b
    only_b = decisions_b - decisions_a

    print(f"Trace diff: {len(entries_a)} vs {len(entries_b)} decisions")
    if only_a:
        print(f"  Only in A: {', '.join(list(only_a)[:5])}")
    if only_b:
        print(f"  Only in B: {', '.join(list(only_b)[:5])}")

    # compare confidence on shared decisions
    shared = decisions_a & decisions_b
    if shared:
        conf_a = {e["decision"]: e.get("confidence", 0.5) for e in entries_a if e["decision"] in shared}
        conf_b = {e["decision"]: e.get("confidence", 0.5) for e in entries_b if e["decision"] in shared}
        drifted = [(d, conf_a[d], conf_b[d]) for d in shared if abs(conf_a.get(d, 0) - conf_b.get(d, 0)) > 0.2]
        if drifted:
            print(f"  Confidence drift on shared decisions:")
            for d, ca, cb in drifted[:5]:
                print(f"    {d}: {ca:.2f} -> {cb:.2f}")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: reasoning_trace.py [log|report|diff]")
        print("  log <decision> <reason> [--alts 'A|B'] [--evidence 'X'] [--conf 0.7]")
        print("  report")
        print("  diff <trace_a.jsonl> <trace_b.jsonl>")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "report":
        report()
    elif cmd == "diff":
        diff(sys.argv[2], sys.argv[3])
    elif cmd == "log":
        if len(sys.argv) < 4:
            print("Usage: reasoning_trace.py log <decision> <reason>")
            sys.exit(1)
        decision = sys.argv[2]
        reason = sys.argv[3]
        alts = ""
        evidence = ""
        conf = 0.7
        i = 4
        while i < len(sys.argv):
            if sys.argv[i] == "--alts" and i + 1 < len(sys.argv):
                alts = sys.argv[i + 1]; i += 2
            elif sys.argv[i] == "--evidence" and i + 1 < len(sys.argv):
                evidence = sys.argv[i + 1]; i += 2
            elif sys.argv[i] == "--conf" and i + 1 < len(sys.argv):
                conf = float(sys.argv[i + 1]); i += 2
            else:
                i += 1
        log_decision(decision, reason, alts, evidence, conf)

if __name__ == "__main__":
    main()
