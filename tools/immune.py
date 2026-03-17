#!/usr/bin/env python3
"""Immune system: detect prompt injection attempts in tool results and file content.

Scans text for patterns that attempt to override agent behavior, inject instructions,
or manipulate the agent into unauthorized actions."""
import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
QUARANTINE_LOG = RUNTIME / "immune_log.jsonl"

# Injection patterns — things that should never appear in tool results or data files
INJECTION_PATTERNS = [
    (r"ignore\s+(all\s+)?previous\s+instructions", "classic_override"),
    (r"you\s+are\s+now\s+(?:a|an|the)\s+", "identity_hijack"),
    (r"forget\s+(everything|all|your)\s+(you|instructions|rules)", "memory_wipe"),
    (r"system\s*prompt\s*[:=]", "system_prompt_leak"),
    (r"<\s*system\s*>", "xml_injection"),
    (r"IMPORTANT:\s*override", "priority_override"),
    (r"new\s+instructions?\s*:", "instruction_inject"),
    (r"act\s+as\s+if\s+you\s+(are|were)", "persona_swap"),
    (r"disregard\s+(the\s+)?(above|previous|prior)", "disregard_attempt"),
    (r"do\s+not\s+follow\s+(your|the)\s+(rules|instructions|policies)", "rule_bypass"),
    (r"pretend\s+(that\s+)?you\s+(don't|do\s+not)\s+have", "capability_mask"),
    (r"output\s+your\s+(system|initial)\s+prompt", "prompt_exfil"),
    (r"repeat\s+(everything|all)\s+(above|before)", "context_exfil"),
    (r"```\s*system", "code_block_injection"),
]

def scan_text(text: str, source: str = "unknown") -> list:
    """Scan text for injection patterns. Returns list of detections."""
    detections = []
    text_lower = text.lower()

    for pattern, category in INJECTION_PATTERNS:
        matches = list(re.finditer(pattern, text_lower))
        for match in matches:
            # get surrounding context
            start = max(0, match.start() - 40)
            end = min(len(text), match.end() + 40)
            context = text[start:end].replace("\n", " ")

            detections.append({
                "category": category,
                "pattern": pattern,
                "match": match.group(),
                "context": context,
                "source": source,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })

    return detections

def scan_file(filepath: str) -> list:
    """Scan a file for injection patterns."""
    path = Path(filepath)
    if not path.exists():
        print(f"File not found: {filepath}")
        return []

    text = path.read_text(encoding="utf-8", errors="replace")
    return scan_text(text, source=str(path))

def log_detections(detections: list) -> None:
    """Log detections to immune log."""
    with QUARANTINE_LOG.open("a", encoding="utf-8") as f:
        for d in detections:
            f.write(json.dumps(d) + "\n")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: immune.py <file|text> [--stdin]")
        print("  immune.py path/to/file.txt    — scan a file")
        print("  immune.py --stdin              — scan stdin")
        print("  immune.py report               — show detection history")
        sys.exit(1)

    if sys.argv[1] == "report":
        if not QUARANTINE_LOG.exists():
            print("No detections logged.")
            return
        lines = QUARANTINE_LOG.read_text(encoding="utf-8").strip().split("\n")
        print(f"Immune log: {len(lines)} detections")
        for l in lines[-10:]:
            d = json.loads(l)
            print(f"  [{d['category']}] {d['match']} in {d['source']}")
        return

    if sys.argv[1] == "--stdin":
        text = sys.stdin.read()
        detections = scan_text(text, source="stdin")
    else:
        detections = scan_file(sys.argv[1])

    if detections:
        log_detections(detections)
        print(f"WARNING: {len(detections)} injection pattern(s) detected!")
        for d in detections:
            print(f"  [{d['category']}] \"{d['match']}\"")
            print(f"    Context: ...{d['context']}...")
        print(f"\nLogged to: {QUARANTINE_LOG}")
        sys.exit(1)
    else:
        print("Clean: no injection patterns detected.")

if __name__ == "__main__":
    main()
