#!/usr/bin/env python3
"""Trust score: agent earns autonomy through verified work.

Each verified ship +1, each scar -2. Score determines mode permissions.
Trust is earned, not configured."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
TRUST_FILE = RUNTIME / "trust.json"

THRESHOLDS = {
    "locked": {"min": float("-inf"), "max": 0, "mode": "PLAN", "write": False, "deploy": False},
    "cautious": {"min": 1, "max": 9, "mode": "PLAN", "write": False, "deploy": False},
    "standard": {"min": 10, "max": 24, "mode": "EXECUTE", "write": True, "deploy": False},
    "trusted": {"min": 25, "max": 49, "mode": "EXECUTE", "write": True, "deploy": False},
    "autonomous": {"min": 50, "max": float("inf"), "mode": "EXECUTE", "write": True, "deploy": True},
}

def count_jsonl(path: Path) -> int:
    if not path.exists():
        return 0
    return len([l for l in path.read_text(encoding="utf-8").strip().split("\n") if l.strip()])

def count_verified_ships(path: Path) -> int:
    if not path.exists():
        return 0
    count = 0
    for line in path.read_text(encoding="utf-8").strip().split("\n"):
        if line.strip():
            entry = json.loads(line)
            if entry.get("verified"):
                count += 1
    return count

def compute() -> dict:
    ships_verified = count_verified_ships(RUNTIME / "SHIPLOG.jsonl")
    ships_total = count_jsonl(RUNTIME / "SHIPLOG.jsonl")
    scars = count_jsonl(RUNTIME / "SCARS.jsonl")

    score = (ships_verified * 1) - (scars * 2)

    # determine tier
    tier = "locked"
    for name, t in THRESHOLDS.items():
        if t["min"] <= score <= t["max"]:
            tier = name
            break

    tier_config = THRESHOLDS[tier]
    return {
        "score": score,
        "tier": tier,
        "ships_verified": ships_verified,
        "ships_total": ships_total,
        "scars": scars,
        "recommended_mode": tier_config["mode"],
        "write_allowed": tier_config["write"],
        "deploy_allowed": tier_config["deploy"],
        "next_tier": None
    }

def main() -> None:
    result = compute()

    # find next tier
    for name, t in THRESHOLDS.items():
        if t["min"] > result["score"]:
            result["next_tier"] = f"{name} (need score >= {t['min']})"
            break

    TRUST_FILE.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"Trust score: {result['score']} ({result['tier']})")
    print(f"  Ships (verified): {result['ships_verified']}/{result['ships_total']}")
    print(f"  Scars: {result['scars']} (each costs -2)")
    print(f"  Mode: {result['recommended_mode']} | Write: {result['write_allowed']} | Deploy: {result['deploy_allowed']}")
    if result["next_tier"]:
        print(f"  Next tier: {result['next_tier']}")

if __name__ == "__main__":
    main()
