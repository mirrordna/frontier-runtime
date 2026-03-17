#!/usr/bin/env bash
set -euo pipefail

TARGET_REPO="${1:-}"
if [[ -z "$TARGET_REPO" ]]; then
  echo "Usage: bash install.sh /path/to/your/repo"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE_DIR="$SCRIPT_DIR/repo_template"

mkdir -p "$TARGET_REPO"

copy_if_missing() {
  local src="$1"
  local dst="$2"
  if [[ -e "$dst" ]]; then
    echo "Skip existing: $dst"
  else
    mkdir -p "$(dirname "$dst")"
    cp "$src" "$dst"
    echo "Created: $dst"
  fi
}

# copy template files while preserving existing user files
while IFS= read -r -d '' file; do
  rel="${file#$TEMPLATE_DIR/}"
  copy_if_missing "$file" "$TARGET_REPO/$rel"
done < <(find "$TEMPLATE_DIR" -type f -print0)

# ensure all directories exist
mkdir -p "$TARGET_REPO/.state"
mkdir -p "$TARGET_REPO/.claude/scripts"
mkdir -p "$TARGET_REPO/.claude/agents"
mkdir -p "$TARGET_REPO/.snapshots"

echo
echo "Installed frontier runtime v2 scaffold into: $TARGET_REPO"
echo
echo "Next:"
echo "  1. Review $TARGET_REPO/CLAUDE.md"
echo "  2. Review $TARGET_REPO/.claude/settings.json"
echo "  3. Copy mirror/ into your preferred vault or repo root"
echo "  4. Copy tools/ alongside your repo (or into it)"
echo "  5. Run: python3 tools/boot_compiler.py"
echo "  6. Start Claude Code and run benchmark/golden_task.md"
echo
echo "New in v2:"
echo "  - Scar system (learned mistakes)"
echo "  - Ship log (delivery proof)"
echo "  - Baton system (warm starts)"
echo "  - Budget gate (runaway prevention)"
echo "  - Drift detector"
echo "  - Shadow mode (dry-run agent)"
echo "  - Context glyph (survives compaction)"
echo "  - Self-critique + calibration"
echo "  - Consent ledger (approval audit)"
echo "  - Temporal decay"
echo "  - Conflict scanner + quarantine"
echo "  - Canon merge (multi-repo inheritance)"
echo "  - Snapshot + rollback"
echo "  - Publish gate"
echo "  - Replay traces"
echo "  - Facts file"
