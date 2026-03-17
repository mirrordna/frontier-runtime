#!/usr/bin/env python3
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT / "mirror" / "curated"
GRAPH = ROOT / "mirror" / "graph"

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def emit_node(node_type: str, title: str, summary: str, source_path: str, processor: str, confidence: float = 0.7):
    node = {
        "id": f"{node_type}:{sha(title + source_path)}",
        "type": node_type,
        "title": title,
        "summary": summary,
        "source_path": source_path,
        "timestamp": now(),
        "confidence": confidence,
        "processor": processor,
        "hash": sha(summary),
        "status": "curated"
    }
    with (GRAPH / "nodes.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(node) + "\n")

def main() -> None:
    for folder, node_type in [("entities", "artifact"), ("claims", "claim"), ("decisions", "decision"), ("summaries", "artifact")]:
        base = CURATED / folder
        for file in base.glob("*.md"):
            text = file.read_text(encoding="utf-8").strip()
            if not text:
                continue
            title = file.stem.replace("_", " ")
            emit_node(node_type=node_type, title=title, summary=text[:500], source_path=str(file.relative_to(ROOT)), processor="graph_builder.py")
    print("MirrorGraph node build complete.")

if __name__ == "__main__":
    main()
