# Proposal

## Why

Issue: https://github.com/rocker-code/my-ai-skills/issues/33 — auditoria: https://github.com/rocker-code/my-ai-skills/issues/33#issuecomment-6621671121.

The current policy (`protocol/TEST_STRATEGY.md` @ `5825a9c`) says only "check environment reactions and fixture assumptions before an expensive run". In consumer practice (Rancho #433/PR #437, #432, #428, this did not prevent: an exchange of defaults en_US/US/USD → pt_BR/BR/BRL from passing the focal test and breaking 119 tests in the large suite; an old OpenSpec artifact prohibits Heavy Tests hosted that the current policy has come to demand; and a local PHPMD 2.15 divergent from Lock 3.x-dev produces misleading evidence. A pre-light operational, reusable and verifiable, integrated to planning, Apply and review.

## What Changes

- `protocol/TEST_STRATEGY.md`: new pre-flight section with (a) modified shared configuration inventory and real consumers, (b) representative sample in the existing matrix before the wide round, (c) technical checklist (discovery/paths, fixtures/rollback, configuration phase/scope, mounted checkout, lock-adherent vendor/toolchain, isolation), (d) policy reconciliation does not summarize, (e) base failure treatment, (f) proportionality rule for changes without transversal impact. The focus round does not replace the required wide test or gates.
- Short integration points in `issue-explore` (identify cross-section configuration), `implement-issue` (record sample, premises and policy references in the handoff), `apply-issue` (pre-flight and reconciliation before the first expensive round), `pr-audit` (check that the focus round was not presented as ample proof, that obsolete obligations were reconciled and that base failure was classified) and `magento-review` (country consumers/locale/currency/timezone/defaults).
- New optional helper `scripts/preflight-check` (Python stdlib, read-only, network-free): `lock` compares lockfile with installed dependencies (Composer and npm); `policy` lists changed policy files since the plan commit. Regression Fixtures and tests `unittest` in the repository; the textual procedure remains self-sufficient when the helper is not installed.
- Test of procedure contract and parity of embedded copies; `scripts/sync-plugin`, `plugins/my-ai-skills/**` regenerated and README pt-BR/en updated in parity.

Out of scope: fixtures/specific Magento tests (belongs to the consumer, e.g. Rancho); trial/hypothesis log (#34); test evidence record (#31); checkout reserve (#35); execution status (#32); new approval gate, benchmark or user command.

## Capabilities

### New Capabilities
- `validation-preflight`: Impact and validation pre-flight procedure applied on Explore, planning, Apply and review — shared configuration inventory, representative sample, technical checklist, policy reconciliation, base failure and proportionality.
- `preflight-check-cli`: optional and deterministic helper that detects lockfile↔ divergence installed and policy change since the plan commit.

### Modified Capabilities
- None (there are no live specs in `openspec/specs/`).

## Impact

- Process documentation: `protocol/TEST_STRATEGY.md` and copies embedded in 8 skills; `skills/{issue-explore,implement-issue,apply-issue,pr-audit,magento-review}/SKILL.md`.
- New script `scripts/preflight-check`; `scripts/sync-plugin` starts distributing it.
- New tests `tests/test_preflight_check.py` and `tests/test_preflight_procedure.py`, plus fixtures in `tests/fixtures/preflight/`.
- Distribution generated `plugins/my-ai-skills/**`; `README.md`/`README.en.md`.
- No external dependencies, no network, no credentials, no change in existing public contract.
