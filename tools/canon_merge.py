#!/usr/bin/env python3
"""Multi-repo canon inheritance: merge base canon with project-specific overlay.

Allows a shared base canon (identity, principles, voice) to be inherited
across repos, with per-project overlays for policies and project-specific canon."""
import json
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "mirror" / "canon"
RUNTIME = ROOT / "mirror" / "runtime"

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def merge_canon(base_dir: Path, overlay_dir: Path) -> str:
    """Merge base canon with overlay. Overlay files win on conflict."""
    merged = {}

    # load base
    for f in sorted(base_dir.glob("*.md")):
        merged[f.name] = f.read_text(encoding="utf-8").strip()

    # overlay wins
    for f in sorted(overlay_dir.glob("*.md")):
        if f.name in merged:
            base_content = merged[f.name]
            overlay_content = f.read_text(encoding="utf-8").strip()
            # append overlay to base with separator
            merged[f.name] = base_content + "\n\n# PROJECT OVERLAY\n" + overlay_content
        else:
            merged[f.name] = f.read_text(encoding="utf-8").strip()

    return "\n\n".join(f"# FILE: {name}\n{body}" for name, body in merged.items())

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: canon_merge.py <base-canon-dir>")
        print("  Merges <base-canon-dir>/*.md with ./mirror/canon/*.md")
        print("  Base provides defaults; project overlay wins on conflict.")
        print()
        print("Example: canon_merge.py ~/.mirrordna/canon")
        sys.exit(1)

    base_dir = Path(sys.argv[1]).expanduser().resolve()
    if not base_dir.exists():
        print(f"Base canon dir not found: {base_dir}")
        sys.exit(1)

    merged = merge_canon(base_dir, CANON)
    merged_hash = sha(merged)

    # write merged output
    output = RUNTIME / "MERGED_CANON.md"
    output.write_text(f"# Merged Canon\n\nBase: {base_dir}\nOverlay: {CANON}\nHash: {merged_hash}\n\n{merged}", encoding="utf-8")

    print(f"Canon merged: {base_dir} + {CANON}")
    print(f"  Hash: {merged_hash[:16]}")
    print(f"  Output: {output}")

if __name__ == "__main__":
    main()
