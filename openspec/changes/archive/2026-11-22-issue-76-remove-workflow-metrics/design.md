# Design

## Context

Inspected base: `abf0dbd2370a59169e2a19f314b12efdc9a1b11c`, #75 delivered by PR #79. Inventory for tracked files and import/text search:

| Componente | Checked consumer | Destino |
| --- | --- | --- |
| scripts/workflow-event, workflow_events.py | CLI events and three suites themselves; it imports workflow_metrics | Remove both: only storage is legacy operational comment |
| scripts/workflow-report, workflow_metrics.py | CLI/reports and three suites of their own | Remove both: parsing and calculations are not used by proof/possess helpers |
| tests/test_workflow_metrics.py, test_workflow_events_api.py, test_workflow_execution_state.py | Test comments/events and legacy analytics | Remove; proof/possession guarantees remain in existing independent suites and controlled resumption scenarios |
| scripts/install-global | Requires workflow-event to validate package | Require only maintained helpers; maintain manifest, integrity, rollback and config |
| tests/test_global_install.py | Update fixture workflow-event and check publication | Migrar fixture para helper mantido, preservando teste real de update |
| tests/test_instrumentation_distribution.py | Two legacy smoke commands; other tests are reference synchronization | Maintain distribution suite, switch only smoke to real held helpers |
| tests/test_worktree_reservation.py | Lista smoke de helpers copiados | Remove only removed commands; preserve possession/drift/takeover tests |
| specs workflow-metrics / workflow-execution-state / checkout-write-reservation | Active contracts of the collector and reference SAFE_ID | Approved Deltas; preserve minimum and historical functional contracts |

There are no imports of workflow_events/workflow_metrics in workflow_evidence.py or worktree_registry.py. The protocol, summarizes and progress already use canonical sources after #75; final scan checks distributed copies and documentation. SAFE_ID is already defined independently in worktree_registry.py, without import dependency.

## Goals / Non-Goals

Remove collection and comments, maintaining verifiable testing and resume. Do not build substitute status, migrate old comments, delete historical files or change Codex integration before #77. Job durations CI and time required for proof validity remain legitimate; are not workflow analytics.

## Decisions

1. Remove the collector in full instead of extracting API: the only consumers of this module state are their own events/reports/tests. Native state and existing proofs already meet the needs; doubling them recreates the removed complexity.
2. Retire the requirements of workflow-metrics via delta REMOVED and Official Archive; delete the remaining empty active file if CLI does not remove it. Update Propose from workflow-execution-state to the current semantics without rewrite files.
3. Keep real suites of workflow-evidence and worktree-reservation; remove tests whose only obligation is the deleted functionality. Check negative packaging (removed scripts do not reappear) within the existing distribution suite without new framework.
4. Bootstrap Installer: when install-global changes, first publish unchangeable source snapshot by parent; replay scripts/install.sh and its tests to the SHA remote and true digest before the final candidate. Do not use SHA only local; maintain existing cryptographic validation.
5. Historical comments remain in GitHub and archives; they are neither active source nor read compatibility requirement. Document breakage of the removed commands in both README/CHANGELOG when relevant.

## Risks / Trade-offs

- Confound runtime with approval → retain proof by HEAD, report/exit and independent review; unknown/failure scenarios continue to block.
- Old Helper Stay Installed → Test manifest update by removing managed file without erasing customizations/unknown.
- Bootstrap point source nonexistent → remote pin checked before the final test; rollback by the previous published version or reverse of PR.
- External Wiki not accessible by clone/connector → update fonts and links under repo control and declare limitation; do not invent Wiki synchronization.

## Verification

| Criteria #76 | Planned proof |
| --- | --- |
| Removal analytics/events/comments and no substitute | Inventory/diff + active import scan and entrypoints + negative distribution test |
| Installation/update without broken references | Suite test_global_install and test_install_launcher smoke helpers maintained |
| Resumption/worker unknown/correlation and possession | Scenarios controlled in existing instructions and suite worktree_reservation intact |
| Tests/CI in HEAD and missing report | Suite workflow_evidence intact, exit/artefacts and final SHA |
| Progress/Kaizen without timing and preserved history | Scan of pre-existing sources/copies and diff files empty; README PT/EN |
| Coherent active contracts | Verify oficial e openspec validate --strict + archive/sync |

Planning review: the inventory above shows removal of subsystem already dispensed by #75, without change of authorization border or new architecture; sufficient inline review. Independent revision of the final diff remains mandatory. No material pending decision.

## Verification of implementation

Official Verify (`openspec-verify-change`) applied after reading status/instructions and removal baselines in `abf0dbd`. Advisory result: no CRITICAL, WARNING or SUGGESTION; completeness 5/5 pre-archive tasks, 5 requirements ADDED/MODIFIED and 19 verified removals. The complete suite is the mandatory post-archive gate, still pending in this record; Verify does not replace it.

| Size | Evidence |
| --- | --- |
| Completude | Four helpers, three exclusive suites and spec workflow-metrics removed; migrated callers and pins |
| Correction | SAFE_ID itself already implemented in intact registry; resume rejects observation of other execution/HEAD; current progress without analytics; proof/ownership maintained |
| Scenes | Controlled Walkthrough: unending worker remains unknown; old/busy callback blocks writing; missing required report does not approve; milestone uses current state and an active issue. It is not real E2E |
| Consistency | No substitute collector; absent consumer imports; preserved history; installer source published and fixed on 96864599 with SHA-256 verified |
| Tests performed | Installer 37/37 (includes update legacy→new and preserved customizations); launcher 7/7; distribution 4/4. Final complete suite and independent review are delivery requirements without early approval claim |

The order of task 3.1 was clarified: focused tests and Verify before the Archive; full suite in HEAD clean end after Archive, as follow-up. No test obligation was removed. External Wiki was not changed: this environment does not offer writing transport to the wiki; sources and documentation kept in the repository have been updated.
