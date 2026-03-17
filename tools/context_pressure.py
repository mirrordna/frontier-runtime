#!/usr/bin/env python3
"""Context pressure gauge: estimate how full the context window is.

Tracks cumulative input/output tokens and warns before compaction hits.
Proactively triggers glyph generation and state crystallization."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
PRESSURE_FILE = RUNTIME / "context_pressure.json"

# Approximate context limits by model
CONTEXT_LIMITS = {
    "opus": 200000,
    "sonnet": 200000,
    "haiku": 200000,
    "default": 200000,
}

def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 chars per token for English."""
    return len(text) // 4

def measure_runtime_size() -> dict:
    """Measure total size of files that get loaded into context."""
    sizes = {}
    for f in RUNTIME.glob("*"):
        if f.is_file() and f.suffix in (".md", ".json", ".jsonl", ".txt"):
            content = f.read_text(encoding="utf-8", errors="replace")
            sizes[f.name] = {
                "chars": len(content),
                "est_tokens": estimate_tokens(content)
            }

    # also measure canon
    canon_dir = ROOT / "mirror" / "canon"
    if canon_dir.exists():
        for f in canon_dir.glob("*.md"):
            content = f.read_text(encoding="utf-8", errors="replace")
            sizes[f"canon/{f.name}"] = {
                "chars": len(content),
                "est_tokens": estimate_tokens(content)
            }

    # state dir
    state_dir = ROOT / ".state"
    if state_dir.exists():
        for f in state_dir.glob("*"):
            if f.is_file():
                content = f.read_text(encoding="utf-8", errors="replace")
                sizes[f"state/{f.name}"] = {
                    "chars": len(content),
                    "est_tokens": estimate_tokens(content)
                }

    return sizes

def main() -> None:
    model = sys.argv[1] if len(sys.argv) > 1 else "default"
    limit = CONTEXT_LIMITS.get(model, CONTEXT_LIMITS["default"])

    sizes = measure_runtime_size()
    total_tokens = sum(v["est_tokens"] for v in sizes.values())
    pressure = total_tokens / limit

    # sort by size
    sorted_files = sorted(sizes.items(), key=lambda x: x[1]["est_tokens"], reverse=True)

    result = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "context_limit": limit,
        "runtime_tokens": total_tokens,
        "pressure": round(pressure, 4),
        "percent": round(pressure * 100, 1),
        "status": "ok" if pressure < 0.5 else "warn" if pressure < 0.8 else "critical",
        "top_files": {k: v["est_tokens"] for k, v in sorted_files[:10]},
        "recommendation": None
    }

    if pressure > 0.8:
        result["recommendation"] = "CRITICAL: Generate glyph NOW. Crystallize state. Compaction imminent."
    elif pressure > 0.5:
        result["recommendation"] = "WARN: Consider compressing SHIPLOG and session_log. Generate fresh glyph."
    elif pressure > 0.3:
        result["recommendation"] = "OK but growing. Monitor SCARS.jsonl and session_log.jsonl sizes."

    PRESSURE_FILE.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"Context pressure: {result['percent']}% ({result['status']})")
    print(f"  Runtime tokens: ~{total_tokens:,} / {limit:,}")
    print(f"  Top consumers:")
    for name, tokens in list(result["top_files"].items())[:5]:
        print(f"    {name}: ~{tokens:,} tokens")
    if result["recommendation"]:
        print(f"  {result['recommendation']}")

if __name__ == "__main__":
    main()
