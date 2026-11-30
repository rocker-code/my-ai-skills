# CI Performance Protocol

## Within development and review
Use this checklist when CI/test speed, cost, fixtures, caching, sharding or selection is in scope. In planning, diagnose the current behavior, define the comparison and keep the experiment in the native proposal. When ordinary feature work touches expensive fixtures or test setup, check cost and proof preservation proportionately. Reuse verified evidence in delivery and independent review; reassess only what changed. Consult relevant externally installed expertise in solution review when available. No installation or new gate is implied.

## Preservation contract
Before optimizing, inventory the obligations of affected jobs: requirements and proving scenarios, tools and configuration, services/readiness, isolation, discovery, failure propagation, artifacts/coverage consumers, permissions and required checks. Record existing exclusions and skips instead of presenting them as new savings.
For each proposed change, map obligation -> previous proof -> new proof -> remaining uncertainty. Preserve authorization, ownership, persistence, rollback, idempotency, concurrency, migrations and public contracts when applicable.
Counts and coverage percentages are supporting signals, not equivalence proofs. Consolidation or moving a pure rule to unit tests requires equivalent behavioral assertions and retained real-boundary integration coverage. Never silently remove, skip or weaken tests, ignore errors, change failure thresholds or bypass checks for speed.
Use trusted base-branch policy to audit changes to CI policy; a PR cannot authorize its own weaker gate.
A selected-test design needs an explicit dependency map, full fallback for unknown/shared/infrastructure changes, documented complete-run policy and branch-protection compatibility. A skipped required job is not a passing check.

## Measurement and evidence
Pin baseline/candidate SHAs and run attempts. Separate workflow elapsed time, queue/DAG wait, job duration, runner-minutes, services, dependencies/cache, Magento/app setup, test-command wall time, JUnit time and teardown.
JUnit totals exclude some framework work. Wall time minus JUnit is outside-timer overhead, not pure bootstrap. Avoid double-counting nested suites.
Compare equivalent suite/requirements, runner/toolchain, dependencies, service configuration, cache state and workload. Prefer medians and spread from at least three comparable runs for durable conclusions; use existing evidence first. With fewer runs, label estimates provisional and state missing evidence. Do not trigger repeated paid/hosted runs outside authorized scope.
Benchmark one hypothesis at a time. Parallel agents may plan independently, but experiments sharing files, database/sandbox, runner resources or measured workload must be serialized or fully isolated with contention recorded.
Record cache-hit and cold/miss behavior; include restore/upload/extraction, key invalidation and setup duplicated by shards. Distinguish shorter feedback from fewer runner-minutes. A target is a goal, never a measured claim.

## Review and completion
Use the existing REVIEW_POLICY severity and merge gates. Weakened proof or broken required gates are correctness findings. A minor slowdown does not become an invented merge blocker.
For optimization acceptance, report comparable before/after, retained obligations, adopted/rejected hypotheses, cost, stability and rollback. Missing evidence means unverified benefit, not success.
When a process-improvement review is explicitly requested, compare available project CI runs for regression/follow-up. No permanent polling, scheduled automation, deployment, automatic issue creation or unrequested pipeline execution is implied.
