# Design

## Context

`protocol/WORKTREES.md@02194d7` defines unique record in Git common dir, possession, handoff, retention and closeout, but does not explicitly instruct the Sandbox M2T cycle. `skills/implement-issue`, `apply-issue`, `milestone-orchestrator`, `resume-workflow`, `github-resolution`, `prepare-pr` and `post-pr-audit` consume this protocol, directly or via synchronized references. References in `skills/*/references/` are generated from `protocol/` by `scripts/sync-skill-references`; the global distribution uses `scripts/install-global`.

Frozen contract against M2T merge `04f0272`: `m2t test` and `graphql` produce run ID, summary return in stderr and log referenced by `runs show <id> --json`; logs stay in `$XDG_STATE_HOME/m2t/runs/<id>/output.log` and there is no path guarantee in the success summary. `unit`/`exec` return receipts and private logs under `m2t/executions`, but no records `m2t runs`; their ephemeral cleaning is internal. `m2t status` list worktree/instance/state, without proving workflow overnership or worker completion. `m2t --worktree PATH down` selects integration; GraphQL requires `--scope graphql --sandbox-id TOKEN` for each own token; `--no-wait` returns 73 if the lock is occupied. `down` preserves shared vendor; tmpfs banks and exclusive volumes are not reusable data after removal. The reserve launcher #69 was published in `02194d7` and does not change the MT2.

## Goals / Non-Goals

**Goals:**
- Link proven instances to the same worktree and durable evidence in existing transitions; fail closed in closeout, without introducing a sandbox registry that might diverge.
- Making the global package’s general policy prevail over examples of cleanup by command and make it clear to the external consumer that he needs to withdraw his conflicting instruction in his own issue.
- Prove by consumer inspection/fixtures that T1–T7 are consistent instructions with the producer without executing Docker/Magento in this planning.

**Non-Goals:**
- Change M2T, Rancho, CLI of `db:sql`, Composer cache, reserve schema or merge/release cycle; promise bank reuse after `down`; ban mandatory cleanup of ephemeral containers.

## Decisions

1. **Inventory in the existing handoff/registry, with external proof of ownership.** Register canonical path, scope, token GraphQL exact when there is, run/receiver/log referenceable and reason for status; reconcile `m2t status` and `runs show` with execution of the worker and worktree evidence. `worktree-reservation --set sandbox` may point to a selection, but it does not alone encode multiple instances nor authenticate ownership; use the same durable handoff already required in `WORKTREES`, without creating parallel ledger. Discarded alternative: derive ownership from the Docker names or assume that every GraphQL listed belongs to the issue.
2. **Retention by work cycle, not by command.** M2T decides preparation/invalidity of your cache; workflow requires code verification and current test. `reset` only for damaged sandbox recovery as explicit diagnosis, never as post-suite; even a manual `down` is no evidence of conclusion. Alternative: periodic teardown per session or gc by age, incompatible with PR/retake.
3. **Closeout on two borders.** After the criteria of `WORKTREES` (exact merge/kaizen, nower released, processes/tests completed, ignored and scheduled commits, durable proof), resolve proven selections and call public commands M2T using `--worktree` explicit out of checkout; retain path during failure/lock/uncertain selection. Only after complete cleanup remove worktree with `git worktree remove` without force and record result. Alternative: delete worktree first and rely on `gc`, which loses the necessary path and can touch other's resources.
4. **Status 的 proof.** `m2t status` indicates busy/stopped/orphan, `runs show --json` helps reconcile registered run, and logs allow diagnostics; none replaces real callback/liveness, reserve possession nor `workflow-evidence`/gates of HEAD. Open only the required chunk of log in failure; do not print sensitive logs in public handoff.

## Risks / Trade-offs

- [Orphaned facility without token/possess] → retain and declare reconciliation pending; do not use regex, prefix or gc to compensate gap.
- [Partial Cleanup or Lock 73] → Record result by scope and keep checkout/handoff, without masking error code or rerun `down` in loop.
- [M2T external skill still suggests `gc` after removing worktree or `reset` per interruption] → consumer document fixes the stricter gate of issue #70 and requires diagnosis before reset; do not edit producer.
- [Instruction Rancho sends `down` to each execution] → annotate handoff to Rancho #457; do not treat external update as delivery of this PR.
- [References copied divergent] → change source in `protocol/`, run `scripts/sync-skill-references`, check diff/README pt-BR/en and distribution tests.

## Migration Plan

Update only conflicting generic instructions and package examples; no registry migration, instances or data. Existing consumers start to register their own selections on handoff during next use; legacy selections without demonstrable possession remain retained. Text Rollback preserves existing instances and does not trigger automatic down.

## Planned test matrix

| Scenery | Border/risk | Planned implementation | Apply-focused proof |
| --- | --- | --- | --- |
| T1 | Reuso versus teardown e cache | `WORKTREES` + instructions `apply-issue` | Documentary assert/fixture of two uses; do not require actual M2T to prove text |
| T2 | Handoff, code possession and current proof | `implement-issue`, `apply-issue`, protocolo | `tests/test_worktree_reservation.py` already covers possession; new instruction/handoff check without confusing locks |
| T3 | PR/crash/interruption | `resume-workflow`, `milestone-orchestrator`, protocolo | `tests/test_workflow_execution_state.py` existing and fixture retention/unknown |
| T4 | Merge/kaizen with other active worktree | closeout in `WORKTREES`, orchestration | Own selection versus non-cache; no global gc |
| T5 | Lock 73/failure/owner active | closeout fail-closed | Error Fixture and withheld checkout, next visible step |
| T6 | Integration + Multiple GraphQL Tokens | commands documented with exact path/scope/token | M2T contract CLI merges and fixture documents of various selections; never infer token |
| T7 | `unit`/`exec` ephemerals and log | Apply/protocol instructions | Exceptional documentary check + producer M2T tests already delivered (do not reroute or alter producer) |

Consumer testing base: `python3 -m unittest -v tests.test_worktree_reservation tests.test_workflow_execution_state tests.test_global_install` as effective changes; mandatory final suite `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` in HEAD clean final, after archive/sync/distribution/commit in Apply. Check tools, paths, isolation and policy `protocol/TEST_STRATEGY.md@02194d7` before wide run. PR M2T #48 proofs are contract reference, do not local gate of this candidate.
