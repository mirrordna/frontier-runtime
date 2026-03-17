#!/usr/bin/env python3
"""Log and query human consent/approval decisions."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "mirror" / "runtime" / "consent_ledger.jsonl"

def log_consent(action: str, scope: str, approved_by: str = "human", expires: str = "session") -> None:
    entry = {
        "action": action,
        "scope": scope,
        "approved_by": approved_by,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "expires": expires,
        "revoked": False
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Consent logged: {action} (scope={scope}, expires={expires})")

def query(action: str) -> None:
    if not LEDGER.exists() or not LEDGER.read_text(encoding="utf-8").strip():
        print(f"No consent records. '{action}' requires approval.")
        return

    matches = []
    for line in LEDGER.read_text(encoding="utf-8").strip().split("\n"):
        if line.strip():
            entry = json.loads(line)
            if entry.get("action") == action and not entry.get("revoked"):
                matches.append(entry)

    if matches:
        latest = matches[-1]
        print(f"Found consent for '{action}':")
        print(f"  Scope: {latest['scope']}")
        print(f"  By: {latest['approved_by']}")
        print(f"  At: {latest['timestamp']}")
        print(f"  Expires: {latest['expires']}")
    else:
        print(f"No active consent for '{action}'. Approval required.")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: consent_log.py [log|query|list]")
        print("  log <action> <scope> [expires]")
        print("  query <action>")
        print("  list")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "log":
        if len(sys.argv) < 4:
            print("Usage: consent_log.py log <action> <scope> [expires]")
            sys.exit(1)
        expires = sys.argv[4] if len(sys.argv) > 4 else "session"
        log_consent(sys.argv[2], sys.argv[3], expires=expires)
    elif cmd == "query":
        query(sys.argv[2] if len(sys.argv) > 2 else "")
    elif cmd == "list":
        if not LEDGER.exists():
            print("No consent records.")
            return
        for line in LEDGER.read_text(encoding="utf-8").strip().split("\n"):
            if line.strip():
                e = json.loads(line)
                status = "REVOKED" if e.get("revoked") else "ACTIVE"
                print(f"  [{status}] {e['action']} scope={e['scope']} expires={e['expires']}")

if __name__ == "__main__":
    main()
