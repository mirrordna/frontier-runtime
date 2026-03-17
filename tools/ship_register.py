#!/usr/bin/env python3
"""Register a shipped feature/artifact to the ship log."""
import json
import sys
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SHIPLOG = ROOT / "mirror" / "runtime" / "SHIPLOG.jsonl"

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Register a ship")
    parser.add_argument("--name", required=True, help="What was shipped")
    parser.add_argument("--module", default="", help="File or module path")
    parser.add_argument("--description", default="", help="What it does")
    parser.add_argument("--proof", default="", help="Verification evidence")
    args = parser.parse_args()

    now = datetime.now(timezone.utc).isoformat()
    entry = {
        "id": f"ship:{sha(args.name + now)}",
        "name": args.name,
        "module": args.module,
        "description": args.description,
        "proof": args.proof,
        "timestamp": now,
        "verified": bool(args.proof)
    }

    with SHIPLOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

    # count
    lines = SHIPLOG.read_text(encoding="utf-8").strip().split("\n")
    count = len([l for l in lines if l.strip()])
    print(f"Ship #{count} registered: {args.name}")
    if args.proof:
        print(f"  Proof: {args.proof}")
    else:
        print("  WARNING: No proof provided. Ship is unverified.")

if __name__ == "__main__":
    main()
