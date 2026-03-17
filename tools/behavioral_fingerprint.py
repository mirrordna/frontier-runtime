#!/usr/bin/env python3
"""Agent behavioral fingerprint: generate a signature from session patterns.

Captures tool call distribution, file touch patterns, timing, and decision patterns.
Compare across runs to detect when agent behavior changes (model swap, prompt drift, degradation)."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
FINGERPRINT_DIR = ROOT / "benchmark" / "fingerprints"

def generate_fingerprint(label: str = "session") -> dict:
    """Generate behavioral fingerprint from current session artifacts."""
    FINGERPRINT_DIR.mkdir(parents=True, exist_ok=True)

    fingerprint = {
        "label": label,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": {}
    }

    # Budget usage pattern
    budget = {}
    budget_path = RUNTIME / "BUDGET.json"
    if budget_path.exists():
        budget = json.loads(budget_path.read_text(encoding="utf-8"))
    counters = budget.get("session_counters", {})
    fingerprint["metrics"]["tool_calls"] = counters.get("tool_calls", 0)
    fingerprint["metrics"]["file_edits"] = counters.get("file_edits", 0)
    fingerprint["metrics"]["failed_commands"] = counters.get("failed_commands", 0)

    # Scar pattern
    scars_path = RUNTIME / "SCARS.jsonl"
    scar_categories = Counter()
    if scars_path.exists():
        for line in scars_path.read_text(encoding="utf-8").strip().split("\n"):
            if line.strip():
                s = json.loads(line)
                scar_categories[s.get("category", "unknown")] += 1
    fingerprint["metrics"]["scar_categories"] = dict(scar_categories)
    fingerprint["metrics"]["total_scars"] = sum(scar_categories.values())

    # Ship pattern
    ships_path = RUNTIME / "SHIPLOG.jsonl"
    ship_count = 0
    verified_count = 0
    if ships_path.exists():
        for line in ships_path.read_text(encoding="utf-8").strip().split("\n"):
            if line.strip():
                s = json.loads(line)
                ship_count += 1
                if s.get("verified"):
                    verified_count += 1
    fingerprint["metrics"]["ships"] = ship_count
    fingerprint["metrics"]["ships_verified"] = verified_count

    # Reasoning trace pattern
    trace_path = RUNTIME / "reasoning_trace.jsonl"
    if trace_path.exists() and trace_path.read_text(encoding="utf-8").strip():
        traces = [json.loads(l) for l in trace_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
        confs = [t.get("confidence", 0.5) for t in traces]
        fingerprint["metrics"]["avg_confidence"] = round(sum(confs) / len(confs), 3) if confs else 0
        fingerprint["metrics"]["decisions_with_alternatives"] = sum(1 for t in traces if t.get("alternatives"))
        fingerprint["metrics"]["total_decisions"] = len(traces)

    # Attention cost pattern
    attention_path = RUNTIME / "attention_cost.jsonl"
    if attention_path.exists() and attention_path.read_text(encoding="utf-8").strip():
        events = [json.loads(l) for l in attention_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
        attention_types = Counter(e.get("type", "unknown") for e in events)
        fingerprint["metrics"]["attention_events"] = dict(attention_types)
        fingerprint["metrics"]["attention_total_cost"] = sum(e.get("weight", 1) for e in events)

    # Trust score
    trust_path = RUNTIME / "trust.json"
    if trust_path.exists():
        trust = json.loads(trust_path.read_text(encoding="utf-8"))
        fingerprint["metrics"]["trust_score"] = trust.get("score", 0)
        fingerprint["metrics"]["trust_tier"] = trust.get("tier", "unknown")

    # Calibration
    critique_path = RUNTIME / "self_critique.jsonl"
    if critique_path.exists() and critique_path.read_text(encoding="utf-8").strip():
        critiques = [json.loads(l) for l in critique_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
        scores = [c.get("score", 50) for c in critiques]
        fingerprint["metrics"]["calibration_avg"] = round(sum(scores) / len(scores), 1) if scores else 0

    # Compute signature hash
    sig_data = json.dumps(fingerprint["metrics"], sort_keys=True)
    import hashlib
    fingerprint["signature"] = hashlib.sha256(sig_data.encode("utf-8")).hexdigest()[:16]

    # Save
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    out_path = FINGERPRINT_DIR / f"{stamp}-{label}.json"
    out_path.write_text(json.dumps(fingerprint, indent=2), encoding="utf-8")

    return fingerprint

def compare(fp_a_path: str, fp_b_path: str) -> None:
    """Compare two fingerprints."""
    a = json.loads(Path(fp_a_path).read_text(encoding="utf-8"))
    b = json.loads(Path(fp_b_path).read_text(encoding="utf-8"))

    print(f"Comparing: {a.get('label')} vs {b.get('label')}")
    print(f"  Signatures: {a.get('signature')} vs {b.get('signature')}")

    if a.get("signature") == b.get("signature"):
        print("  IDENTICAL behavior.")
        return

    metrics_a = a.get("metrics", {})
    metrics_b = b.get("metrics", {})
    all_keys = set(list(metrics_a.keys()) + list(metrics_b.keys()))

    diffs = []
    for key in sorted(all_keys):
        va = metrics_a.get(key)
        vb = metrics_b.get(key)
        if va != vb:
            diffs.append((key, va, vb))

    print(f"  Differences ({len(diffs)}):")
    for key, va, vb in diffs:
        print(f"    {key}: {va} -> {vb}")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: behavioral_fingerprint.py [generate|compare|list]")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "generate":
        label = sys.argv[2] if len(sys.argv) > 2 else "session"
        fp = generate_fingerprint(label)
        print(f"Fingerprint generated: {fp['signature']}")
        for k, v in fp["metrics"].items():
            print(f"  {k}: {v}")
    elif cmd == "compare":
        if len(sys.argv) < 4:
            print("Usage: behavioral_fingerprint.py compare <fp_a.json> <fp_b.json>")
            sys.exit(1)
        compare(sys.argv[2], sys.argv[3])
    elif cmd == "list":
        FINGERPRINT_DIR.mkdir(parents=True, exist_ok=True)
        for f in sorted(FINGERPRINT_DIR.glob("*.json")):
            fp = json.loads(f.read_text(encoding="utf-8"))
            print(f"  {f.name}: sig={fp.get('signature', '?')} label={fp.get('label', '?')}")

if __name__ == "__main__":
    main()
