# Project Runtime Rules

See @mirror/runtime/BOOT_COMPILED.md for compiled canon and current runtime.

## Execution rules
- read current task state before planning or editing
- do not claim completion without verifier proof
- preserve handoff, baton, and state on stop
- if changed files diverge from task scope, stop and re-plan
- if uncertain, prefer evidence over memory
- never state a number from memory — use mirror/canon/FACTS.md
- log every ship with proof via `python3 tools/ship_register.py`
- record mistakes as scars via `python3 tools/scar_append.py`
- check budget before long operations — budget is tracked per session
- run shadow mode before committing if the plan is complex

## Continuity rules
- every session ends with a baton (mirror/runtime/baton.json)
- every session ends with a handoff (.state/handoff.md)
- self-critique is logged at session end
- cold starts are system failure — the baton prevents them

## Safety rules
- publish actions pass through `tools/publish_gate.sh` first
- snapshot state before structural changes: `python3 tools/snapshot.py`
- rollback if something breaks: `python3 tools/rollback.py <snapshot>`
- drift detector blocks completion if scope has crept

## Working directories
- runtime state: `./.state/`
- hook scripts: `./.claude/scripts/`
- agent cards: `./.claude/agents/`
- canon + graph: `./mirror/`
- snapshots: `./.snapshots/`
- tools: `./tools/`
