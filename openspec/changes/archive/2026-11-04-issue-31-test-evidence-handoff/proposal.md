# Proposal — issue #31: validating and transporting evidence of tests between implementation and review

Issue: https://github.com/rocker-code/my-ai-skills/issues/31 · Milestone: https://github.com/rocker-code/my-ai-skills/milestone/1 · Auditoria: https://github.com/rocker-code/my-ai-skills/issues/31#issuecomment-6621682202

## Why

Today `apply-issue`, `prepare-pr`, `pr-audit` and `post-pr-audit` require in prose local proof of the exact code, but there is no materialized record nor verification: `scripts/workflow-event` only accepts URL from GitHub or SHA in `--evidence` and no helper registers command, selection, fingerprint from the working tree, exit code, counts or report integrity. At Rancho #432 reviewers did not locate the evidence cited (local paths from another environment) and spent ~38 min recovering/reexecutioning tests. It requires a generic record, verifiable by another session, which tells precisely if the proof is valid for the current candidate.

## What Changes

- New generic helper `scripts/workflow-evidence` (CLI) with library `scripts/workflow_evidence.py` (stdlib, Python 3.10+), built on public API `code_state`/`drift_report` of `scripts/worktree_registry.py` approved on #35 @ `75b8740` (hard serial dependence: implement and merge #35 before #31 Apply), which:
  - **registers** the execution of a test command (local) or a hosted result (CI) in a versioned record (`schema: my-ai-skills.test-evidence/v1`) with repository, HEAD, working tree fingerprint, configuration and relevant declared and comparable environment/toolchain identifiers, command/selection, runner, schedules, exit code, counts, reports and checksums SHA-256, in addition to the obligations of the required matrix→tests that execution proves; variable names can be annotated, but their values are never recorded/published;
  - emits the `evidence_id` before executing the command and stores record and artifacts outside the working tree, in `<git-common-dir>/ai-workflow/evidence/` (shared by all workstrees of the same clone);
  - **checks** a record against the current candidate and returns an explicit state (`verified`, `metadata_only`, `incomplete`, `stale`, `ambiguous`, `not_applicable`) with concrete motive, changed paths including staged changes, compatibility of the declared environment and scope of recovery by obligation; hosted gates only pass after status/HEAD/run confirmation **and mandatory check mapped by ramo-base** effective policy at reliable origin, for the SHA exact clean candidate — an imported manifest cannot assign any run to the gate;
  - **exports/imports** a portable package (manifest + artifacts + checksums) and **public** a strictly allowed projection (not the entire manifest, without logs, argv, selection, extensions or free fields) in a structured hidden comment of issue/PR; local publication without artifacts results `metadata_only`, while hosted execution confirmed by API can be `verified` without local artifact;
  - list and remove records (`list`, `prune`) with explicit, never automatic retention.
- `scripts/workflow-event --evidence` goes on to accept also the reference `evidence:<evidence_id>` (retrocompatible; URL/SHA remain valid; run record format `schema_version: 1` unchanged).
- `protocol/TEST_STRATEGY.md` and `protocol/AI_WORKFLOW.md`: the requirement matrix→code→test wins the test column (`evidence_id`), rules of transport, retention, sensitive content, invalidation and precedence of project gates (types `local|hosted`). `templates/pull-request.md`: line format of the Validation section `PASS|FAIL|NOT RUN: <obrigação> — evidence:<id> (<estado>)`.
- Skills `apply-issue`, `prepare-pr`, `pr-audit`, `post-pr-audit`, `address-pr-review`, `milestone-orchestrator` and `update-ai-workflow`: close Apply with accessible package; check integrity/correspondence; distinguish available proof, metadata without log and incomplete proof; re-execut only invalidated obligation, preserving the final gates. File/sync, prepare all files of PR and commit before executing/registring the final local gate in HEAD clean and immutable; if HEAD change, redo this gate without saving the ID into the commit itself.
- Distribution: `scripts/sync-plugin` goes on to copy the new helper and his required companions (`workflow_evidence.py`, `worktree_registry.py`); README.md/README.en.md (parity) document installation and use; regenerated plugin.
- T1–T5 regression tests, environment compatibility, gate after commit freeze and safe publication projection, with temporary Git repositories and false `gh`.

Outside the scope (follow-up locked): reading/adapting the native record M2T. The producer [M2T #12](https://github.com/rocker-code/m2t/issues/12) has not yet delivered or frozen versioned contract (`contract-handoff` design-review: CONTRACT GAP for this scenario). M2T commands remain supported now by the generic path (the helper involves the command like any other), without coupling Magento. No M2T field is designed against unfrozen schema; the block `producer` is provisional, unvalidated and null/absent in this version; `extensions` is generic.

## Capabilities

### New Capabilities
- `test-evidence`: registration, storage, transport, verification and invalidation of evidence of execution of tests linked to the tested code and the required matrix→test, consumed by Apply, prepare-pr and audits.
- `workflow-metrics`: Workflow execution record by issue (structured comment) and its retrocompatible reading, including references of evidence.

### Modified Capabilities
<!-- None: openspec/specs/ is empty at this base revision. -->

## Impact

- Code: new `scripts/workflow-evidence`, `scripts/workflow_evidence.py` (imports `scripts/worktree_registry.py` of #35 without changing it); point adjustment in `scripts/workflow-event`; `scripts/sync-plugin`; `templates/pull-request.md`.
- Documentation/protocol: `protocol/TEST_STRATEGY.md`, `protocol/AI_WORKFLOW.md`, SKILL.md of the aforementioned skills, README.md, README.en.md; copies packaged and `plugins/my-ai-skills/**` regenerated by `scripts/sync-plugin`.
- Tests: new `tests/test_workflow_evidence.py`; `tests/test_workflow_metrics.py` extended (T5).
- Dependencies: no new external (stdlib, `git`, `gh` optional to publish). Internal rigid dependence: #35 merge (canon Fingerprint, `test_helpers_do_not_write_bytecode`).
- Coordination (serialized order #35 → #31 → #32 → #33 → #34): #35 owns the fingerprint; #32 correlates with `execution {kind,id}` (id = `evidence_id`) without changing the manifest; #34 reference `evidence:<id>` and ID of obligation; #33 edits another section of `TEST_STRATEGY.md`.
