# Active Mirror Frontier Runtime v2

A complete governance scaffold for turning Claude Code into a governed execution runtime.

Built from 10 months of daily production use. Every feature exists because something broke without it.

## What this gives you

1. **Canon**: stable identity, voice, principles, policies, facts, projects
2. **Runtime**: active task, mode, budget, baton, scars, ships, consent ledger
3. **Hooks**: prompt gate, state injection, completion guard, stop guard, compaction survival
4. **Agents**: planner, implementer, verifier, archivist, curator, canonizer, retriever, shadow
5. **MirrorGraph**: nodes, edges, provenance, confidence, conflict detection, decay
6. **Continuity**: baton system, session log, context glyph, warm starts
7. **Safety**: drift detector, budget gate, publish gate, rollback, shadow mode
8. **Learning**: scar system, self-critique, calibration scores
9. **Benchmarks**: golden task + replay protocol with full trace capture

## Package map

```text
active_mirror_frontier_runtime_v2/
├── README.md
├── install.sh
├── BOOTSTRAP.md
├── docs/
│   ├── FRONTIER_RUNTIME_BLUEPRINT.md
│   ├── BIOS_GUIDE.md
│   └── MIRRORGRAPH_SCHEMA.md
├── benchmark/
│   ├── golden_task.md
│   ├── replay_protocol.md
│   └── traces/
├── mirror/
│   ├── canon/
│   │   ├── SELF_CANON.md
│   │   ├── VOICE.md
│   │   ├── PRINCIPLES.md
│   │   ├── POLICIES.md
│   │   ├── FACTS.md              ← NEW: verified ground truth
│   │   ├── PROJECT_INDEX.md
│   │   └── PAUL_*_BIO.md
│   ├── runtime/
│   │   ├── ACTIVE_TASK.json
│   │   ├── ACTIVE_MODE.json      ← NEW: SHADOW + LOCKDOWN modes
│   │   ├── ACTIVE_CONTEXT.json
│   │   ├── APPROVAL_STATE.json
│   │   ├── OPEN_LOOPS.json
│   │   ├── BOOT_COMPILED.md
│   │   ├── SELF_CARD.json
│   │   ├── BUDGET.json            ← NEW: tool call + failure limits
│   │   ├── baton.json             ← NEW: inter-session continuity
│   │   ├── SCARS.jsonl            ← NEW: learned mistakes
│   │   ├── SHIPLOG.jsonl          ← NEW: delivery proof
│   │   ├── self_critique.jsonl    ← NEW: quality tracking
│   │   ├── consent_ledger.jsonl   ← NEW: approval audit trail
│   │   ├── session_log.jsonl      ← NEW: cross-session history
│   │   └── GLYPH.txt             ← NEW: compression-resistant state
│   ├── inbox/raw/
│   ├── curated/
│   │   ├── claims/
│   │   ├── decisions/
│   │   ├── entities/
│   │   ├── summaries/
│   │   └── quarantine/            ← NEW: conflict holding area
│   └── graph/
├── tools/
│   ├── boot_compiler.py           ← UPDATED: includes scars, facts, baton
│   ├── graph_builder.py
│   ├── canonize.py
│   ├── scar_append.py             ← NEW
│   ├── ship_register.py           ← NEW
│   ├── context_glyph.py           ← NEW
│   ├── calibrate.py               ← NEW
│   ├── consent_log.py             ← NEW
│   ├── decay.py                   ← NEW
│   ├── drift_detector.py          ← NEW
│   ├── conflict_scanner.py        ← NEW
│   ├── canon_merge.py             ← NEW
│   ├── snapshot.py                ← NEW
│   ├── rollback.py                ← NEW
│   └── publish_gate.sh            ← NEW
└── repo_template/
    ├── CLAUDE.md
    ├── .claude/
    │   ├── settings.json          ← UPDATED: all hooks wired
    │   ├── agents/
    │   │   ├── planner.md
    │   │   ├── implementer.md
    │   │   ├── verifier.md
    │   │   ├── archivist.md       ← UPDATED: baton + scars + ships + critique
    │   │   ├── curator.md
    │   │   ├── canonizer.md       ← UPDATED: conflict + decay checks
    │   │   ├── retriever.md
    │   │   └── shadow.md          ← NEW: dry-run simulation agent
    │   └── scripts/
    │       ├── common.py
    │       ├── user_prompt_submit.py  ← UPDATED: budget + scar injection
    │       ├── session_start.py       ← UPDATED: baton + scars + glyph + calibration
    │       ├── task_completed.py      ← UPDATED: drift + ship check
    │       ├── stop_guard.py          ← UPDATED: baton + session log + glyph
    │       ├── precompact.py          ← UPDATED: glyph + scars preservation
    │       ├── postcompact.py         ← UPDATED: glyph + scars + baton restoration
    │       ├── instructions_loaded.py
    │       ├── statusline.sh
    │       └── README.md
    └── .state/
```

## Install

```bash
cd active_mirror_frontier_runtime_v2
bash install.sh /path/to/your/repo
```

Preserves existing files. Safe to re-run.

## Quick start

1. Edit `mirror/canon/*.md` (identity, voice, principles, facts)
2. Update `mirror/runtime/*.json` (task, mode, approvals)
3. Compile: `python3 tools/boot_compiler.py`
4. Review: `mirror/runtime/BOOT_COMPILED.md`
5. Start Claude Code in the target repo
6. Run the golden benchmark: `benchmark/golden_task.md`

## Design rules

- Do not ask Claude to remember the whole system. Give it compiled, visible, versioned state.
- Canon changes slowly. Runtime changes constantly. Never blur them.
- Every mistake is a scar. Every delivery is a ship. Both are logged.
- Sessions end with a baton. Cold starts are system failure.
- Facts from files, not from memory. Numbers from FACTS.md.
- Shadow before you commit. Test the plan before executing it.
- Budget your tools. Runaway sessions waste human attention.

## Tools reference

| Tool | Purpose |
|------|---------|
| `boot_compiler.py` | Compile canon + runtime into single context |
| `graph_builder.py` | Build MirrorGraph nodes from curated memory |
| `canonize.py` | Review and promote curated → canon |
| `scar_append.py` | Record a learned mistake |
| `ship_register.py` | Log a shipped feature with proof |
| `context_glyph.py` | Generate compression-resistant state string |
| `calibrate.py` | Log self-critique and compute quality trend |
| `consent_log.py` | Log and query human approval decisions |
| `decay.py` | Reduce confidence of old curated memory |
| `drift_detector.py` | Detect agent drift: loops, stalls, scope creep |
| `conflict_scanner.py` | Find contradictions in curated memory |
| `canon_merge.py` | Merge base canon with project overlay |
| `snapshot.py` | Snapshot runtime state before structural changes |
| `rollback.py` | Restore from a previous snapshot |
| `publish_gate.sh` | Gate check before any publish action |
