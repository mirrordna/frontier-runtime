from __future__ import annotations
import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
STATE = ROOT / ".state"
CLAUDE = ROOT / ".claude"
MIRROR = ROOT / "mirror"
RUNTIME = MIRROR / "runtime"

def read_json(path: Path, default: Any = None) -> Any:
    if default is None:
        default = {}
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default

def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")

def append_log(path: Path, line: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(line.rstrip() + "\n")

def append_jsonl(path: Path, entry: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

def hook_input() -> dict:
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except Exception:
        return {"raw": raw}

def task_state() -> dict:
    return read_json(STATE / "task.json", {})

def checklist_state() -> dict:
    return read_json(STATE / "checklist.json", {"items": []})

def acceptance_state() -> dict:
    return read_json(STATE / "acceptance.json", {})

def blockers_state() -> dict:
    return read_json(STATE / "blockers.json", {"blockers": []})

def compiled_context() -> dict:
    return read_json(RUNTIME / "ACTIVE_CONTEXT.json", {})

def budget_state() -> dict:
    return read_json(RUNTIME / "BUDGET.json", {})

def baton_state() -> dict:
    return read_json(RUNTIME / "baton.json", {})

def scars_recent(max_count: int = 5) -> list:
    path = RUNTIME / "SCARS.jsonl"
    if not path.exists():
        return []
    lines = [l for l in path.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    return [json.loads(l) for l in lines[-max_count:]]
