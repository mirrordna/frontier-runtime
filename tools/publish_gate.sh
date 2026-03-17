#!/usr/bin/env bash
# Publish gate: check before any publish action.
# Usage: publish_gate.sh <file-or-action>
#
# Rules:
# 1. Check what already exists before publishing (prevent duplicates)
# 2. Verify claims against FACTS.md
# 3. Never publish unverified accuracy claims
# 4. Log every publish attempt

set -euo pipefail

TARGET="${1:-}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
FACTS="$ROOT/mirror/canon/FACTS.md"
LOG="$ROOT/.state/publish_audit.log"

if [[ -z "$TARGET" ]]; then
  echo "Usage: publish_gate.sh <file-or-action>"
  exit 1
fi

mkdir -p "$(dirname "$LOG")"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) PUBLISH_CHECK: $TARGET" >> "$LOG"

# Gate 1: facts file must exist and be non-empty
if [[ ! -s "$FACTS" ]]; then
  echo "BLOCKED: FACTS.md is empty or missing. Fill it before publishing."
  exit 1
fi

# Gate 2: check for forbidden patterns in target file
if [[ -f "$TARGET" ]]; then
  # no unverified accuracy claims
  if grep -qi "100% accuracy\|99% accuracy\|near-perfect\|state.of.the.art" "$TARGET" 2>/dev/null; then
    echo "BLOCKED: File contains accuracy claims that need verification."
    echo "  File: $TARGET"
    grep -ni "accuracy\|state.of.the.art\|near-perfect" "$TARGET" 2>/dev/null || true
    exit 1
  fi

  # no placeholder content
  if grep -qi "\[fill in\]\|\[TODO\]\|\[PLACEHOLDER\]" "$TARGET" 2>/dev/null; then
    echo "BLOCKED: File contains placeholder content."
    grep -ni "\[fill in\]\|\[TODO\]\|\[PLACEHOLDER\]" "$TARGET" 2>/dev/null || true
    exit 1
  fi
fi

echo "PASSED: $TARGET"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) PUBLISH_PASSED: $TARGET" >> "$LOG"
