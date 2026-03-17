#!/usr/bin/env bash
set -euo pipefail

MODE="?"
TASK="unset"
VERIFY="?"
BUDGET="?"
SCARS="0"
SHIPS="0"

if [[ -f .state/task.json ]]; then
  MODE="$(python3 -c "import json; d=json.loads(open('.state/task.json').read()); print(d.get('mode','?'))" 2>/dev/null || echo "?")"
  TASK="$(python3 -c "import json; d=json.loads(open('.state/task.json').read()); print(d.get('task_id','unset'))" 2>/dev/null || echo "unset")"
fi

if [[ -f .state/checklist.json ]]; then
  VERIFY="$(python3 -c "import json; d=json.loads(open('.state/checklist.json').read()); items={x.get('id'):x.get('done') for x in d.get('items',[])}; print('ok' if items.get('verify') else 'pending')" 2>/dev/null || echo "?")"
fi

if [[ -f mirror/runtime/BUDGET.json ]]; then
  BUDGET="$(python3 -c "import json; d=json.loads(open('mirror/runtime/BUDGET.json').read()); c=d.get('session_counters',{}); print(f\"{c.get('tool_calls',0)}/{d.get('max_tool_calls_per_task','?')}\")" 2>/dev/null || echo "?")"
fi

if [[ -f mirror/runtime/SCARS.jsonl ]]; then
  SCARS="$(grep -c '.' mirror/runtime/SCARS.jsonl 2>/dev/null || echo 0)"
fi

if [[ -f mirror/runtime/SHIPLOG.jsonl ]]; then
  SHIPS="$(grep -c '.' mirror/runtime/SHIPLOG.jsonl 2>/dev/null || echo 0)"
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo no-git)"
echo "$MODE | $TASK | $BRANCH | v:$VERIFY | t:$BUDGET | sc:$SCARS | sh:$SHIPS"
