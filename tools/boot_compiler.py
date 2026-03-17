#!/usr/bin/env python3
"""Boot compiler: compiles canon + runtime + scars + facts + baton into a single context document."""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "mirror" / "canon"
RUNTIME = ROOT / "mirror" / "runtime"

CANON_FILES = [
    "SELF_CANON.md",
    "VOICE.md",
    "PRINCIPLES.md",
    "PROJECT_INDEX.md",
    "POLICIES.md",
    "FACTS.md",
    "PAUL_CORE_BIO.md",
    "PAUL_OPERATOR_BIO.md",
    "PAUL_PUBLIC_BIO.md",
]

def read_if_exists(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return ""

def read(name: str) -> str:
    return (CANON / name).read_text(encoding="utf-8").strip()

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def load_json(path: Path, default=None):
    if not path.exists():
        return default or {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default or {}

def load_recent_scars(max_count: int = 5) -> list:
    scars_path = RUNTIME / "SCARS.jsonl"
    if not scars_path.exists():
        return []
    lines = [l for l in scars_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    entries = [json.loads(l) for l in lines[-max_count:]]
    return entries

def load_recent_ships(max_count: int = 5) -> list:
    ships_path = RUNTIME / "SHIPLOG.jsonl"
    if not ships_path.exists():
        return []
    lines = [l for l in ships_path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    entries = [json.loads(l) for l in lines[-max_count:]]
    return entries

def main() -> None:
    # Compile canon
    canon_docs = {}
    for name in CANON_FILES:
        path = CANON / name
        if path.exists():
            canon_docs[name] = read(name)
    canon_concat = "\n\n".join(f"# FILE: {name}\n{body}" for name, body in canon_docs.items())

    # Load runtime state
    active_task = load_json(RUNTIME / "ACTIVE_TASK.json")
    active_mode = load_json(RUNTIME / "ACTIVE_MODE.json")
    approvals = load_json(RUNTIME / "APPROVAL_STATE.json")
    open_loops = load_json(RUNTIME / "OPEN_LOOPS.json")
    baton = load_json(RUNTIME / "baton.json")
    budget = load_json(RUNTIME / "BUDGET.json")

    # Load scars and ships
    scars = load_recent_scars()
    ships = load_recent_ships()

    # Build scars section
    scars_md = ""
    if scars:
        scar_lines = []
        for s in scars:
            scar_lines.append(f"- [{s.get('category')}] {s.get('description', '')}")
        scars_md = "\n## Scars (do not repeat)\n" + "\n".join(scar_lines)

    # Build ships section
    ships_md = ""
    if ships:
        ship_lines = []
        for s in ships:
            verified = "verified" if s.get("verified") else "UNVERIFIED"
            ship_lines.append(f"- {s.get('name', '?')} ({verified})")
        ships_md = "\n## Recent ships\n" + "\n".join(ship_lines)

    # Build baton section
    baton_md = ""
    if baton.get("title"):
        baton_md = f"\n## Baton (from previous session)\n- {baton['title']}"
        if baton.get("next_steps") and isinstance(baton["next_steps"], list):
            for step in baton["next_steps"][:3]:
                baton_md += f"\n  - {step}"

    compiled_md = f"""# Boot Compiled

## Canon hash
`{sha(canon_concat)}`

## Runtime summary
- task_id: {active_task.get("task_id")}
- title: {active_task.get("title")}
- mode: {active_mode.get("mode")}
- write_enabled: {active_mode.get("write_enabled")}
- deploy_enabled: {active_mode.get("deploy_enabled")}
- budget: {budget.get('max_tool_calls_per_task', '?')} tool calls max
{baton_md}
{scars_md}
{ships_md}

## Canon (compiled)
{canon_concat}

## Runtime state
### Active task
```json
{json.dumps(active_task, indent=2)}
```

### Active mode
```json
{json.dumps(active_mode, indent=2)}
```

### Approval state
```json
{json.dumps(approvals, indent=2)}
```

### Open loops
```json
{json.dumps(open_loops, indent=2)}
```

### Budget
```json
{json.dumps(budget, indent=2)}
```
"""
    (RUNTIME / "BOOT_COMPILED.md").write_text(compiled_md, encoding="utf-8")

    self_card = {
        "name": "Paul Desai",
        "roles": ["founder", "builder", "operator"],
        "style": ["concise", "direct", "rhythm-aware", "buildable"],
        "non_negotiables": [
            "truth over theatrics",
            "user-owned memory",
            "explicit consent for action",
            "provenance over vague recall",
            "recoverability over cleverness"
        ],
        "canon_hash": sha(canon_concat),
        "scar_count": len(scars),
        "ship_count": len(ships)
    }
    (RUNTIME / "SELF_CARD.json").write_text(json.dumps(self_card, indent=2), encoding="utf-8")

    active_context = {
        "task": active_task,
        "mode": active_mode,
        "approvals": approvals,
        "open_loops": open_loops,
        "baton": baton,
        "budget": budget,
        "canon_hash": sha(canon_concat),
        "precedence": [
            ".state/task.json",
            "mirror/runtime/ACTIVE_CONTEXT.json",
            "mirror/canon/POLICIES.md",
            "mirror/canon/PRINCIPLES.md",
            "mirror/canon/FACTS.md",
            "other canon files",
            "curated memory",
            "raw intake"
        ]
    }
    (RUNTIME / "ACTIVE_CONTEXT.json").write_text(json.dumps(active_context, indent=2), encoding="utf-8")
    print("Compiled boot context into mirror/runtime/")
    print(f"  Canon hash: {sha(canon_concat)[:16]}")
    print(f"  Scars: {len(scars)}, Ships: {len(ships)}")
    if baton.get("title"):
        print(f"  Baton: {baton['title']}")

if __name__ == "__main__":
    main()
