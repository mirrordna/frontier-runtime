#!/usr/bin/env python3
"""Scan MirrorGraph for contradicting nodes and unresolved conflicts.

Checks curated claims/decisions for semantic conflicts using simple heuristics.
Flags contradictions for quarantine before canonization."""
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT / "mirror" / "curated"
GRAPH = ROOT / "mirror" / "graph"
QUARANTINE = ROOT / "mirror" / "curated" / "quarantine"

def load_curated(folder: str) -> list:
    base = CURATED / folder
    items = []
    for f in base.glob("*.md"):
        if f.name == ".gitkeep":
            continue
        items.append({
            "path": str(f.relative_to(ROOT)),
            "name": f.stem,
            "content": f.read_text(encoding="utf-8").strip()
        })
    return items

def find_conflicts(items: list) -> list:
    """Simple conflict detection: same topic, different assertions."""
    conflicts = []
    negation_pairs = [
        ("is", "is not"), ("should", "should not"), ("must", "must not"),
        ("enable", "disable"), ("allow", "deny"), ("true", "false"),
        ("yes", "no"), ("always", "never"), ("required", "optional")
    ]

    for i, a in enumerate(items):
        for j, b in enumerate(items):
            if i >= j:
                continue
            # check for keyword overlap + negation
            a_words = set(a["content"].lower().split())
            b_words = set(b["content"].lower().split())
            overlap = a_words & b_words
            if len(overlap) < 3:
                continue

            for pos, neg in negation_pairs:
                if (pos in a["content"].lower() and neg in b["content"].lower()) or \
                   (neg in a["content"].lower() and pos in b["content"].lower()):
                    conflicts.append({
                        "type": "potential_contradiction",
                        "item_a": a["path"],
                        "item_b": b["path"],
                        "signal": f"{pos}/{neg} pair with {len(overlap)} shared keywords",
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    })
    return conflicts

def main() -> None:
    all_items = []
    for folder in ["claims", "decisions", "entities", "summaries"]:
        all_items.extend(load_curated(folder))

    if not all_items:
        print("No curated items to scan.")
        return

    conflicts = find_conflicts(all_items)

    if conflicts:
        QUARANTINE.mkdir(parents=True, exist_ok=True)
        report_path = QUARANTINE / "conflicts.json"
        report_path.write_text(json.dumps(conflicts, indent=2), encoding="utf-8")
        print(f"CONFLICTS FOUND: {len(conflicts)}")
        for c in conflicts:
            print(f"  {c['item_a']} <-> {c['item_b']}: {c['signal']}")
        print(f"\nWritten to: {report_path}")
        print("Resolve these before running canonize.py")
    else:
        print(f"No conflicts found across {len(all_items)} curated items.")

    # also check graph edges for explicit contradicts edges
    edges_file = GRAPH / "edges.jsonl"
    if edges_file.exists():
        edge_lines = edges_file.read_text(encoding="utf-8").strip().split("\n")
        contradicts = [json.loads(l) for l in edge_lines if l.strip() and json.loads(l).get("type") == "contradicts"]
        if contradicts:
            print(f"\nGraph contradicts edges: {len(contradicts)}")
            for e in contradicts:
                print(f"  {e.get('from')} contradicts {e.get('to')}")

if __name__ == "__main__":
    main()
