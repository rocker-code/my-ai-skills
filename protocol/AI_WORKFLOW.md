# AI Development Workflow

## Sources and engineering principles

GitHub owns backlog, approved decisions and delivery; OpenSpec is the behavioral contract; code is implementation reality; executed tests and CI are verification evidence. Reuse existing artifacts and repository conventions. The latest explicit approved decision supersedes conflicting older discussion.

- **Write good code:** inspect callers and established architecture before adding layers. Prefer straightforward maintainable code, native APIs and reuse over speculative abstraction.
- **Verify effectively:** use native OpenSpec Verify when supported, deterministic static checks, focused tests, required suites/CI and genuinely independent risk-proportionate review. Advisory Verify never substitutes for executed tests or required human reviews.
- **Identify meaningful improvements:** record independently valuable, actionable, untracked evolutions for separate authoring under [INCREMENTAL_DELIVERY.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/INCREMENTAL_DELIVERY.md). Cosmetic, speculative or duplicate suggestions create no issue or milestone.

Before adding any skill, wrapper, protocol, persistent record or stage, demonstrate a gap in native OpenSpec, agent capabilities, project tools and conventions. Do not create another framework or mandatory quality gate.

## Native issue lifecycle

[develop](https://github.com/rocker-code/my-ai-skills/blob/main/skills/develop/SKILL.md) coordinates two sequential native workers; official OpenSpec 2.0 skills own Explore → Propose → Apply → Verify → Archive. Discover actual installed capabilities; never invent commands or simulate a missing native skill.

1. In Explore, inspect live issue/decisions, existing PR/change, code/tests, repository rules, dependencies and approved designs. Check existence, scope, authorization, contracts and test risks here; no separate audit/ready gate or mandatory second exploration. Resume matching artifacts. An existing PR enters review/fix, not duplicate planning.
2. Invoke `solution-review` read-only after Explore; then Propose only the agreed scope, using native OpenSpec. Validate and review the exact proposal revision; pin it with acceptance → implementation plan → proving test traceability. Use independent planning review for material boundary changes when supported. The agent approves evidence-backed proposals and continues without routine owner approval.
3. Start Apply in a genuinely fresh implementation context after the planning writer stops and [WORKTREES.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/WORKTREES.md) ownership is transferred. Verify pinned proposal, validation/review and actual dependency commits. Unknown capabilities block only the affected action, never create invented independence. Load `engineering-judgment` in the delivery session before native Apply to keep the implementation and verification grounded in the approved scope and actual system behavior. Apply native instructions, [TEST_STRATEGY.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/TEST_STRATEGY.md), project/M2T checks and approved contracts. Optional [simplify](https://github.com/rocker-code/my-ai-skills/blob/main/skills/simplify/SKILL.md) runs inside Apply only for a concrete maintainability problem or explicit request.
4. Enable official `openspec-verify-change` when supported by the installed profile/runtime and invoke it by default after Apply. A missing generated file is not evidence of incompatibility; inspect official configuration and preserve existing choices during enablement. Report unsupported capability or actual enablement failure precisely. Resolve findings or document them according to severity; do not manufacture another audit. Once required pre-archive proof is complete, strictly validate and archive on the feature branch with native OpenSpec. Inspect synchronized specs and the archive.
### Delivery checks

- Reconcile each obligation against the current candidate with `workflow-evidence` when available. Reuse accessible verified passing proofs; recover or rerun only incomplete or invalidated obligations. Without the helper, record that it was not run and follow the shared manual proof policy. In Validation, link requirement → implementation → test → `evidence_id` and verification state. Local metadata alone is not passing evidence. Hosted checks require trusted base policy mapping and execution on exact SHA; hosted checks cannot replace required local tests.
- After repeated failures, use a single attempt block in the existing Validation handoff and run `attempt-log check <handoff-file> --final` before preparing the PR. Require exit 0, `valid=true` and `ready=true`; an active failure, valid blocker, pending replan, or missing result prevents preparation. A later attempt passes this control only with passing evidence for the active obligation.
- Commit Archive/sync, generated references and changelog before running, recording and verifying the mandatory local suite on exact clean HEAD. Keep that proof ID outside the commit. Any later commit, including a PR correction or docs-only commit, invalidates the final gate. Do not push or open/update the PR before the new exact-HEAD suite is verified.
- When required, obtain one genuinely independent review of the exact final HEAD under [REVIEW_POLICY.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/REVIEW_POLICY.md). Verify the reviewer's actual identity, immutable input, findings, tests and verdict. Reuse valid review of unchanged HEAD and context. Resolve actionable feedback against the live PR and recheck invalidated evidence before authorized delivery.

Before editing a material change to an approved artifact (including a PR correction), review it and obtain decision-maker approval for changed requirements. Invoke the project's official `openspec-update-change`, validate and review the revised exact proposal, then apply and rerun affected checks. If the original change is archived, preserve its history and use an appropriate active change for the approved delta, with native planning and Update for changes to an already approved active artifact. If the needed native action is unavailable, block the affected edit; preserve working code and proofs. Ordinary behavior-preserving refactors leave artifacts unchanged.

## Queue and merge

### Native execution boundaries

OpenCode and Codex consume the same skills and policies; neither requires the
other CLI. Use only tools/sessions actually available in the selected runtime.
For Codex, a new `codex exec --json --cd <checkout>` without `resume`, `fork` or
an inherited transcript is a candidate fresh context: confirm its native
thread/session ID, effective input and terminal completion. Distinct processes,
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

`develop` selects one issue or one exact milestone. A single-issue request never authorizes prerequisites or siblings. Inventory dependency and PR metadata read-only. Do not Explore, Propose or otherwise start the next issue until the current PR actually merged, its associated issue closure is verified and the base refresh succeeds safely. Manual merge, missing confirmation or any blocker stops the queue. Cross-repository consumers need a [producer contract design review and frozen proof](https://github.com/rocker-code/my-ai-skills/blob/main/templates/github/integration-contract.md) against delivered producer code before implementation; an unmerged hard prerequisite is not delivery.

For a new request, default `merge_mode=auto-if-green` applies only to the authorized scope; explicit manual/no-merge overrides it. On resume, recover the original merge mode from verifiable authorization and preserve manual/no-merge unless the owner explicitly changes it. Unavailable, conflicting or unknown prior authorization holds merge; do not reapply the new-request default. Merge only after current HEAD, required checks, independent review, required human approvals, target/method and branch protection are verified. Pending/failed/missing/unknown required signals block merge. Native auto-merge is permitted only if GitHub enforces all applicable gates; otherwise wait and recheck. Use the expected HEAD to reject a concurrent push, then verify actual merge/closure and any required merge-commit checks. Never force-push, deploy, release or bypass protection as a side effect.

After verified delivery, perform eligible safe housekeeping under WORKTREES and select the next issue. Kaizen is on demand or periodic, never a merge, cleanup or dependency prerequisite.

## Communication and recovery

Do not post routine GitHub issue/PR comments for stage transitions, worker handoffs, progress, retries, internal approvals, audit summaries or completion; no hidden structured run comments or replacement event log. Requirements/approved decisions belong in existing issue body and OpenSpec; delivery proof belongs in commits, PR description, checks and actual reviews. Comments are reserved for material questions not adequately represented in the body, owner-action blockers and actionable PR review discussion. Preserve historical comments; update canonical content without erasing unrelated decisions.

Resume from verified Git/GitHub/OpenSpec, worktree ownership, native runtime callbacks/queries and accessible test/CI evidence. Do not infer success from dispatch, transcript, container uptime, missing PID or absent test termination/report; keep unknown/incomplete state explicit. Reconcile old writer liveness and ownership before takeover, retain partial work and existing PR/change, and rerun only incomplete/invalidated obligations. No workflow event comments or timing analytics are required. Use current states queued, planning, implementing, reviewing, blocked and delivered with evidence on demand; status queries are read-only.

## Project-specific checks

Apply [TEST_STRATEGY.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/TEST_STRATEGY.md), [WORKTREES.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/WORKTREES.md), [REVIEW_POLICY.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/REVIEW_POLICY.md), [VISUAL_ARTIFACTS.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/VISUAL_ARTIFACTS.md) and [CI_PERFORMANCE.md](https://github.com/rocker-code/my-ai-skills/blob/main/protocol/CI_PERFORMANCE.md) only where relevant, reusing their existing safeguards rather than introducing new stages. CI performance work may measure project CI when explicitly in scope; workflow self-measurement and performance baselines are not delivery gates.
