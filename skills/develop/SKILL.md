---
name: develop
description: Develop or resume one GitHub issue or an exact milestone through isolated native OpenSpec planning and delivery sessions. Report explicit status requests read-only.
---

# Develop

The main session coordinates work and verifies results. Planning and implementation run in two distinct native sessions on the same issue worktree.

Resolve the installed `SKILL.md` through native skill discovery and pass its absolute parent directory as `<develop-skill-dir>` to each worker. From the target checkout, run bundled helpers as `python3 "<develop-skill-dir>/scripts/<helper>"`. Use the project rules and the references below for the current action.

1. **Select work.** Confirm the issue and approved decisions, or select the current eligible issue in the requested milestone. Check dependencies, existing PRs, and [worktree ownership](references/WORKTREES.md). Use the [queue and merge policy](references/AI_WORKFLOW.md#queue-and-merge) before dispatching or advancing the queue. For status or read-only recovery, follow [Read-only status and recovery](references/WORKTREES.md#read-only-status-and-recovery) and stop after reporting.
2. **Plan.** Use a fresh native planning session for Explore → read-only `solution-review` → Propose. Reuse an existing validated proposal when it matches. Apply [test pre-flight](references/TEST_STRATEGY.md) and the [planning handoff](references/AI_WORKFLOW.md#planning-handoff). Dispatch implementation only after the planning writer has stopped and the reviewed proposal pin is verified.
3. **Implement.** In a distinct fresh native session, confirm ownership and the proposal pin using the [Apply handoff](references/AI_WORKFLOW.md#apply-handoff). Load `engineering-judgment` before invoking native Apply. Use test pre-flight for broad or expensive runs, the [M2T worktree guidance](references/WORKTREES.md#m2t-sandbox-during-work) when using M2T, and [CI performance guidance](references/CI_PERFORMANCE.md) when changing CI or test setup.
4. **Verify and deliver.** Follow the [delivery checks](references/AI_WORKFLOW.md#delivery-checks) for native Verify, Archive, `update-changelog`, final-HEAD proofs, and the authorized PR and merge. Use the [PR template](references/pull-request.md) and [review policy](references/REVIEW_POLICY.md) when required. Reuse the existing PR.
5. **Close out or resume.** Verify the worker's real terminal outcome and matching checkout/HEAD. Confirm delivery in GitHub and perform [safe worktree closeout](references/WORKTREES.md#safe-closeout) before the next eligible issue. On interruption or PR correction, resume from verified evidence using the [recovery](references/WORKTREES.md#resume-existing-work) and [approved change](references/AI_WORKFLOW.md#changes-to-approved-work) rules.

Before dispatch, use the [native execution boundaries](references/AI_WORKFLOW.md#native-execution-boundaries) for the selected runtime. While workers, tests or CI are pending, follow [waiting for execution](references/AI_WORKFLOW.md#waiting-for-execution), including on reactivation. Keep progress in the session and use the [communication policy](references/AI_WORKFLOW.md#communication) for GitHub writes.
