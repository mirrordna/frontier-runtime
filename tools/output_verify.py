#!/usr/bin/env python3
"""Output verification: hash written content and verify byte-level integrity.

After writing a file, hash the content and compare to intended content.
Catches silent corruption, partial writes, encoding issues."""
import json
import hashlib
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "mirror" / "runtime"
VERIFY_LOG = RUNTIME / "output_verify_log.jsonl"

def hash_content(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def verify_file(filepath: str, expected_hash: str = "", expected_content: str = "") -> dict:
    """Verify a file matches expected content or hash."""
    path = Path(filepath)
    result = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "file": filepath,
        "exists": path.exists(),
        "verified": False,
        "method": None,
        "details": None
    }

    if not path.exists():
        result["details"] = "File does not exist"
        return result

    actual_content = path.read_text(encoding="utf-8")
    actual_hash = hash_content(actual_content)
    actual_size = len(actual_content)

    result["actual_hash"] = actual_hash
    result["actual_size"] = actual_size

    if expected_hash:
        result["method"] = "hash"
        result["verified"] = actual_hash == expected_hash
        if not result["verified"]:
            result["details"] = f"Hash mismatch: expected {expected_hash[:16]}, got {actual_hash[:16]}"
    elif expected_content:
        expected_hash_calc = hash_content(expected_content)
        result["method"] = "content"
        result["verified"] = actual_hash == expected_hash_calc
        if not result["verified"]:
            result["details"] = f"Content mismatch: {len(expected_content)} chars expected, {actual_size} chars actual"
            # find first difference
            for i, (a, b) in enumerate(zip(actual_content, expected_content)):
                if a != b:
                    result["first_diff_at"] = i
                    result["first_diff_context"] = f"...{actual_content[max(0,i-20):i+20]}..."
                    break
    else:
        # basic integrity checks
        result["method"] = "integrity"
        result["verified"] = actual_size > 0
        if actual_size == 0:
            result["details"] = "File is empty"
        else:
            # check for null bytes (corruption signal)
            if "\x00" in actual_content:
                result["verified"] = False
                result["details"] = "File contains null bytes — possible corruption"
            else:
                result["details"] = f"Integrity OK: {actual_size} chars, hash={actual_hash[:16]}"

    # log
    with VERIFY_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(result) + "\n")

    return result

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: output_verify.py <file> [--hash <expected>] [--content <file>]")
        print("  Verify a file's integrity after writing.")
        sys.exit(1)

    filepath = sys.argv[1]

    if filepath == "report":
        if not VERIFY_LOG.exists():
            print("No verification records.")
            return
        entries = [json.loads(l) for l in VERIFY_LOG.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
        passed = sum(1 for e in entries if e.get("verified"))
        print(f"Verification report: {passed}/{len(entries)} passed")
        for e in entries[-5:]:
            status = "PASS" if e.get("verified") else "FAIL"
            print(f"  [{status}] {e.get('file')} ({e.get('method')})")
        return

    expected_hash = ""
    expected_content = ""
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--hash" and i + 1 < len(sys.argv):
            expected_hash = sys.argv[i+1]; i += 2
        elif sys.argv[i] == "--content" and i + 1 < len(sys.argv):
            content_path = Path(sys.argv[i+1])
            if content_path.exists():
                expected_content = content_path.read_text(encoding="utf-8")
            i += 2
        else:
            i += 1

    result = verify_file(filepath, expected_hash, expected_content)
    status = "VERIFIED" if result["verified"] else "FAILED"
    print(f"{status}: {filepath}")
    if result.get("details"):
        print(f"  {result['details']}")

if __name__ == "__main__":
    main()
