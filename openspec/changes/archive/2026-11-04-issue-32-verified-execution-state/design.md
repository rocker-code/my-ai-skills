# Design

## Context

Base: `main` @ `5825a9c`. Auditoria: https://github.com/rocker-code/my-ai-skills/issues/32#issuecomment-6621679619.

- `scripts/workflow-event` records/updates a hidden comment by issue/run (`schema_version: 1`), with `at = iso_time()` of the writer in every event; `--evidence` accepts only URL GitHub/SHA; fixed waiting grounds in `REASONS`.
- `scripts/workflow_metrics.py::summarize_run` orders events by `at`, pairs start/end by `(stage, worker)` and closes open intervals in `as_of`; today a late `stage-end` extends to the end even an interval whose runtime ended before. Ignores unknown event types; `parse_run_comment` accepts only `schema_version == 1`.
- `scripts/workflow-report` consome `summarize_run` e gera Markdown/JSON/CSV; `skills/milestone-progress` usa o JSON.
- `skills/milestone-orchestrator/SKILL.md` defines the orchestrator as a unique writer; workers return timestamps, but CLI does not accept them.
- `scripts/sync-plugin` already distributes the three scripts and package `protocol/AI_WORKFLOW.md`; no need to change (no new helper).
- Melted prerequisites before the Apply (order #35 → #31 → #32): #35 adds `sys.dont_write_bytecode = True` to the helpers; #31 defines the allowlist of `--evidence` (URL GitHub, SHA or `^evidence:ev-[0-9]{8}T[0-9]{6}Z-[0-9a-f]{8}$`), the command `workflow-evidence` (`record`/`verify`) and the test `test_event_accepts_evidence_reference_and_rejects_path`, leaving `workflow_metrics.py` unchanged.
- `ci_api`/`ci_run` designate a generic source/execution **when there is**; there is no `.github/` or CI gate hosted configured on this basis. This proposal does not create one.

## Goals / Non-Goals

**Goals:**
- Represent execution observations with source, time and correlation, and derive from them an honest verified state.
- Keep the record unique by issue/run, additive in `schema_version: 1`.
- Expose a short progress summary in the existing report.

**Non-Goals:**
- See runtime actively from scripts (each executable has different APIs; the executable observes and records).
- M2T Adapter (CONTRACT_BLOCKED in M2T #12), mobile notification, evidence record/test transport (#31), checkout reserve (#35).
- Change CSV of the report or `scripts/workflow-status`.

## Decisions

### D1 — Additive extension on `schema_version: 1`
New type of event `state_observed`, existing `stage_started` for asynchronous dispatch, and optional fields (`dispatch`, `execution`, `observed_at`, `recorded_at`, `next`, `last_seen_at`. `summarize_run` currently ignores unknown types and extra fields, so old distributed copies continue reading new records (with old metrics).Rejected alternative: `schema_version: 2` — `parse_run_comment` would reject the records and copies already installed in other repositories would stop reading the history.

### D2 — New `workflow-event` subcommands
- `dispatch --stage S --worker-id W [--execution-kind K --execution-id ID] [--observed-at T]`: records `type: stage_started`, `dispatch: "async"` and `execution`. Reuse `stage_started` maintains readability by old readers; the end remains `stage-end` of the same `(stage, worker)` and, for typed opening, of the same execution. Standard worker `orchestrator` is refused to `dispatch` (dispatch is always for another worker).
- `observe --stage S --state running|completed|failed|interrupted|unknown --source SRC [--worker-id W] [--execution-kind K --execution-id ID] [--exit-code N] [--report present|absent|unknown] [--log-ref REF] [--evidence REF] [--observed-at T] [--next TEXT]`: record `type: state_observed`. `--evidence` reuses the existing argument with the #31 allowlist, without magnification.
- `stage-end`, `wait-end`, `wait-start` and `stage-start` accept optionally `--observed-at`, `--source`, `--execution-*` and `--next`.
- For interval started with `execution {kind, id}`, `stage-end` must repeat both fields; a non-execution end can only close start without execution. Reuse the same `(stage, worker)` in new order/opening requires distinct execution identifier for each typed run execution. CLI refusal `stage-end` of divergent execution instead of closing another execution; unexecised legacy calls remain paired by `(stage, worker)`.
- Sources: confirmatory `runtime_event`, `runtime_query`, `ci_api`, `process_exit`, `test_report`; insufficient `agent_prose`, `container_state`. The record keeps `confirming: true|false` calculated in the writer (the reader recalculates from the source not to trust in editable field).
- Types of execution: `worker`, `process`, `job`, `test_run`, `ci_run`. Identifier with `SAFE_ID` existing.
- `REASONS` += `tests`, `environment`.
- `--next`: up to 160 characters, a line, no control characters. Rejected alternative: derive the next step automatically — it is only possible for a few states and hide the orchestrator's intention.

### D3 — Effective hours vs. recording hours
With `--observed-at`, the event receives `at = observed_at` (effective time used by the metrics) and `recorded_at = agora`. Without it, `at = recorded_at = agora` (current behavior). Validation: format ISO-8601 with `Z`/offset, `observed_at <= agora + 120 s`, `observed_at >= created_at` of the run; observations and end of stage linked to an dispatch/opening cannot precede the corresponding beginning. The existing ordering by `at` then maintains causality dispatch → termination.

### D4 — State verified on `workflow_metrics.py`
New function (e.g. `verified_state(record, as_of)`) called by `summarize_run`, which adds fields without changing existing ones when there are no observations:
- Each `stage_started`/`dispatch` creates an **incarnation** of interval identified by the opening event itself (stable position in the record); stores the typed execution when there is. A `stage-end` with execution closes only the incarnation with the same `(stage, worker, kind, id)`; without execution, closes only opening without execution. For legacy records entirely without execution, preserve the existing pairing FIFO.
- A confirmatory `state_observed` changes only the instance for the same stage and worker **and the same execution**. If the opening has a typed execution, require an exact match for `kind` and `id`. A missing ID is not a wildcard. An opening without an execution matches only observations without an execution. Distinguish instances without IDs by effective `observed_at`/`at` within the interval from opening to closure, never after the next opening of the same pair. Do not assign an observation if intervals overlap or matching is ambiguous. A typed ID is unique per `(stage, worker)` in the run, even after closure. A delayed callback for execution A can be recorded after B starts and still assigned to A if its effective time falls within A's window. A different ID, an out-of-window timestamp, or an ambiguous match remains an uncorrelated historical observation and does not change B's activity, `incomplete_evidence`, `last_confirmed`, or `verified_at`. The writer rejects a typed termination without a match and reuse of an ID, while retaining valid late observations from A.
- By open incarnation: confirmatory observation most recently correlated after the beginning. `running` → `working`; `completed|failed|interrupted|unknown` → `needs_reconciliation` with the observed state. The first confirmatory terminal observation of the incarnation definitely limits the work: `effective_work_end = min(stage_end_at se fechado, as_of se aberto, terminal_observed_at)`, always not prior to the opening; a later observation `running` does not reactivate the same incarnation without new beginning. For closed interval, `stage_end_at` remains the administrative closing time for `elapsed_seconds` (wall time), but `recorded_work_seconds` and overlay of waits use only `[start, effective_work_end]`: callback to 10:30 and `stage-end` to 10:40 . . . . 30 minutes of work since 10:00, not 40; the wall time can be 40. For open interval without terminal, end of work is `as_of`. No confirmatory observation but with insufficient signal → `unconfirmed` (measured to the end of the interval, labeled). No correlated observation → `unobserved` (exact metrics).
- Status of issue (`activity_state`): open wait → `waiting:<reason>`; otherwise pending reconciliation → `unknown`/`interrupted`/`needs_reconciliation`; otherwise `working`/`unconfirmed`/`unobserved`; finished run → `completed`/`failed`.
- `incomplete_evidence`: executions `test_run` without confirmatory observation terminal, or terminal with `report` `absent|unknown`.
- `status_summary`: `current_stage`, `activity_state`, `last_confirmed` (`state`, `source`, `execution`, `log_ref`, `evidence`, `at`, `blocker` (expects open, pending reconciliation or `null`), `next_action` (last `next` pertinent), `verified_at` (largest `last_seen_at`/`at` confirmatory).For current step/worker, `last_confirmed`, `verified_at` and `next_action` observed derivatives consider only current incarnation; late callback of A is not presented as proof or next step of B. If there is no current interval, the history can still show the last confirmation with its identified execution.
- Test semantics: `last_confirmed`, `state` and `--report` are facts of observation of runtime, not verdict. The verdict of proof is `workflow-evidence verify` (#31). For `test_run`, the summary shows `evidence: evidence:<id>` when bound (via `--evidence`) or `evidence: "não verificada"`; neither `--report present` nor the mere link `evidence:` authorize the verified/approved label. `verified_at` means "state observed in", not "verified proof".
Choosing to cut the work from open and closed intervals in the terminal observation of the incarnation itself: avoid phantom activity and duration inflated by late closure, keeping the legacy intact because the rule only applies when there is correlated observation.

### D5 — Finalized registration and separation by issue
`workflow-event` refusal `stage-start`, `dispatch` and `wait-start` when the record already has `run_finished`; `observe`, `stage-end`, `wait-end` and `rework` remain allowed (late closing and reconciliation). This protects against recording the issue B in the record of A. Separation of metrics is already structural (a comment by issue); the T4 test proves it.

### D6 — Observation deduplication
If the latest `state_observed` of the same execution **in the same instance**, or the same `(stage, worker)` without an execution in the same unambiguous instance, repeats **all** facts (`state`, `source`, `exit_code`, `report`, `log_ref`, `evidence`, `next`), the writer updates only that observation’s `last_seen_at` and prints `"deduplicated": true`. Never deduplicate across instances or move the terminal `at` that ends the work interval when updating `last_seen_at`. New evidence or a changed result creates a new event and is never discarded by deduplication. This limits comment size (the GitHub limit is about 65 536 characters) and makes repeated polling harmless. The skill retains the rule to prefer callbacks.

### D7 — Log references
`--log-ref` accepted: (a) URL HTTPS analyzed as URL (exact host) `github.com`, without userinfo, port, Query or fragment, non empty path restricted to `[A-Za-z0-9._/-]`, excluding `@`, `//`, and any `..` segment; refuse percent escapes not to hide credentials or queries; (b) SHA 7–64 hex; (c) typed reference `^(?!(?:https?|file):)[a-z][a-z0-9-]{1,30}:(?!.*//)[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}$` — without `@`, `//`, space, `?`, `=`, `&`, `#`, and without the schemes `http`/`https`/`file`, so URLs only enter the GitHub branch. Use `fullmatch` and limit the length also in the branch URL. Required negative cases: `https://user:pass@example.com/x`, `http://evil.example/x`, `https://github.com/o/r?token=secret`, `https://github.com/o/r#fragment`, `https://github.com/user:pass@evil.example/x`, `runtime:a b`, `runtime:x?token=1`. The skill documents that references cannot contain credentials. Absolute local paths are not portable proof (transport is scope of #31).
`--evidence` is not changed: continues with the #31 (R4) allowlist. If Apply moves validators to `workflow_metrics.py`, the #31 pattern maintains the same semantics and `test_event_accepts_evidence_reference_and_rejects_path` continues to pass without change.

### D8 — Composition with #31 (R3)
- #32 owns `execution {kind, id}` in the events of the run record and MUST NOT extend or modify the manifest of #31 or its `correlation {run_id, issue_url, stage, worker_id}`.
- Run record link → evidence: `--evidence evidence:<evidence_id>` existing in `observe`/`stage-end`.
- Local execution registered by `workflow-evidence`: `--execution-kind test_run --execution-id <evidence_id>`; #31 emits `evidence_id` before running the command, allowing you to observe `running` before finishing. Hosted execution: `--execution-kind ci_run --execution-id <id do run de CI>` (= `hosted.run_id` of #31).
- Executions not recorded by `workflow-evidence` (worker, process, job) use runtime identifiers; `test_run` without `evidence:` linked appears as "not verified".
- Rigid dependence: #31 merge (allowlist `evidence:`, early emission of `evidence_id`, allowlist test) and, transitively, #35. New file tests to reduce conflict.

### D10 — Grounds for waiting and blocking (R7)
#32 owns the enum of motifs; #34 owns the blocking classification. Mapping documented in the orchestrator's skill: `technical` → `BLOCKED` / `environment` (sandbox/service) or `dependency`/`external`; `capacity` → `RESOURCE_QUEUED` / `runtime_capacity`; `business_decision` → `NEEDS_INPUT` / `owner_input`; `replan` accepted → `NEEDS_REPLAN`. `tests` is expected to run the local test in progress (no lock). No new orchestrator state.

### D11 — Shared Archives (R6/R9)
When editing `workflow-event`/`workflow-report`, keep the line `sys.dont_write_bytecode = True` of #35 before the import of `workflow_metrics`. In `skills/milestone-orchestrator/SKILL.md`, edit only "Workflow timing instrumentation" (#31 "Durable handoff", #34 "Exceptional states", #35 "Worktree lifecycle"). After rebase, run `scripts/sync-plugin`; never merge copies by hand.
Before Apply, comparing the merge/file version of `openspec/specs/workflow-metrics/spec.md` with this proposal: the allowlist rule and the retrocompatible reading of #31 are not reaffirmed in own requirements here; only the new observation consumes them. If the merge contract differs and requires an existing requirement change, stop to review the contract and add a delta MODIFIED with the full block of the requirement, instead of duplicating it; strictly revalidate.

### D9 — Documentation and distribution
Reconciliation rules/callback/scope in `skills/milestone-orchestrator/SKILL.md` (section "Workflow timing instrumentation") and `protocol/AI_WORKFLOW.md` (section "Workflow timing and Kaizen metrics"; `skills/milestone-progress/SKILL.md` goes on to read `status_summary`; README en/en parity; `scripts/sync-plugin` regenerates `plugins/my-ai-skills/` and copies in `skills/*/references/AI_WORKFLOW.md`.

## Requirement matrix → code → test

| Scenario / requirement | Criterion or risk | Code | Camada | Teste |
|---|---|---|---|---|
| Run correlation; unsafe id refused | Correlation run/issue/step/worker/execution | `workflow-event` (`observe`, `dispatch`) | CLI with `gh` false | new `test_observe_records_correlation_and_rejects_unsafe_id` |
| Observation linked to `evidence:ev-…` | R3 link run → evidence | `observe --evidence` (allowlist #31) + D4 | CLI + report | new `test_observation_links_evidence_reference` (accepts and shows in `last_confirmed`) |
| Source and time (callback, future/earlier) | Source/Time of observation | `workflow-event` validation D3 | CLI | new `test_observed_at_is_effective_time_and_validated` |
| Insufficient signals | Insufficient prose/container | `workflow_metrics` D4 | Unit (fixture) | new `test_weak_sources_do_not_confirm_activity` |
| T1 asynchronous dispatch | AC4 causality and metrics | `dispatch` + D4 | Fixture + CLI | new `test_async_dispatch_duration_until_worker_completion` |
| T2 procedure disappear without report | AC1 reconciliation | D4 cutting in observation | Fixture | new `test_unknown_observation_stops_work_and_requires_reconciliation` |
| Callback 10:30, `stage-end` 10:40 | Administrative closure does not inflate closed-range work | D4 effective end and intersection with waits | Unit (fixture) | new `test_delayed_stage_end_uses_terminal_observation_for_closed_work` (30 min work, 40 min wall) |
| Reuse of step/worker by A and B | Late Callback of A does not confirm or cut B | D2/D4/D6 identity/incarnation | CLI + fixture | new `test_reused_pair_stale_callback_isolated_by_execution` (A opens 10:00, closes 10:40; B opens 10:45; observed A callback 10:30 arrives 10:50; B follows without observation, summary and duration of intact B; ending with ID divergent refused) |
| Case closed before notice | AC1 | D4 | Fixture | same test (case `completed` without `stage_end`) |
| T3 user decision / CI / environment | AC3 | `REASONS`, D4 | Unit | new `test_wait_classification_owner_input_ci_environment` |
| No JUnit | AC2 | D4 `incomplete_evidence` | Fixture | new `test_missing_report_is_incomplete_evidence` |
| Report without `evidence:` | Proof not approved by observation | D4 proof semantics | Fixture + report | `test_report_shows_status_summary` states "not verified" and no approval label |
| T4 two issues | AC5 | D5 + `workflow-report` | CLI + report | new `test_two_issues_same_run_are_independent_and_finished_record_refuses_stage` |
| T5 callback without redundant polling | Deduplication and callback use | D6 | CLI | new `test_repeated_observation_is_deduplicated` |
| Simple summary | Summary required | D4 `status_summary` + `workflow-report` Markdown/JSON | Report | new `test_report_shows_status_summary` (includes case without observation) |
| Secure references | Secret/Credentials/http; `--evidence` not enlarged | D7 | CLI | new `test_log_ref_validation` (negative `https://user:pass@example.com/x`, `http://evil.example/x`, URL GitHub with query/fragment or userinfo, space, `?token=`; `--evidence runtime:task-7f3a` refused) + `test_event_accepts_evidence_reference_and_rejects_path` of #31 unchanged |
| Old log | AC6 legibilidade | D1/D4 | Unit | Existing tests in `tests/test_workflow_metrics.py` unchanged from `main` after #31, plus the new `test_legacy_record_unchanged_and_unobserved` |
| Reconciliation/continuity of the orchestrator | AC1/AC6 progress without step control | `skills/milestone-orchestrator/SKILL.md`, `protocol/AI_WORKFLOW.md` | Documentation | revision + `scripts/sync-plugin` without residual diff |

## Risks / Trade-offs

- [Comment grows beyond the GitHub limit] → observe only in transitions, deduplication D6; `gh` error is already reported and does not block workflow.
- [Single writer loses concurrent update] → existing single writer rule maintained; workers return observations to the orchestrator.
- [Informed schedule manipulated/wrong] → validation D3; `recorded_at` preserved for audit.
- [Par `(stage, worker)` reused / callback out of order] → typed execution identity and effective window by incarnation (D4); events without reliable correlation remain historical, never promote B; legacies without observations do not change.
- [File conflict with #31] → Rigid dependency of #31 merge, disjoint sections (D11), tests in new file; rebase at start of Apply.
- [Executor without supported callback/consultation] → register `unknown` with available source; state is never promoted by insufficient signal.

## Migration Plan

No migration: existing records remain valid. Rollback = reverse scripts; records with new events remain readable by the previous version (events ignored).

## Open Questions

No blockers. Final integration M2T awaits the M2T contract #12 (follow-up out of scope).
