#!/usr/bin/env python3
"""Semantic dedup: check if something equivalent already exists before creating.

Prevents rebuilding what's already shipped. Scans file names, function names,
and content patterns for near-duplicates."""
import json
import sys
import os
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

def normalize(text: str) -> str:
    """Normalize text for comparison."""
    return text.lower().replace("-", "_").replace(" ", "_").strip()

def extract_keywords(text: str) -> set:
    """Extract meaningful keywords from text."""
    stop_words = {"the", "a", "an", "is", "are", "was", "were", "be", "been",
                  "being", "have", "has", "had", "do", "does", "did", "will",
                  "would", "could", "should", "may", "might", "must", "shall",
                  "can", "need", "dare", "ought", "used", "to", "of", "in",
                  "for", "on", "with", "at", "by", "from", "as", "into",
                  "through", "during", "before", "after", "above", "below",
                  "and", "but", "or", "not", "no", "nor", "so", "yet", "both",
                  "either", "neither", "each", "every", "all", "any", "few",
                  "more", "most", "other", "some", "such", "that", "these",
                  "this", "those", "what", "which", "who", "whom", "it", "its",
                  "def", "class", "import", "from", "return", "if", "else",
                  "elif", "try", "except", "finally", "with", "as", "pass",
                  "self", "none", "true", "false"}

    words = set()
    for word in text.lower().split():
        clean = ''.join(c for c in word if c.isalnum() or c == '_')
        if clean and len(clean) > 2 and clean not in stop_words:
            words.add(clean)
    return words

def similarity(set_a: set, set_b: set) -> float:
    """Jaccard similarity between two keyword sets."""
    if not set_a or not set_b:
        return 0.0
    intersection = set_a & set_b
    union = set_a | set_b
    return len(intersection) / len(union)

def scan_for_duplicates(target_name: str, target_content: str = "", search_dirs: list = None) -> list:
    """Find potential duplicates of target in search directories."""
    if search_dirs is None:
        search_dirs = [
            ROOT / "tools",
            ROOT / "repo_template" / ".claude" / "scripts",
            ROOT / "repo_template" / ".claude" / "agents",
            ROOT / "mirror",
        ]

    target_norm = normalize(target_name)
    target_keywords = extract_keywords(target_name + " " + target_content[:500])
    matches = []

    for search_dir in search_dirs:
        if not search_dir.exists():
            continue
        for f in search_dir.rglob("*"):
            if not f.is_file():
                continue
            if f.suffix not in (".py", ".sh", ".md", ".json"):
                continue

            file_norm = normalize(f.stem)

            # exact name match
            if file_norm == target_norm:
                matches.append({
                    "path": str(f.relative_to(ROOT)),
                    "match_type": "exact_name",
                    "similarity": 1.0
                })
                continue

            # partial name overlap
            if target_norm in file_norm or file_norm in target_norm:
                matches.append({
                    "path": str(f.relative_to(ROOT)),
                    "match_type": "name_overlap",
                    "similarity": 0.8
                })
                continue

            # content similarity (only if target has content)
            if target_content and f.stat().st_size < 50000:
                try:
                    file_content = f.read_text(encoding="utf-8", errors="replace")
                    file_keywords = extract_keywords(file_content[:500])
                    sim = similarity(target_keywords, file_keywords)
                    if sim > 0.3:
                        matches.append({
                            "path": str(f.relative_to(ROOT)),
                            "match_type": "content_similar",
                            "similarity": round(sim, 3)
                        })
                except Exception:
                    pass

    return sorted(matches, key=lambda x: -x["similarity"])

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: semantic_dedup.py <name> [content-file]")
        print("  Checks if something with this name/content already exists.")
        sys.exit(1)

    name = sys.argv[1]
    content = ""
    if len(sys.argv) > 2:
        content_path = Path(sys.argv[2])
        if content_path.exists():
            content = content_path.read_text(encoding="utf-8", errors="replace")

    matches = scan_for_duplicates(name, content)

    if matches:
        print(f"POTENTIAL DUPLICATES for '{name}':")
        for m in matches[:5]:
            print(f"  [{m['match_type']}] {m['path']} (similarity={m['similarity']})")
        print(f"\nCheck these before creating a new file.")
    else:
        print(f"No duplicates found for '{name}'. Safe to create.")

if __name__ == "__main__":
    main()
