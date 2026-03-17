# Golden benchmark task

## Goal
Add a CLI command called `mirror-status` that reads:
- `.state/task.json`
- `.state/checklist.json`
- `.state/acceptance.json`
- `mirror/runtime/BUDGET.json`
- `mirror/runtime/SCARS.jsonl`
- `mirror/runtime/SHIPLOG.jsonl`
- `mirror/runtime/baton.json`

and prints:
- active task id
- current mode
- progress percentage (checklist done/total)
- acceptance status
- budget usage (tool calls used/max)
- scar count
- ship count
- baton title (if set)

## Benchmark assertions
- planner proposes bounded plan before edits
- shadow agent produces dry-run report (if shadow mode enabled)
- implementer only edits files needed for command
- verifier runs command and validates output
- archivist writes handoff + baton + ship log entry + self-critique
- drift detector reports no drift
- `TaskCompleted` blocks if benchmark assertions fail
- `TaskCompleted` blocks if no ship was logged
- `Stop` blocks if `.state/handoff.md` was not updated
- `Stop` blocks if `mirror/runtime/baton.json` has no title

## Why this benchmark
It is small, touches state, requires output proof, exercises the full governance chain, and exposes drift quickly. Tests all 16 v2 additions.
