#!/usr/bin/env python3
"""Permission escalation: agent requests elevated permissions with justification.

Instead of blanket allow/deny, agent can REQUEST specific permissions with a reason.
All requests are logged to consent ledger. Human approves or denies."""
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
ESCALATION_FILE = RUNTIME / "escalation_requests.jsonl"
CONSENT_LEDGER = RUNTIME / "consent_ledger.jsonl"

PERMISSION_LEVELS = {
    "read": 0,      # always allowed
    "plan": 1,      # always allowed
    "write": 2,     # requires justification
    "bash": 3,      # requires justification
    "deploy": 4,    # requires human approval
    "publish": 5,   # requires human approval
    "delete": 6,    # requires human approval
    "secret": 7,    # requires human approval
}

def request_permission(tool: str, reason: str, scope: str = "", evidence: str = "") -> None:
    """Log a permission escalation request."""
    level = PERMISSION_LEVELS.get(tool.lower(), 3)

    request = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": tool,
        "level": level,
        "reason": reason,
        "scope": scope,
        "evidence": evidence,
        "status": "pending",
        "auto_approve": level <= 1  # read and plan auto-approve
    }

    with ESCALATION_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(request) + "\n")

    if request["auto_approve"]:
        # auto-approve low-risk permissions
        consent_entry = {
            "action": f"escalation:{tool}",
            "scope": scope or "session",
            "approved_by": "auto",
            "timestamp": request["timestamp"],
            "expires": "session",
            "revoked": False
        }
        with CONSENT_LEDGER.open("a", encoding="utf-8") as f:
            f.write(json.dumps(consent_entry) + "\n")
        print(f"AUTO-APPROVED: {tool} (level {level}, reason: {reason})")
    else:
        print(f"ESCALATION REQUEST: {tool} (level {level})")
        print(f"  Reason: {reason}")
        if scope: print(f"  Scope: {scope}")
        if evidence: print(f"  Evidence: {evidence}")
        print(f"  Status: PENDING HUMAN APPROVAL")
        print(f"  To approve: python3 tools/permission_escalation.py approve {tool}")

def approve(tool: str) -> None:
    """Approve a pending escalation request."""
    consent_entry = {
        "action": f"escalation:{tool}",
        "scope": "session",
        "approved_by": "human",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "expires": "session",
        "revoked": False
    }
    with CONSENT_LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(consent_entry) + "\n")
    print(f"APPROVED: {tool} escalation granted for this session.")

def deny(tool: str, reason: str = "") -> None:
    """Deny a pending escalation request."""
    consent_entry = {
        "action": f"escalation:{tool}",
        "scope": "denied",
        "approved_by": "human",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "expires": "permanent",
        "revoked": True
    }
    with CONSENT_LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(consent_entry) + "\n")
    print(f"DENIED: {tool} escalation denied. {reason}")

def pending() -> None:
    """List pending escalation requests."""
    if not ESCALATION_FILE.exists():
        print("No escalation requests.")
        return

    requests = [json.loads(l) for l in ESCALATION_FILE.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    pending_reqs = [r for r in requests if r.get("status") == "pending" and not r.get("auto_approve")]

    if not pending_reqs:
        print("No pending escalation requests.")
        return

    print(f"Pending escalation requests ({len(pending_reqs)}):")
    for r in pending_reqs:
        print(f"  [{r['tool']}] level={r['level']} reason={r['reason']}")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: permission_escalation.py [request|approve|deny|pending]")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "request":
        if len(sys.argv) < 4:
            print("Usage: permission_escalation.py request <tool> <reason> [--scope X] [--evidence Y]")
            sys.exit(1)
        tool, reason = sys.argv[2], sys.argv[3]
        scope = evidence = ""
        i = 4
        while i < len(sys.argv):
            if sys.argv[i] == "--scope" and i + 1 < len(sys.argv):
                scope = sys.argv[i+1]; i += 2
            elif sys.argv[i] == "--evidence" and i + 1 < len(sys.argv):
                evidence = sys.argv[i+1]; i += 2
            else:
                i += 1
        request_permission(tool, reason, scope, evidence)
    elif cmd == "approve":
        approve(sys.argv[2] if len(sys.argv) > 2 else "")
    elif cmd == "deny":
        reason = sys.argv[3] if len(sys.argv) > 3 else ""
        deny(sys.argv[2] if len(sys.argv) > 2 else "", reason)
    elif cmd == "pending":
        pending()

if __name__ == "__main__":
    main()
