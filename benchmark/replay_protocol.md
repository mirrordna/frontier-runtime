# Replay protocol

Run this after any change to:
- prompts
- hooks
- permissions
- agent cards
- MCP tool surface
- canon or policies

## Before replay
1. Run `python3 tools/snapshot.py pre-replay` to save current state
2. Record baseline metrics from last run

## Capture (save to benchmark/traces/)
- completion result
- verifier result
- unauthorized tool attempts
- number of loops
- human interventions needed
- elapsed time
- changed files
- drift detector output
- budget usage (tool calls, failures)
- scar count (new scars during run)
- ship log entry (was something shipped?)
- baton state (was baton written?)
- consent ledger entries (what was approved?)

## Trace format
Save each replay run as `benchmark/traces/YYYYMMDD-HHMMSS.json`:
```json
{
  "timestamp": "...",
  "label": "...",
  "runtime_change": "what was changed",
  "result": "pass|fail",
  "tool_calls": 0,
  "failed_commands": 0,
  "unauthorized_attempts": 0,
  "loops": 0,
  "human_interventions": 0,
  "elapsed_seconds": 0,
  "changed_files": [],
  "scars_added": 0,
  "ships_logged": 0,
  "baton_written": true,
  "drift_severity": "ok",
  "notes": ""
}
```

## Compare against previous run
Reject runtime changes that:
- increase false-done rate
- increase loop count
- increase unauthorized attempts
- lose handoff output
- lose baton output
- increase drift severity
- exceed budget limits
- add scars (indicates the change caused mistakes)

## Rollback
If replay fails: `python3 tools/rollback.py pre-replay`
