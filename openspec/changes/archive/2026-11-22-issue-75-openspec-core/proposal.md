# Proposal

## Why

The current flow repeats exploration, planning, execution, and audit in various skills, creates administrative comments and allows competing issues. The issue #75 approves OpenSpec 2.0 as a single cycle and a strictly sequential queue, preserving security, evidence and recovery.

## What Changes

- Integrate Explore → Propose → Apply → Verify → Native Archive with minimal adapters only for GitHub, isolation, testing/M2T and delivery.
- **BREAKING**: withdraw autonomous gates `issue-audit`, `issue-ready`, duplicate exploration wrappers and second full audit; migrate your consumers before physical removal.
- Consolidate independent review in the final HEAD, revalidating only surfaces/evidence invalidated by changes.
- Reduce the orchestrator to the queue/dependencies, with an active issue and delegation within it; remove Kaizen from the critical path.
- Prevent automatic operational comments; requirements/decisions remain in the body of issue/OpenSpec and delivery in PR/checks/reviews.
- Make available `simplify` small and optional, with preservation of existing behavior and tests.
- Explain the three engineering principles and prevent new layers without gap demonstrated.

## Capabilities

### New Capabilities

- `issue-delivery`: execution and recovery of an issue via native cycle, verifiable revision/delivery and sequential queue.

### Modified Capabilities

- `m2t-worktree-lifecycle`: withdraw only the requirement of Kaizen checked before cleanup; delivery/merge, evidence, absence of owner/process and selection/safe order remain mandatory.

Existing distribution contracts, reserves and evidence remain mandatory. Metric withdrawal is #76, Codex installation support is #77 and final cleaning inventory is #78.

## Impact

`protocol/AI_WORKFLOW.md`, review/evolution/worktrees policies when linked, input/execution/review/return/progress skills, generated references, README PT/EN, active docs, synchroniser and affected tests. Do not change applications, M2T, archived history, permissions or policy auto-if-green. Base review: `42eb306d29d2f89d4e9c0fde5d12a282bcacb0c4`; issue #75 without comments and without PR existing in the initial query.
