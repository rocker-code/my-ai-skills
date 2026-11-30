# Design

## Context

See `proposal.md` (Why). Status at `main`@ `5825a9c`:

- `protocol/TEST_STRATEGY.md` is the source of the test policy; `scripts/sync-plugin` copies byte a byte to `skills/{implement-issue,openspec-workflow,apply-issue,prepare-pr,pr-audit,post-pr-audit,address-pr-review,milestone-orchestrator}/references/` and to `plugins/my-ai-skills/`. Today all copies are identical to the source.
- `skills/apply-issue/SKILL.md` L18–20 already lists cheap Magento checks (PHPUnit config, mounted checkout, files restored by Composer, isolation) — does not cover lock/toolchain or policy reconciliation; the entry gate (L12) verifies the revision of the proposal, not the policy references.
- The skill installer does not copy `scripts/` (README, step 4 installation section); helpers are optional and copied to `.ai-workflow/scripts/` by the consumer.
- `tests/` only has `test_workflow_metrics.py` (default: `unittest`, `sys.path` for `scripts/`, CLI tested via `subprocess`). There is no CI in the repository; the gate is `python3 -m unittest discover -s tests`.

## Goals / Non-Goals

**Goals:** make pre-flight operational (procedure + integration points + deterministic helper + regression fixtures) preserving the existing policy and without new stage.

**Non-Goals:** fixtures Consumer Magento; automatic detection of consumer configuration (is agent analysis in code); support for yarn/pnpm/pip/bundler in helper; trial log (#34); evidence record (#31); checkout reserve (#35); execution status (#32).

## Decisions

### D1 — A new section in TEST_STRATEGY, without rewriting existing paragraphs

Insert `## Pre-flight for cross-cutting changes and expensive runs` between `## Plan sufficient coverage` and `## Choose the proving layer`. Content (such as the rest of the protocol): proportional trigger; configuration/consumers inventory; representative sample in the existing matrix; technical checklist; policy reconciliation; base failure; "focal
*Rejected alternative:* edit *Implement and diagnosis* – is the passage that #34 changes; guaranteed conflict.

### D2 — Precedence in policy reconciliation

Gates required by the current repository policy always apply (even if the plan omits them/proiba). Explicit obligations validated in OpenSpec that the current policy no longer requires remain until OpenSpec revision (TEST_STRATEGY already commands "preserve explicit validated obligations"). In other words: reconciliation never reduces proof silently. Divergence that changes behavior/accept → existing OpenSpec review gate. Register on handoff or `[IMPLEMENTATION NOTE]` on issue.
*Rationale:* derives directly from AI_WORKFLOW ("latest explicit approved decision") + TEST_STRATEGY; does not require owner's decision.

### D3 — Helper `scripts/preflight-check` (Python standard library) with `lock` and `policy`

- `lock`: Composer (`composer.lock` `packages`+`packages-dev` vs `vendor/composer/installed.json`, formats v1 list and v2 `{"packages": [...]}`) and npm (`package-lock.json` `packages` lockfileVersion ≥ 2 vs `node_modules/.package-lock.json`). Compare `version` normalized (strip of `v` initial). Findings: `version-mismatch`, `missing`, `not-installed`. No lockfile supported → `unsupported`, exit 2.
- `policy --since <rev>`: `git rev-parse --verify <rev>^{commit}` (failure → exit 2); `git diff --name-status <rev> -- <paths>` (includes working tree) + `git ls-files --others --exclude-standard -- <paths>`.
- Exit 0/1/2; `--format text|json`; `--root`.
*Rationale:* T3 explicitly asks for "Helper/fixture"; T2 is handoff simulation that needs deterministic verification. Composer covers the evidence (PHPMD) and npm covers the consumer Expo (`expo-mobile-review`). Python follows `workflow_metrics.py`; bash+jq would be less testable.
*Rejected alternatives:*helper Magento-specific (fixtures belong to the consumer);call `composer`/`npm` (demand toolchain and may have effects/network);only documentation (does not meet "reusable checks with fixtures of regression").

### D4 — Regression and testing Fixtures in this repository

- `tests/fixtures/preflight/lock/{composer-match,composer-phpmd-mismatch,composer-not-installed,npm-match,npm-mismatch,none}/` — minimum installed lockfile + manifest (case PHPMD 2.15 × 3.x-dev reproduces Rancho #428).
- `tests/test_preflight_check.py` — CLI via `subprocess` on fixtures (T3) and on temporary git repository created on `tempfile` (T2: policy changed/unchanged/commit unknown/file untraced).
- `tests/fixtures/preflight/planning/{t1-regional-defaults,t4-docs-only}.json` — planning scenarios with the elements that the procedure needs to name; `tests/test_preflight_procedure.py` notes that the pre-flight section of the source contains each required element (T1, T4, criteria 2–6), which integrated skills refer to the section, and that all embedded/plugin copies are identical to the source.
*Rationale:* the only deterministic means to protect a textual procedure from regression; the test checks stable anchors (termos-chave), not whole sentences, to avoid writing.

### D5 — Minimum skill integration points

A phrase or bullet per skill, pointing to the TEST_STRATEGY section (or, in `issue-explore`/`magento-review`, which do not embark TEST_STRATEGY, describing the item in a line):
- `issue-explore`: new bullet in *Identify* — Shared configuration changed and real consumers.
- `implement-issue`: add to step 4 the focal sample record, fixture assumptions and policy references (paths + commit) in handoff.
- `apply-issue`: new short section `## Pre-flight and policy reconciliation` between *Entry gate* and *Integration test feedback loop*, citing the optional helper.
- `pr-audit`: one sentence at the end of the 1st paragraph of *Proportionate test coverage*.
- `magento-review`: bullet in *Inspect as relevant* — country defaults/locale/currency/timezone and consumers (fixtures, importers, Admin, payments, e-mails).
No change in `AI_WORKFLOW.md`, `prepare-pr`, `post-pr-audit` or templates (avoids overlap with #31/#32).

### D6 — Distribution

`scripts/sync-plugin`: include `preflight-check` in the installed helpers loop (0755). README pt-BR/en: helper in the list of *Auxiliary Scripts* and `cp`/`chmod` in step 5, parity. Regenerate `plugins/my-ai-skills/` only via `scripts/sync-plugin`.

## Requirement matrix → code → test (risk-based)

| Scenario / criterion | Concrete risk | Implementation | Camada | Proof (existing/new) |
|---|---|---|---|---|
| T1 / AC1 defaults pt_BR/BR/BRL | Focal tasting passes and large suite breaks (Rancho #433: 119 failures) | TEST_STRATEGY pre-flight (inventory + sample); issue-explore; magento-review | Planning Fixture | Nova: `test_preflight_procedure` × `planning/t1-regional-defaults.json` |
| AC2 invalid path/fixture | Expensive spin | Technical checklist (TEST_STRATEGY, apply-issue) | Planning Fixture | New: `test_preflight_procedure` (discovery anchors/paths/fixtures/rollback) |
| T3 / AC2 vendor ≠ lock | Deceptive evidence (Ranch #428 PHPMD) | `preflight-check lock` | Helper/fixture | Nova: `test_preflight_check` (mismatch=1, match=0, not-installed=1, none=2, npm) |
| T2 / AC3 policy changed | Old instruction applied against the current (Ranch #432) | Reconciliation (TEST_STRATEGY, apply-issue, pr-audit); `preflight-check policy` | Handoff simulation (git temp) | New: `test_preflight_check` (changed=1, unchanged=0, unknown=2, untracked=1) + anchors of precedence |
| T4 / AC4 documentary amendment | Extensive Matrix Without Need | Proportionality rule | Planning Fixture | Nova: `test_preflight_procedure` × `planning/t4-docs-only.json` |
| AC5 bonds mapped and reused | Duplicate tests | Existing extended matrix (without new artifact) | Planning Fixture | New: anchor "existing" / reuse in section |
| AC6 Preexisting failure | Approval with required suite failing | Base failure section; pr-audit | Planning Fixture | New: anchors base/comparable/not passed |
| Synchronized distribution | Diverging copies of the source | `scripts/sync-plugin` | Contrato | New: byte a byte parity in `test_preflight_procedure` |
| Return of the existing | Metric break | — | Unit | Existing: `test_workflow_metrics` (full suite) |

Proportionality: process change + small helper; no Magento, no network, no persistence. No hosted test. Final Gate: complete suite `unittest` + `openspec validate --strict` + sync parity (`git diff --exit-code` after `scripts/sync-plugin`).

## Expected files

New: `scripts/preflight-check`; `tests/test_preflight_check.py`; `tests/test_preflight_procedure.py`; `tests/fixtures/preflight/lock/**`; `tests/fixtures/preflight/planning/{t1-regional-defaults,t4-docs-only}.json`; `plugins/my-ai-skills/scripts/preflight-check` (generated).
Changed: `protocol/TEST_STRATEGY.md`; `skills/{implement-issue,openspec-workflow,apply-issue,prepare-pr,pr-audit,post-pr-audit,address-pr-review,milestone-orchestrator}/references/TEST_STRATEGY.md` (generated); `skills/{issue-explore,implement-issue,apply-issue,pr-audit,magento-review}/SKILL.md`; `scripts/sync-plugin`; `plugins/my-ai-skills/{protocol/TEST_STRATEGY.md,skills/**}` (generated); `README.md`; `README.en.md`. Archive: `openspec/changes/archive/*-issue-33-config-impact-preflight/**` and `openspec/specs/{validation-preflight,preflight-check-cli}/spec.md`.
Any other file is out of scope.

## Risks / Trade-offs

- [Conflict with #34/#31 in TEST_STRATEGY/apply-issue/pr-audit] → new sections/phrases at different points (D1, D5); serialized implementation; rebase on already merged sisters and regenerate copies with `scripts/sync-plugin` instead of resolving conflicts in copies.
- [Film textual anchor test] → anchors are termos-chave, documented in fixture; writing changes fixture consciously.
- [Helper only covers Composer/npm] → `unsupported` (exit 2) refers to the manual procedure; it is never approved.
- [Composer versions with aliases/normalization] → compares `version` literal after strip of `v`; format divergence appears as a finding for human analysis (false positive preferable to false negative).
- [Policy outside the repo (overall installed skills)] → Procedure requires recording the version/commit of the used skills; helper only covers paths at checkout.

## Migration Plan

Additive; no migration. Rollback = PR revert.
