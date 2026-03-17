#!/usr/bin/env python3
"""Append a scar (learned mistake) to the runtime scar log."""
import json
import sys
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SCARS = ROOT / "mirror" / "runtime" / "SCARS.jsonl"

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: scar_append.py <category> <description>")
        print("  category: verification|publish|scope|loop|fabrication|other")
        print("  description: what happened and what to do instead")
        sys.exit(1)

    category = sys.argv[1]
    description = " ".join(sys.argv[2:])
    now = datetime.now(timezone.utc).isoformat()

    scar = {
        "id": f"scar:{sha(description + now)}",
        "category": category,
        "description": description,
        "timestamp": now,
        "rule": None,  # fill in: the rule this teaches
        "severity": "medium",
        "repeat_count": 0
    }

    with SCARS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(scar) + "\n")

    print(f"Scar recorded: {scar['id']}")
    print(f"  {category}: {description}")

    # check for repeat patterns
    if SCARS.exists():
        lines = SCARS.read_text(encoding="utf-8").strip().split("\n")
        cats = [json.loads(l).get("category") for l in lines if l.strip()]
        count = cats.count(category)
        if count >= 3:
            print(f"  WARNING: {count} scars in category '{category}' — systemic issue")

if __name__ == "__main__":
    main()
