# AI Development Workflow

## Sources and engineering principles

GitHub owns backlog, approved decisions and delivery; OpenSpec is the behavioral contract; code is implementation reality; executed tests and CI are verification evidence. Reuse existing artifacts and repository conventions. The latest explicit approved decision supersedes conflicting older discussion.

- **Write good code:** inspect callers and established architecture before adding layers. Prefer straightforward maintainable code, native APIs and reuse over speculative abstraction.
- **Verify effectively:** use native OpenSpec Verify when supported, deterministic static checks, focused tests, required suites/CI and genuinely independent risk-proportionate review. Advisory Verify never substitutes for executed tests or required human reviews.
- **Identify meaningful improvements:** record independently valuable, actionable, untracked evolutions for separate authoring under [INCREMENTAL_DELIVERY.md](INCREMENTAL_DELIVERY.md). Cosmetic, speculative or duplicate suggestions create no issue or milestone.

Before adding any skill, wrapper, protocol, persistent record or stage, demonstrate a gap in native OpenSpec, agent capabilities, project tools and conventions. Do not create another framework or mandatory quality gate.

## Planning handoff

Send the planning worker the repository/issue, checkout and branch, base or existing proposal pin, phase, authorization, and relevant evidence or test selection. The worker verifies its native identity and checkout, reserves ownership before writing, and reviews the live scope, decisions, contracts, tests and applicable designs. Prefer an evidence-backed proposal over routine approval. Independent planning review applies to material boundary changes where supported.

Before handing off, use `openspec status --change <name> --json` to confirm every artifact required by the selected schema is `done`, including design where required, and run strict validation. Review the exact clean proposal commit and record the status, validation, and acceptance → implementation → proving test traceability in the existing handoff, with the proposal pin in the reservation. Checkpoint and release for waiting. The supervisor waits for native termination and reconfirms the clean checkout, reviewed pin, artifact completion, and strict validation. Return an incomplete, stale, or unverified proposal to planning before Apply.

## Apply handoff

The fresh delivery worker verifies its native identity, the ownership transfer, delivered dependency commits, and the exact clean proposal pin from the supervisor, including schema completion and strict validation/review, before writing. Return a stale or incomplete pin to the supervisor. Apply works from the pinned artifacts, agreed scope, and native task state. Leave Propose, missing planning artifacts, and changes to the proposal pin to planning. Checkpoint the delivery work. A resumed delivery starts from its verified current HEAD and valid obligations.

## Delivery checks

Enable official `openspec-verify-change` when supported by the installed profile/runtime and invoke it after Apply. If the generated file is missing, check the official configuration and preserve existing profile choices during enablement. Report unsupported capability or actual enablement failure precisely. Resolve findings or document them according to severity. After mandatory pre-archive evidence is complete, strictly validate and use native Archive, inspect synchronized specs and archive, then invoke `update-changelog`.

- Reconcile each obligation against the current candidate with `workflow-evidence` when available. Reuse accessible verified passing proofs; recover or rerun only incomplete or invalidated obligations. Without the helper, record that it was not run and follow the shared manual proof policy. In Validation, link requirement → implementation → test → `evidence_id` and verification state. Local metadata alone is not passing evidence. Hosted checks require trusted base policy mapping and execution on exact SHA; hosted checks cannot replace required local tests.
- After repeated failures, use a single attempt block in the existing Validation handoff and run `python3 "<develop-skill-dir>/scripts/attempt-log" check <handoff-file> --final` before preparing the PR. Require exit 0, `valid=true` and `ready=true`; an active failure, valid blocker, pending replan, or missing result prevents preparation. A later attempt passes this control only with passing evidence for the active obligation.
- Commit Archive/sync, any updated bundled references, and changelog before running, recording and verifying the mandatory local suite on exact clean HEAD. Keep that proof ID outside the commit. Any later commit, including a PR correction or docs-only commit, invalidates the final gate. Do not push or open/update the PR before the new exact-HEAD suite is verified.
- When required, obtain one genuinely independent review of the exact final HEAD under [REVIEW_POLICY.md](REVIEW_POLICY.md). Verify the reviewer's actual identity, immutable input, findings, tests and verdict. Reuse valid review of unchanged HEAD and context. Resolve actionable feedback against the live PR and recheck invalidated evidence before authorized delivery.

## Changes to approved work

Optional [simplify](https://github.com/rocker-code/my-ai-skills/blob/main/skills/simplify/SKILL.md) runs in Apply for a concrete maintainability problem or explicit request. Compare any simplification or PR correction against the approved artifacts. A behavior-preserving correction leaves the artifacts intact and reruns affected tests.

Before editing a material change to an approved artifact (including a PR correction), review it and obtain decision-maker approval for changed requirements. Invoke the project's official `openspec-update-change`, validate and review the revised exact proposal, then apply and rerun affected checks. If the original change is archived, preserve its history and use an appropriate active change for the approved delta, with native planning and Update for changes to an already approved active artifact. If the needed native action is unavailable, block the affected edit; preserve working code and proofs.

## Native execution boundaries

OpenCode and Codex consume the same skills and policies; neither requires the
other CLI. Use only tools/sessions actually available in the selected runtime.
For Codex, a new `codex exec --json --cd <checkout>` without `resume`, `fork` or
an inherited transcript is a candidate fresh context: confirm its native
thread/session ID, effective input and terminal completion. Deliver its
`thread.started` ID to the worker with verifiable provenance before writes. Distinct processes,
help text and feature flags alone do not prove independence or subagent support.
OpenCode uses its available native session tools and completion callbacks.

Correlate every result with its native identity, issue, checkout and immutable
input/output SHA. Reject another worker's callback; never reuse the owner's ID,
invent an identity environment variable or derive identity from a PID. When a
worker cannot access its native ID, the runtime must supply it with verifiable
provenance before reservation verification. An independent reviewer uses a
distinct verified execution, immutable input and read-only scope; `codex review`
alone does not certify the complete project review contract. If delegation is
unproven, use distinct native executions with verified completion; if insufficient,
block only that action with a concrete next step in the same selected CLI.

Agent switching transfers durable Git/GitHub/OpenSpec/worktree evidence, never
live chat history. Prove the old writer stopped, reconcile and transfer its
reservation, reuse the existing change/PR, and rerun incomplete or invalidated
tests. Unknown completion, credentials or capabilities remain unknown, not
approval, delivery or a reason to silently switch agents.

## Waiting for execution

- Keep the pending worker, test or CI execution identity and its completion mechanism in the existing task/handoff. Use native completion callbacks or an available blocking wait/event subscription instead of repeated status queries. Do not add a monitor, scheduled job or another persistent record for this purpose.
- On reactivation, first reconcile the known pending execution and any existing wait. Reactivation alone is not evidence of failure or permission to restart work. Reuse the current execution and observer; do not dispatch duplicate workers, rerun tests or launch another watcher. Do independent authorized work if available; otherwise return to the supported wait.
- Read status when the user requests it, a completion notification arrives, or concrete evidence requires recovery. If no completion mechanism is available, make a bounded status check to establish the state and report that limitation; do not create a sleep/poll loop. An unchanged running state is not a reason to repeat the same check within that turn.
- Report meaningful transitions, results and actionable blockers, not a stream of test counters or repeated “still running” final answers. A requested progress update does not replace or duplicate the existing wait. Before advancing, verify the terminal result against the execution identity and current candidate; notification alone does not prove a passing gate.

These rules govern the skill's coordination only. Do not disable, reconfigure or circumvent native goals, reactivation or other harness lifecycle features.

## Queue and merge

`develop` selects one issue or one exact milestone. A single-issue request never authorizes prerequisites or siblings. Inventory dependency and PR metadata read-only. Do not Explore, Propose or otherwise start the next issue until the current PR actually merged, its associated issue closure is verified and the base refresh succeeds safely. Manual merge, missing confirmation or any blocker stops the queue. Cross-repository consumers need a [producer contract design review and frozen proof](integration-contract.md) against delivered producer code before implementation; an unmerged hard prerequisite is not delivery.

For a new request, default `merge_mode=auto-if-green` applies only to the authorized scope; explicit manual/no-merge overrides it. On resume, recover the original merge mode from verifiable authorization and preserve manual/no-merge unless the owner explicitly changes it. Unavailable, conflicting or unknown prior authorization holds merge; do not reapply the new-request default. Merge only after current HEAD, required checks, independent review, required human approvals, target/method and branch protection are verified. Pending/failed/missing/unknown required signals block merge. Native auto-merge is permitted only if GitHub enforces all applicable gates; otherwise wait and recheck. Use the expected HEAD to reject a concurrent push, then verify actual merge/closure and any required merge-commit checks. Never force-push, deploy, release or bypass protection as a side effect.

After verified delivery, perform eligible safe housekeeping under WORKTREES and select the next issue. Kaizen is on demand or periodic, never a merge, cleanup or dependency prerequisite.

## Communication

Do not post routine GitHub issue/PR comments for stage transitions, worker handoffs, progress, retries, internal approvals, audit summaries or completion; no hidden structured run comments or replacement event log. Requirements/approved decisions belong in existing issue body and OpenSpec; delivery proof belongs in commits, PR description, checks and actual reviews. Comments are reserved for material questions not adequately represented in the body, owner-action blockers and actionable PR review discussion. Preserve historical comments; update canonical content without erasing unrelated decisions.

## Project-specific checks

Apply [TEST_STRATEGY.md](TEST_STRATEGY.md), [WORKTREES.md](WORKTREES.md), [REVIEW_POLICY.md](REVIEW_POLICY.md), [VISUAL_ARTIFACTS.md](VISUAL_ARTIFACTS.md) and [CI_PERFORMANCE.md](CI_PERFORMANCE.md) only where relevant, reusing their existing safeguards rather than introducing new stages. CI performance work may measure project CI when explicitly in scope; workflow self-measurement and performance baselines are not delivery gates.
