# Bootstrap order

## Phase 1 — Foundation
- fill out canon (identity, voice, principles, policies, facts)
- compile boot
- test ingress + session start + task completed + stop guard

## Phase 2 — Agent split + memory
- split planner / implementer / verifier / archivist
- wire graph builder
- add curator + canonizer pass
- add replay benchmark
- enable scar system + ship log

## Phase 3 — Governance (INCLUDED in v2)
- drift detector (implemented)
- shadow mode (dry-run agent)
- budget gate (tool call + failure limits)
- publish gate (check before publish)
- consent ledger (audit trail for approvals)
- context glyph (survives compaction)
- baton system (warm starts between sessions)
- self-critique + calibration
- temporal decay on curated memory
- conflict scanner + quarantine
- canon merge (multi-repo inheritance)
- snapshot + rollback protocol
- replay traces (full agent decision capture)
- facts file (verified ground truth)

## Phase 4 — Future
- anti-loop detector (auto-detect circular tool call patterns)
- secret broker (credential management without file exposure)
- deploy gate (separate from write gate)
- kill switch (drop to lockdown mode)
- cross-agent bus (state sync between concurrent agents)
- embedding pipeline (local vector store for graph retrieval)
- feedback loops (user corrections flow back to canon)

## Canon precedence
1. `.state/task.json`
2. `mirror/runtime/ACTIVE_CONTEXT.json`
3. `mirror/canon/POLICIES.md`
4. `mirror/canon/PRINCIPLES.md`
5. `mirror/canon/FACTS.md`
6. other canon files
7. curated memory
8. raw intake
