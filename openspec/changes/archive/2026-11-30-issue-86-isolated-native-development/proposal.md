# Proposal

## Why

Issue [#86](https://github.com/rocker-code/my-ai-skills/issues/86) consolidates a delivery workflow currently split across several project skills. Issue [#85](https://github.com/rocker-code/my-ai-skills/issues/85) already consolidated issue authoring through PR [#87](https://github.com/rocker-code/my-ai-skills/pull/87), on base `a9701d493ec0ccd48d23847b0039a7ef1c86cd02`.

## What Changes

- **BREAKING**: distribute six own skills: `create-issue`, `refine-issue`, `develop`, `solution-review`, `simplify` and `update-changelog`. Migrate active references and remove other own entries, including platform specifics. Preserve the official OpenSpec skills and consolidated authorship.
- Use `develop` to supervise an issue or milestone. Use two native and sequential workers in the same isolated checkout: Explore planning, solution review, Propose and validation; then Apply, testing, Verify as per policy, Archive, and authorized delivery.
- Preserve resumed for evidence, exclusive reserve, M2T safeguards, independent review when required, CI and merge authorization. A queue awaits proven merge and closing of the active issue and update of the base before starting the following; lock or wait for manual merge interrupts the queue.
- Transfer the proof check and block by failure attempt to delivery on `develop`, and independent evidence verification and pre-flight to the reviewer when required. Keep the proof by obligation and the mandatory suite in the HEAD final clean.
- Keep `simplify` independent of OpenSpec and activate Native Update before material changes to the approved contract. Detect external experts available by capacity and relevance in `solution-review`, without automatic installation.
- By the decision approved in the body of #86, migrate to `develop` pending behavioral evidence T1/T5/T7 of #61, in the #86 candidate. Preserve #61/#82, attempts and historical evidence; migration does not matter grants, authentication infrastructure or old results like PASS. Validate only in configured runtimes and authorised routes; maintain residual cleaning for [#78](https://github.com/rocker-code/my-ai-skills/issues/78).

## Capabilities

### New Capabilities

### Modified Capabilities

- `issue-delivery`: native coordination in two sessions, milestone sequence, solution review, control of material changes and resume.
- `global-workflow-distribution`: canonical catalog and development/retaken orientation in OpenCode and Codex, with safe updating of managed paths.
- `test-evidence`: reconciliation by obligation, handoff and final suite on delivery in `develop` and independent review.
- `retry-diagnosis`: blocking the preparation of PR in `develop` as long as there is unresolved active attempt.
- `validation-preflight`: preserve the shared policy in delivery on `develop` and in independent review without separate audit skill.

## Impact

`skills/`, embedded references, protocols and active templates, `scripts/install-global` and its pinned public chain, READMEs PT-BR/EN and installation/runtime tests. Reuses existing native helpers and interfaces; does not introduce workflow runtime, panel, ledger, metrics or service, nor alters consumer application code.
