# Frontier Runtime Blueprint

## Objective
Turn Claude Code from an instruction-following assistant into a governed runtime.

## Core split
- **canon**: slow-moving identity and policy
- **runtime**: current task and operating mode
- **curated**: proposed structured memory not yet canonical
- **graph**: queryable nodes and edges

## Completion lattice
Use multiple gates:
- `UserPromptSubmit` to normalize and reject weak prompts
- `SessionStart` to inject current state
- `TaskCompleted` to block premature completion
- `Stop` to enforce final handoff and state persistence
- `PreCompact` and `PostCompact` to preserve continuity during compaction

## Agent split
- `planner`: plans and decomposes only
- `implementer`: edits and runs bounded commands
- `verifier`: tests, diffs, validates acceptance
- `archivist`: writes handoff and updates state
- `curator`: extracts entities, claims, decisions
- `canonizer`: promotes curated facts to canon after review
- `retriever`: resolves targeted memory requests

## Memory pipeline
1. raw inbox
2. extraction
3. curated structured memory
4. conflict / quarantine check
5. canonization
6. graph edge updates
7. retrieval surfaces

## Provenance schema
Every structured object should include:
- `id`
- `source_path`
- `timestamp`
- `processor`
- `confidence`
- `hash`
- `supersedes`
- `status`

## Drift signals
- repeated edits to same file
- repeated failed command
- no progress across N cycles
- contradiction between task scope and changed files
- verifier reject count increasing

## Kill switch
Drop to:
- plan mode only
- deny write and deploy tools
- preserve read and logging
- persist current state snapshot
