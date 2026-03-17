#!/usr/bin/env python3
"""Temporal decay: reduce confidence of curated memory based on age.

Claims and decisions lose confidence over time unless re-verified.
Run periodically to keep the memory graph honest."""
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "mirror" / "graph"
NODES_FILE = GRAPH / "nodes.jsonl"

# Decay rates per node type (confidence reduction per day)
DECAY_RATES = {
    "claim": 0.005,      # claims decay fastest
    "decision": 0.002,   # decisions are stickier
    "artifact": 0.001,   # artifacts barely decay
    "task": 0.01,        # tasks decay fast — old tasks are irrelevant
    "session": 0.02,     # sessions decay fastest
}

MIN_CONFIDENCE = 0.1  # floor — never decay below this

def main() -> None:
    if not NODES_FILE.exists() or not NODES_FILE.read_text(encoding="utf-8").strip():
        print("No nodes to decay.")
        return

    now = datetime.now(timezone.utc)
    lines = NODES_FILE.read_text(encoding="utf-8").strip().split("\n")
    updated = []
    decayed_count = 0

    for line in lines:
        if not line.strip():
            continue
        node = json.loads(line)
        node_type = node.get("type", "artifact")
        rate = DECAY_RATES.get(node_type, 0.001)
        confidence = node.get("confidence", 0.7)

        ts = node.get("timestamp")
        if ts:
            try:
                created = datetime.fromisoformat(ts)
                age_days = (now - created).total_seconds() / 86400
                new_confidence = max(MIN_CONFIDENCE, confidence - (rate * age_days))
                if new_confidence < confidence:
                    node["confidence"] = round(new_confidence, 4)
                    node["decayed_at"] = now.isoformat()
                    decayed_count += 1
            except (ValueError, TypeError):
                pass

        updated.append(json.dumps(node))

    NODES_FILE.write_text("\n".join(updated) + "\n", encoding="utf-8")
    print(f"Decay pass complete: {decayed_count}/{len(updated)} nodes decayed")

    # report low-confidence nodes
    for line in updated:
        node = json.loads(line)
        if node.get("confidence", 1.0) < 0.3:
            print(f"  LOW: {node.get('title', '?')} ({node.get('type')}) confidence={node['confidence']}")

if __name__ == "__main__":
    main()
