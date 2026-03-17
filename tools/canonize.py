#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT / "mirror" / "curated"
CANON = ROOT / "mirror" / "canon"

def main() -> None:
    print("Canonizer stub.")
    print("Review curated memory, resolve conflicts, and manually promote stable truths into canon.")
    print("Suggested sources:")
    for folder in ["claims", "decisions", "entities", "summaries"]:
        files = list((CURATED / folder).glob("*.md"))
        print(f"  {folder}: {len(files)} files")

if __name__ == "__main__":
    main()
