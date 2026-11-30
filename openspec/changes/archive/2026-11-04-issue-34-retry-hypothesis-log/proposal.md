# Proposal

## Why

`protocol/TEST_STRATEGY.md` already has diagnosed after two attempts without progress, and `apply-issue` already classifies flaws, but everything is prose without registration or verification: in milestone 31 the same focal test ran five times without new evidence and Apply declared contract contradiction reading `showInStore` of the group as if it were field (issue [#34](https://github.com/rocker-code/my-ai-skills/issues/34)). There is a short and verifiable record missing that makes the limit of attempts and the diagnosis of block observable by executioners and reviewers.

## What Changes

- Set a **trial record** (attempt log) short, embedded in the existing handoff (validation section of PR/handoff from Apply), with target/failure, obligation, signature, classification, hypothesis, change between attempts, result and new evidence — without new document, step or approval.
- Place the optional block after #31 obligation lines in the Validation section; use the same ID matrix obligation and `evidence:<evidence_id>` for executions registered by `workflow-evidence` (if not URL GitHub or SHA), without reading schema/manifest or doubling reasoning in `extensions`. Rejecting absolute/temporary paths or `path#Lnn` as execution evidence; relative paths with line only serve to cite code/definitions.
- Group failures by **signature + obligation**, so that rename command or change incidental filter does not restart the countdown.
- Require **diagnosis recorded** after two equivalent attempts without progress, before another attempt: phase/scope/lifecycle/effective consumers, runtime test when relevant, simpler alternative compatible with the contract and different hypothesis.
- Require any new attempt to declare new hypothesis or, if repeated the hypothesis, summarize the observation that has changed since the previous one and cite new evidence of this change. A new ID with equal normalized signature and effect is not enough; a real different observed effect, even in the same failure class, is not rejected in block.
- Require, to claim **contract contradiction**, citation of the exact definition, field and scope, separation observation × inference and confirmation of reading; cite an ancestral element (group) in place of the field is rejected.
- Activate **openSpec**replanning only with proven divergence (accepted allegation) by the existing review gate.
- Ensure that the third attempt of the uninterrupted episode, whatever the desired result, only occurs after the diagnosis of both failures; the limit triggers investigation and **never becomes approval**. Episode **active** with pending failure or valid block (structurally correct classification, but unapproved obligation) blocks `prepare-pr` in `--final` with non-approval status/exit.
- Fix the life cycle of attempts in the same obligation: different signature marks the previous failed episode as **historical/progressed, never approved**; only the active episode can satisfy the final gate. Return to the previous signature begins new episode and new sequence of failures, maintaining the history. Unresolved environment failure keeps the focus even with intermediate attempts; only later success in obligation or diagnosis of reclassification with new proof of runtime releases application editing.
- Require that blocking report differentiates **technical impedement**, **lack of capacity** and **business decision**, mapping to the existing states of the orchestrator (`BLOCKED`, `RESOURCE_QUEUED`, `NEEDS_INPUT`) and the waiting ratios of #32 (`environment`/`dependency`/`external`, `runtime_capacity`, `owner_input`).
- Add a deterministic helper (`scripts/attempt-log` + `scripts/attempt_log.py`, Python stdlib) that validates the block without producing bytecode, with tests `unittest` and simulation fixtures T1–T4; distribute it via `scripts/sync-plugin` and existing installation instructions.
- Refresh `TEST_STRATEGY.md` (single source of format), `apply-issue`, `prepare-pr`, `milestone-orchestrator`, `AI_WORKFLOW.md`, PR and READMEs (pt-BR/en in parity).

## Capabilities

### Modified Capabilities

- `retry-diagnosis`: reviews the record life cycle and the environment focus already synchronized by the initial implementation of #34. The original change, archived after Apply, was **reactivated in the same logical path** for correction of PR #41; no duplicate change was created. Re-file and synchronize live spec only after correction, testing and strict validation. The current live version continues to describe the behavior implemented in the old HEAD until that gate.

## Impact

- Correction now: `scripts/attempt_log.py`, `tests/test_attempt_log.py` (fixtures if useful), `protocol/TEST_STRATEGY.md` (section "Implement and diagnosis"), copies generated in `skills/*/references/` and `plugins/my-ai-skills/` via `scripts/sync-plugin`. Check `skills/apply-issue/SKILL.md` and `skills/prepare-pr/SKILL.md` by incompatible language; change only if necessary.
- The initial implementation has already delivered CLI, template, READMEs and distribution; the correction does not create helper/schema/dependence nor alters authorization or sensitive data. Serialized dependencies #35 → #31 → #32 → #33 have already been merged into the base `07c080e`; see design.md D1/D8.

## PR #41 post-auditory correction

The two independent audits of HEAD `86bcc5669b670cb3f29545b3008236df865072a3` identified: The failure → B different progress → B passes still blocks the final gate by A pending; The reappearing inherits obsolete sequence; the environment guard only looks at the immediately previous attempt, blocking after success or being bypassed by intermediate attempt. AC1/AC5 and T1/T4 support the correction without decision of new product: **progress is not approval of the old failure**, and current failure genuinely pending does not pass. The verifier continues structural and reviewer verifies the truth of the evidence. The correction changes `scripts/attempt_log.py`, tests/fixtures and the description in single source `protocol/TEST_STRATEGY.md` (copies generated via `scripts/sync-plugin`); no new format, helper, step or manifest.
